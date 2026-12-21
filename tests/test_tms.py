import asyncio
from collections.abc import Callable

import httpx
import pytest
from pydantic import SecretStr

from relay_ndr.integrations.tms import ReadBudget, TmsReadClient, TmsReadError

pytestmark = pytest.mark.anyio


class Timer:
    def __init__(self) -> None:
        self.now = 0.0

    async def sleep(self, delay: float) -> None:
        self.now += delay
        await asyncio.sleep(0)


def client(handler: Callable, budget: ReadBudget, timer: Timer) -> TmsReadClient:
    return TmsReadClient(
        "https://fixture.invalid",
        budget,
        credential_header="X-Fixture",
        credential=SecretStr("fixture-only"),
        transport=httpx.MockTransport(handler),
        sleep=timer.sleep,
    )


@pytest.mark.parametrize("status", [401, 403, 302])
async def test_no_retries_or_credential_forwarding(status: int) -> None:
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.host)
        assert request.headers["X-Fixture"] == "fixture-only"
        return httpx.Response(status, headers={"Location": "https://elsewhere.invalid"})

    async with client(handler, ReadBudget(), Timer()) as api:
        with pytest.raises(TmsReadError, match=str(status)):
            await api.get_json("fixture")
        with pytest.raises(ValueError):
            await api.get_json("https://elsewhere.invalid")
    assert calls == ["fixture.invalid"]


@pytest.mark.parametrize("failure", [500, 429, "timeout"])
async def test_retryable_reads(failure: int | str) -> None:
    times = []
    timer = Timer()
    budget = ReadBudget(clock=lambda: timer.now, sleep=timer.sleep)

    def handler(request: httpx.Request) -> httpx.Response:
        times.append(timer.now)
        if len(times) == 1:
            if failure == "timeout":
                raise httpx.ReadTimeout("fixture")
            return httpx.Response(failure, headers={"Retry-After": "5"})
        return httpx.Response(200, json=["ok"])

    async with client(handler, budget, timer) as api:
        assert await api.get_json("fixture") == ["ok"]
    assert len(times) == 2
    assert times[1] >= (5 if failure == 429 else 0.25)


async def test_retry_exhaustion() -> None:
    calls = []
    timer = Timer()

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(timer.now)
        return httpx.Response(500)

    async with client(handler, ReadBudget(), timer) as api:
        with pytest.raises(TmsReadError, match="500"):
            await api.get_json("fixture")
    assert len(calls) == 4
    assert all(
        0.25 * 2**i <= b - a <= 0.5 * 2**i
        for i, (a, b) in enumerate(zip(calls, calls[1:], strict=False))
    )


async def test_invalid_json_masks_body() -> None:
    async with client(
        lambda _: httpx.Response(200, content=b"private detail"), ReadBudget(), Timer()
    ) as api:
        with pytest.raises(TmsReadError, match="^Invalid TMS JSON$"):
            await api.get_json("fixture")


async def test_shared_budget_across_concurrent_clients() -> None:
    timer = Timer()
    budget = ReadBudget(clock=lambda: timer.now, sleep=timer.sleep)
    times = []

    def handler(_: httpx.Request) -> httpx.Response:
        times.append(timer.now)
        return httpx.Response(200, json={})

    async with client(handler, budget, timer) as a, client(handler, budget, timer) as b:
        await asyncio.gather(*(c.get_json("fixture") for c in [a, b] * 16))
    assert times == [0.0] * 30 + [60.0] * 2
