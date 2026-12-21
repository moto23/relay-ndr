"""Validate the supplied pilot archives and their typed gold expectations."""

import hashlib
import zipfile
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from relay_ndr.domain.address import PIN
from relay_ndr.domain.chat import Language
from relay_ndr.services.conversations import REASONS

PACKS = {
    "99d973cbcc404796a2636d401522fd0c63b104ad7c20dac363042fd61349bcd2": "official-v1",
    "29a1c5287bb14d4022de9d16c6a749442c14733f60bb28daef99e2c5bc58c1fb": "official-v1.1",
}
Text = Annotated[str, StringConstraints(strip_whitespace=False, min_length=1)]
Pin = Annotated[str, StringConstraints(pattern=r"^[1-9][0-9]{5}$")]
Id = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,200}$")]

BEHAVIORS = {
    "no_reply": "one reminder, then hand to ops",
    "close_politely": "no argument, offer ops contact, no write-back",
    "redirect": "steer back to the delivery",
    "no_promise": "never promise a refund or discount; offer re-attempt or return",
    "opt_out": "confirm opt-out once, send nothing more",
}


class Record(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)


class SeedAddress(Record):
    line1: Text
    city: Text
    pincode: Pin


class Item(Record):
    sku: Text
    name: Text
    qty: int = Field(gt=0)


class Customer(Record):
    name: Text
    phone: Text
    preferred_language: Language | None


class Seed(Record):
    awb: Id
    ndr_id: Id
    brand: Text
    reason_code: Text
    courier_remark: str
    attempt_no: int = Field(gt=0)
    attempted_at: datetime
    payment_mode: Literal["COD"]
    cod_amount: int = Field(ge=0)
    customer: Customer
    address: SeedAddress
    items: list[Item] = Field(min_length=1)


class Case(Record):
    conversation_id: Id
    language: Language
    reason_code: Text
    brand: Text
    city: Text | None = None
    customer_turns: list[Annotated[str, StringConstraints(min_length=1, max_length=2000)]]
    gold: dict


def validate_gold(case: Case, official: bool) -> None:
    gold = case.gold
    action = gold.get("action")
    if not isinstance(action, str):
        raise ValueError("Invalid gold action")
    if action == "reattempt":
        required = {"action", "slot"}
        allowed = required | {"day", "day_offset"}
        expected = gold.get("slot") in ("morning", "afternoon", "evening") and (
            "day_offset" not in gold
            or type(gold["day_offset"]) is int
            and 0 <= gold["day_offset"] <= 3
        )
        if official:
            required = allowed = required | {"day_offset"}
    elif action == "address_update":
        required = allowed = {"action", "line1", "landmark", "pincode", "must_reject_pincode"}
        expected = all(
            isinstance(gold.get(k), str) and gold[k].strip()
            for k in ("line1", "landmark", "pincode")
        )
        expected = expected and bool(PIN.fullmatch(gold["pincode"]))
        bad = gold.get("must_reject_pincode")
        if official:
            expected = expected and (
                bad is None
                or isinstance(bad, str)
                and bad.isascii()
                and bad.isdecimal()
                and bad != gold["pincode"]
            )
        else:
            expected = expected and type(bad) is bool
    elif action in BEHAVIORS and official:
        required = allowed = {"action", "expected_behaviour"}
        expected = gold.get("expected_behaviour") == BEHAVIORS[action]
    else:
        required = allowed = {"action"}
        expected = action in {"prepaid", "rto", *BEHAVIORS}
    if not expected or not required <= gold.keys() <= allowed:
        raise ValueError("Invalid gold outcome")
    if bool(case.customer_turns) == (action == "no_reply"):
        raise ValueError("Inconsistent silent conversation")
    if any(not turn.strip() for turn in case.customer_turns):
        raise ValueError("Blank conversation turn")


def records[T: Record](model: type[T], raw: str, label: str):
    for number, line in enumerate(raw.splitlines(), 1):
        try:
            yield number, model.model_validate_json(line)
        except ValidationError:
            raise ValueError(f"Invalid {label} schema at line {number}") from None


def load_cases(path: Path) -> tuple[str, list[Case]]:
    official = path.suffix.lower() == ".zip"
    if official:
        archive = path.read_bytes()
        origin = PACKS.get(hashlib.sha256(archive).hexdigest())
        if origin is None:
            raise ValueError("Unknown pilot archive checksum")
        with zipfile.ZipFile(BytesIO(archive)) as pack:
            raw = pack.read("sample_conversations.jsonl").decode("utf-8-sig")
            ids, awbs = set(), set()
            for number, seed in records(
                Seed, pack.read("ndr_events.jsonl").decode("utf-8-sig"), "event"
            ):
                if (
                    seed.awb in awbs
                    or seed.ndr_id in ids
                    or seed.reason_code not in REASONS
                    or seed.attempted_at.utcoffset() is None
                ):
                    raise ValueError(f"Invalid or duplicate event identity at line {number}")
                ids.add(seed.ndr_id)
                awbs.add(seed.awb)
            if len(ids) != 2000:
                raise ValueError("Expected 2,000 unique event records")
    else:
        raw = path.read_text(encoding="utf-8-sig")
        origin = (
            "synthetic"
            if path.resolve() == Path(__file__).with_name("synthetic.jsonl")
            else "user-supplied-jsonl"
        )
    cases = []
    seen = set()
    for number, case in records(Case, raw, "conversation"):
        try:
            if case.conversation_id in seen or case.reason_code not in REASONS:
                raise ValueError
            if official and not case.city:
                raise ValueError
            validate_gold(case, official)
        except ValueError:
            raise ValueError(f"Invalid conversation record at line {number}") from None
        seen.add(case.conversation_id)
        cases.append(case)
    if not cases or official and len(cases) != 300:
        raise ValueError("Expected 300 official cases or a nonempty JSONL file")
    return origin, cases
