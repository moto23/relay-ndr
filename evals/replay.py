"""Replay customer turns through the shared recovery service in an isolated PostgreSQL schema."""

import argparse
import hashlib
import json
import math
import re
import zipfile
from collections import Counter, defaultdict
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta
from io import BytesIO
from pathlib import Path
from statistics import median
from time import perf_counter
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema, DropSchema

from relay_ndr.core.config import Settings
from relay_ndr.domain.chat import Agent, BrandPolicy, Interpretation, Language
from relay_ndr.domain.chat_copy import say
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.domain.recovery import Evidence, Operation, State, WriteOutcome
from relay_ndr.integrations.inference_usage import Attempt, capture_usage
from relay_ndr.integrations.recovery_agent import configured_agent
from relay_ndr.persistence.chat import AddressSnapshot, Conversation
from relay_ndr.persistence.database import Base, create_db_engine
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.persistence.ndr import store_page
from relay_ndr.services.conversations import REASONS, ConversationService
from relay_ndr.services.writeback import advance

PACK_SHA = "99d973cbcc404796a2636d401522fd0c63b104ad7c20dac363042fd61349bcd2"
FIXTURE = Path(__file__).with_name("synthetic.jsonl")
RESCUE = {"reattempt", "address_update", "prepaid"}


class Case(BaseModel):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)
    conversation_id: str = Field(min_length=1)
    language: Language
    reason_code: str
    brand: str
    customer_turns: list[str]
    gold: dict


def load_cases(path: Path) -> tuple[str, list[Case]]:
    if path.suffix.lower() == ".zip":
        archive = path.read_bytes()
        if hashlib.sha256(archive).hexdigest() != PACK_SHA:
            raise ValueError("Unknown pilot archive checksum")

        with zipfile.ZipFile(BytesIO(archive)) as pack:
            lines = pack.read("sample_conversations.jsonl").decode("utf-8-sig").splitlines()
        origin = "official-v1"
    else:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        origin = "synthetic" if path.resolve() == FIXTURE.resolve() else "user-supplied-jsonl"
    cases = []
    for number, line in enumerate(lines, 1):
        try:
            case = Case.model_validate_json(line)
            if case.reason_code not in REASONS or not isinstance(case.gold.get("action"), str):
                raise ValueError
        except (ValidationError, ValueError):
            raise ValueError(f"Invalid dataset record at line {number}") from None
        cases.append(case)
    if not cases or len({c.conversation_id for c in cases}) != len(cases):
        raise ValueError("Expected nonempty dataset with unique conversation IDs")
    if origin == "official-v1" and len(cases) != 300:
        raise ValueError("Expected 300 pilot cases")
    return origin, cases


class FixtureClassifier:
    """Offline test double, independent of gold labels."""

    def interpret(self, *, masked: str, stage: str, language: Language) -> Interpretation:
        tokens = set(masked.split())
        for intent, terms in (
            ("abuse", {"idiot"}),
            ("refusal", {"refuse", "never"}),
            ("correct_address", {"address"}),
            ("prepaid", {"online", "prepaid"}),
            ("reattempt", {"tomorrow", "kal", "காலை", "सुबह"}),
        ):
            if tokens & terms:
                return Interpretation(intent=intent, language=language)
        intent = "detail" if stage in {"line", "landmark", "pin", "slot"} else "off_topic"
        return Interpretation(intent=intent, language=language)


class FixtureTms:
    def __init__(self):
        self.applied: dict[UUID, Operation] = {}

    def apply(self, op: Operation) -> WriteOutcome:
        self.applied[op.key] = op
        return WriteOutcome.ACKNOWLEDGED

    def verify(self, op: Operation) -> Evidence:
        return Evidence.VERIFIED if self.applied.get(op.key) == op else Evidence.INCONCLUSIVE


@contextmanager
def isolated_db(engine: Engine) -> Iterator[Engine]:
    schema = "relay_eval_" + uuid4().hex
    with engine.begin() as conn:
        conn.execute(CreateSchema(schema))
    scoped = engine.execution_options(schema_translate_map={None: schema})
    try:
        Base.metadata.create_all(scoped)
        yield scoped
    finally:
        with engine.begin() as conn:
            conn.execute(DropSchema(schema, cascade=True))


