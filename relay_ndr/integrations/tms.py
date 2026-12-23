"""Shared TMS transport for retryable reads and single-attempt ledger writes."""

from __future__ import annotations

import asyncio
import random
import time
from collections import deque
from collections.abc import Awaitable, Callable, Mapping
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from logging import WARNING, getLogger
from threading import Lock
from types import TracebackType

import httpx
from pydantic import JsonValue, SecretStr

from relay_ndr.domain.recovery import WriteOutcome


class TmsReadError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class ReadBudget:
    """Share one instance across all requests for a credential across worker threads."""

    def __init__(
        self,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._clock = clock
        self._sleep = sleep
        self._starts: deque[float] = deque()
        self._lock = Lock()
        self._resume_at = 0.0

    def defer(self, seconds: float) -> None:
        with self._lock:
            self._resume_at = max(self._resume_at, self._clock() + seconds)

    def idle(self) -> bool:
        with self._lock:
            now = self._clock()
            return self._resume_at <= now and (not self._starts or self._starts[-1] <= now - 60)

    async def acquire(self, *, max_wait: float | None = None) -> None:
        start = self._clock()
        while True:
            with self._lock:
                now = self._clock()
                while self._starts and self._starts[0] <= now - 60:
                    self._starts.popleft()
                available = self._resume_at
                if available - now > 30:
                    raise TmsReadError("TMS requested an extended cooldown")
                if len(self._starts) >= 30:
                    available = max(available, self._starts[0] + 60)
                if max_wait is not None and max(now, available) - start > max_wait:
                    raise TmsReadError("TMS budget exhausted")
                if available <= now:
                    self._starts.append(now)
                    return
            await self._sleep(available - now)


def retry_after(value: str) -> float:
    if value.isascii() and value.isdecimal():
        return float(value)
    try:
        return max(0.0, (parsedate_to_datetime(value) - datetime.now(UTC)).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return 0.0


class TmsReadClient:
    def __init__(
        self,
        base_url: str,
        budget: ReadBudget,
        *,
        credential_header: str,
        credential: SecretStr,
        transport: httpx.AsyncBaseTransport | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        base = httpx.URL(base_url)
        if base.scheme != "https" or not base.host or base.userinfo or base.query or base.fragment:
            raise ValueError("Expected an HTTPS base URL without embedded credentials or query")
        # HTTPX logs request URLs at INFO. Opaque paging values must stay private.
        for name in ("httpx", "httpcore"):
            logger = getLogger(name)
            if logger.level < WARNING:
                logger.setLevel(WARNING)
        self._client = httpx.AsyncClient(
            base_url=base,
            transport=transport,
            headers={credential_header: credential.get_secret_value()},
            timeout=httpx.Timeout(10, connect=3),
            trust_env=False,
            follow_redirects=False,
        )
        self._budget = budget
        self._sleep = sleep

    async def __aenter__(self) -> TmsReadClient:
        await self._client.__aenter__()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self._client.aclose()

    async def get_json(self, path: str, params: Mapping[str, str] | None = None) -> JsonValue:
        self._validate_path(path)
        return await self._read(path, params)

    @staticmethod
    def _validate_path(path: str) -> None:
        relative = httpx.URL(path)
        if (
            not path
            or relative.scheme
            or relative.host
            or path.startswith("//")
            or "\\" in path
            or "?" in path
            or "#" in path
        ):
            raise ValueError("Expected a relative endpoint path")

    async def post_once(
        self, path: str, body: dict, key: str, *, authorized: Callable[[], bool]
    ) -> WriteOutcome:
        self._validate_path(path)
        try:
            await self._budget.acquire(max_wait=3)
        except TmsReadError:
            return WriteOutcome.RETRYABLE_NOT_APPLIED
        # The permit wait is interruptible by a concurrent STOP. Check once more
        # immediately before the single POST. Never hold a contact lock across HTTP.
        if not authorized():
            return WriteOutcome.DEFINITELY_REJECTED
        try:
            response = await self._client.post(path, json=body, headers={"Idempotency-Key": key})
        except httpx.RequestError:
            return WriteOutcome.UNKNOWN
        status = response.status_code
        if status in (429, 503):
            self._budget.defer(retry_after(response.headers.get("retry-after", "")))
        if status == 500:
            return WriteOutcome.HTTP_500
        if status == 429:
            return WriteOutcome.RETRYABLE_NOT_APPLIED
        if status in (400, 401, 403, 404, 422):
            return WriteOutcome.DEFINITELY_REJECTED
        if response.is_success:
            return WriteOutcome.ACKNOWLEDGED
        return WriteOutcome.UNKNOWN

    async def _read(self, path: str, params: Mapping[str, str] | None) -> JsonValue:
        for attempt in range(4):
            await self._budget.acquire()
            try:
                response = await self._client.get(path, params=params)
            except (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError):
                if attempt == 3:
                    raise TmsReadError("TMS read transport failure") from None
            except httpx.RequestError:
                raise TmsReadError("Invalid TMS transport response or request") from None
            else:
                status = response.status_code
                if 200 <= status < 300:
                    try:
                        return response.json()
                    except (ValueError, UnicodeError):
                        raise TmsReadError("Invalid TMS JSON") from None
                if status in (429, 503):
                    delay = retry_after(response.headers.get("retry-after", ""))
                    self._budget.defer(delay)
                    if delay > 30:
                        raise TmsReadError(f"TMS read deferred (HTTP {status})")
                if status not in (408, 429, 500, 502, 503, 504) or attempt == 3:
                    raise TmsReadError(f"TMS read failed (HTTP {status})", status)
            await self._sleep(random.uniform(0.25, 0.5) * 2**attempt)
        raise AssertionError("unreachable")
