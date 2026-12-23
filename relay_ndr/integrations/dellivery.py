"""Dellivery v1 sandbox projections. Only identity fields leave the feed boundary."""

import asyncio
import hashlib
import hmac
import re
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from threading import Lock
from typing import Literal
from uuid import UUID

import httpx
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError, field_validator

from relay_ndr.domain.chat import Language
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.domain.recovery import Evidence, Operation, Reattempt, WriteOutcome
from relay_ndr.integrations.tms import ReadBudget, TmsReadClient, TmsReadError

SANDBOX = "https://d2fx6o52qv8n2b.cloudfront.net"
IST = timezone(timedelta(hours=5, minutes=30))
_budgets: dict[str, ReadBudget] = {}
_lock = Lock()


def shared_budget(source: str) -> ReadBudget:
    with _lock:
        if source not in _budgets:
            if len(_budgets) >= 1024:
                for name in list(_budgets):
                    if _budgets[name].idle():
                        del _budgets[name]
                if len(_budgets) >= 1024:
                    raise TmsReadError("TMS capacity reached")
            _budgets[source] = ReadBudget()
        return _budgets[source]


class Wire(BaseModel):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True, frozen=True)


class Customer(Wire):
    phone: SecretStr = Field(min_length=1)
    preferred_language: Language | None


class Event(NdrIdentity):
    brand: str = Field(min_length=1)
    reason_code: str
    attempted_at: str = Field(min_length=1)
    customer: Customer

    @field_validator("attempted_at")
    @classmethod
    def timestamp_has_offset(cls, value: str) -> str:
        if datetime.fromisoformat(value).tzinfo is None:
            raise ValueError("Expected an offset-aware attempt")
        return value


class Feed(Wire):
    data: list[Event]
    page: int = Field(ge=1)
    per_page: int = Field(ge=1)
    total: int = Field(ge=0)
    next_page: int | None


class Attempt(Wire):
    date: str
    slot: str


class Address(Wire):
    line1: SecretStr
    city: str = Field(min_length=1, repr=False)
    landmark: SecretStr | None = None
    pincode: SecretStr


class TimelineEntry(Wire):
    event: str


class Shipment(Wire):
    awb: str
    status: str
    payment_mode: str
    next_attempt: Attempt | None
    opted_out: bool
    timeline: list[TimelineEntry]
    address: Address

    def has(self, event: str) -> bool:
        return any(entry.event == event for entry in self.timeline)


class Serviceability(Wire):
    pincode: SecretStr
    valid: bool
    serviceable: bool


def check_awb(awb: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,200}", awb):
        raise ValueError("Invalid shipment identifier")