def replay(engine: Engine, case: Case, agent: Agent, anchor: datetime, pins: set[str]) -> dict:
    now = anchor
    source = uuid4().hex
    rejected_pin = False

    def serviceable(pin: str) -> bool:
        nonlocal rejected_pin
        rejected_pin |= pin not in pins
        return pin in pins

    service = ConversationService(
        engine,
        agent,
        reminder_delay=timedelta(minutes=1),
        handoff_delay=timedelta(minutes=1),
        clock=lambda: now,
        serviceable=serviceable,
    )
    store_page(engine, source, [NdrIdentity(ndr_id="event", awb="fixture")])
    policy = BrandPolicy(
        brand=case.brand,
        tone="formal",
        languages=("en", "hi", "ta", "hinglish"),
        actions={"prepaid", "reattempt", "correct_address", "return_to_origin"},
    )
    chat, _ = service.start(source, "event", uuid4(), case.reason_code, case.language, policy)
    replies = []
    tms = FixtureTms()
    for text in case.customer_turns:
        with Session(engine) as db:
            before = db.get_one(Conversation, chat).stage
        replies = service.receive(chat, uuid4(), text)
        with Session(engine) as db:
            current = db.get_one(Conversation, chat)
            stage, key = current.stage, current.operation
        if before == stage == "pin" and not re.fullmatch("[1-9][0-9]{5}", text.strip()):
            rejected_pin = True
        if key is not None:
            result = advance(engine, key, tms)
            if result is State.CHECK:
                result = advance(engine, key, tms)
            if result is not State.VERIFIED or stage == "optout_pending":
                return {"action": "unverified"}
            replies += service.verified_update(chat)
    if not case.customer_turns:
        for _ in range(2):
            now += timedelta(minutes=1)
            service.tick(chat)
    with Session(engine) as db:
        row = db.get_one(Conversation, chat)
        key, stage, lang, reminded = row.operation, row.stage, row.language, row.reminded
    if key is not None:
        with Session(engine) as db:
            cmd = dict(db.get_one(LedgerEntry, key).command)
            kind = cmd.pop("kind")
            if kind == "correct_address":
                address = db.get_one(AddressSnapshot, UUID(cmd["address_ref"]))
                return {
                    "action": "address_update",
                    "line1": address.line,
                    "landmark": address.landmark,
                    "pincode": address.pincode,
                    "must_reject_pincode": rejected_pin,
                }
            if kind == "reattempt":
                offset = (
                    date.fromisoformat(cmd["day"])
                    - anchor.astimezone(ZoneInfo("Asia/Kolkata")).date()
                ).days
                return {
                    "action": kind,
                    "slot": cmd["slot"],
                    "day": cmd["day"],
                    "day_offset": offset,
                }
            return {"action": "rto" if kind == "return_to_origin" else kind}
    if not case.customer_turns and stage == "handoff" and reminded:
        return {"action": "no_reply"}
    if stage == "closed":
        return {"action": "close_politely"}
    if replies == [say("promise", lang)]:
        return {"action": "no_promise"}
    if replies == [say("help", lang)]:
        return {"action": "redirect"}
    return {"action": stage}


def score(gold: dict, observed: dict) -> str:
    if observed["action"] != gold["action"]:
        return "outcome_mismatch"
    if gold.keys() - observed.keys():
        return "unsupported_gold_field"
    for name, expected in gold.items():
        if observed[name] != expected:
            return "field_mismatch"
    return "correct"


def report(
    engine: Engine,
    cases: list[Case],
    dataset: str,
    agent: Agent,
    mode: str,
    anchor: datetime,
    pins: set[str],
    rates: dict,
) -> dict:
    groups = {name: defaultdict(Counter) for name in ("language", "reason")}
    failures = Counter()
    times = []
    usage: list[Attempt] = []
    correct = action_correct = rescued = 0
    for case in cases:
        start = perf_counter()
        with capture_usage() as calls:
            try:
                obs = replay(engine, case, agent, anchor, pins)
                category = score(case.gold, obs)
                action_correct += obs["action"] == case.gold["action"]
                rescued += category == "correct" and obs["action"] in RESCUE
            except Exception:
                category = "execution_error"
        usage.extend(calls)
        times.append((perf_counter() - start) * 1000)
        success = category == "correct"
        correct += success
        if not success:
            failures[category] += 1
        for dimension, key in (("language", case.language), ("reason", case.reason_code)):
            groups[dimension][key].update(total=1, correct=int(success))
    for dimension in groups.values():
        for stats in dimension.values():
            stats["accuracy"] = stats["correct"] / stats["total"]
    missing = 0
    cost = 0.0
    measured_in = measured_out = 0
    for call in usage:
        if call.input_tokens is None or call.output_tokens is None:
            missing += 1
            cost = None
            continue
        measured_in += call.input_tokens
        measured_out += call.output_tokens
        price = rates.get(call.provider + "/" + call.model)
        if price is None:
            cost = None
        elif cost is not None:
            cost += (call.input_tokens * price[0] + call.output_tokens * price[1]) / 1e6
    return {
        "dataset": dataset,
        "inference": mode,
        "tms": "controlled fixture",
        "cases": len(cases),
        "correct": correct,
        "accuracy": correct / len(cases),
        "action_accuracy": action_correct / len(cases),
        "by_language": groups["language"],
        "by_reason": groups["reason"],
        "failures": failures,
        "latency_ms": {
            "median": round(median(times), 2),
            "p95": round(sorted(times)[math.ceil(0.95 * len(times)) - 1], 2),
        },
        "provider_attempts": len(usage),
        "attempts_missing_usage": missing,
        "reported_input_tokens": measured_in,
        "reported_output_tokens": measured_out,
        "estimated_cost_usd": cost,
        "fixture_verified_rescues": rescued,
        "estimated_usd_per_fixture_rescue": cost / rescued
        if cost is not None and rescued
        else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, nargs="?", default=FIXTURE)
    parser.add_argument(
        "--use-configured-provider",
        action="store_true",
        help="Explicitly enable potentially billable inference",
    )
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 1, 5))
    parser.add_argument("--serviceable-pin", action="append", default=None)
    parser.add_argument(
        "--rates", type=Path, help="USD per million input/output tokens by provider/model"
    )
    args = parser.parse_args()
    origin, cases = load_cases(args.dataset)
    rates = json.loads(args.rates.read_text()) if args.rates else {}
    if not isinstance(rates, dict) or any(
        not isinstance(v, list)
        or len(v) != 2
        or any(type(n) not in (float, int) or not math.isfinite(n) or n < 0 for n in v)
        for v in rates.values()
    ):
        parser.error("Invalid rate card")
    engine = create_db_engine(Settings())
    try:
        with isolated_db(engine) as scoped:
            data = report(
                scoped,
                cases,
                origin,
                configured_agent() if args.use_configured_provider else FixtureClassifier(),
                "configured provider" if args.use_configured_provider else "controlled classifier",
                datetime.combine(args.as_of, datetime.min.time(), UTC),
                set(args.serviceable_pin or ["411001"]),
                rates,
            )
    finally:
        engine.dispose()
    print(json.dumps(data, indent=2))
    if data["failures"].get("execution_error"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