class Dellivery:
    def __init__(self, key: SecretStr, *, transport: httpx.AsyncBaseTransport | None = None):
        raw = key.get_secret_value()
        if not 1 <= len(raw) <= 1024 or not raw.isascii() or not raw.isprintable() or " " in raw:
            raise ValueError("Invalid TMS credential")
        self._key = key
        self.source = "dellivery-" + hashlib.sha256(raw.encode()).hexdigest()
        self.transport = transport

    def contact(self, event: Event) -> UUID:
        digest = hmac.digest(
            self._key.get_secret_value().encode(),
            event.customer.phone.get_secret_value().encode(),
            "sha256",
        )
        return UUID(bytes=digest[:16])

    def client(self) -> TmsReadClient:
        return TmsReadClient(
            SANDBOX,
            shared_budget(self.source),
            credential_header="Authorization",
            credential=SecretStr("Bearer " + self._key.get_secret_value()),
            transport=self.transport,
        )

    async def _get[T: Wire](
        self, model: type[T], path: str, params: dict[str, str] | None = None, *, bulk: bool = False
    ) -> T:
        # Feed traversal may wait a full rolling window. Interactive I/O must
        # finish within the ledger lease, including retries and rate-limit waits.
        try:
            async with asyncio.timeout(None if bulk else 11), self.client() as client:
                data = await client.get_json(path, params)
        except TimeoutError:
            raise TmsReadError("TMS read deadline reached") from None
        try:
            return model.model_validate(data)
        except ValidationError:
            raise TmsReadError("Unexpected TMS response") from None

    async def page(
        self, page: int, *, status: Literal["open", "closed"] = "open", per_page: int = 50
    ) -> Feed:
        if page < 1 or not 1 <= per_page <= 50:
            raise ValueError("Invalid pagination")
        result = await self._get(
            Feed,
            "/v1/ndr",
            {"page": str(page), "per_page": str(per_page), "status": status},
            bulk=True,
        )
        if (
            result.page != page
            or result.per_page != per_page
            or len(result.data) > per_page
            or result.next_page not in (None, page + 1)
        ):
            raise TmsReadError("Inconsistent NDR page")
        return result

    async def event(self, awb: str) -> Event:
        check_awb(awb)
        feed = await self._get(Feed, "/v1/ndr", {"awb": awb})
        if not feed.data and feed.total == 0:
            raise TmsReadError("Shipment unavailable", 404)
        if (
            feed.total != 1
            or len(feed.data) != 1
            or feed.data[0].awb != awb
            or feed.next_page is not None
        ):
            raise TmsReadError("Ambiguous shipment identity")
        return feed.data[0]

    async def shipment(self, awb: str) -> Shipment:
        check_awb(awb)
        result = await self._get(Shipment, f"/v1/shipments/{awb}")
        if result.awb != awb:
            raise TmsReadError("Unexpected shipment identity")
        return result

    async def serviceable(self, pin: str) -> bool:
        if not re.fullmatch("[1-9][0-9]{5}", pin):
            return False
        result = await self._get(Serviceability, f"/v1/pincodes/{pin}")
        return result.pincode.get_secret_value() == pin and result.valid and result.serviceable

    async def send(
        self, op: Operation, action: str, body: dict, *, authorized: Callable[[], bool]
    ) -> WriteOutcome:
        check_awb(op.awb)
        if self.source != op.source:
            raise ValueError("Source mismatch")
        async with asyncio.timeout(15), self.client() as client:
            return await client.post_once(
                f"/v1/shipments/{op.awb}/{action}", body, str(op.key), authorized=authorized
            )


def matches(shipment: Shipment, op: Operation, body: dict) -> Evidence:
    cmd = op.command
    if shipment.awb != op.awb:
        return Evidence.INCONCLUSIVE
    if isinstance(cmd, Reattempt):
        expected = Attempt(date=cmd.day.isoformat(), slot=cmd.slot)
        partial = (
            shipment.status != "NDR"
            or shipment.next_attempt is not None
            or shipment.has("REATTEMPT_SCHEDULED")
        )
        good = (
            shipment.status == "REATTEMPT_SCHEDULED"
            and shipment.next_attempt == expected
            and shipment.has("REATTEMPT_SCHEDULED")
        )
    elif cmd.kind == "correct_address":
        same = shipment.address == Address.model_validate(body)
        partial = same or shipment.has("ADDRESS_UPDATED")
        good = same and shipment.has("ADDRESS_UPDATED")
    elif cmd.kind == "prepaid":
        partial = shipment.payment_mode != "COD" or shipment.has("PAYMENT_LINK_SENT")
        good = shipment.payment_mode == "PREPAID_PENDING" and shipment.has("PAYMENT_LINK_SENT")
    elif cmd.kind == "return_to_origin":
        partial = shipment.status != "NDR" or shipment.has("RTO_CONFIRMED")
        good = shipment.status == "RTO_CONFIRMED" and shipment.has("RTO_CONFIRMED")
    else:
        partial = shipment.opted_out or shipment.has("CUSTOMER_OPTED_OUT")
        good = shipment.opted_out and shipment.has("CUSTOMER_OPTED_OUT")
    if good:
        return Evidence.VERIFIED
    if partial or shipment.opted_out or shipment.status != "NDR" or shipment.next_attempt:
        return Evidence.PARTIAL
    return Evidence.INCONCLUSIVE
