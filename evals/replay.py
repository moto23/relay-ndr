"""Replay customer turns through the shared recovery service in an isolated PostgreSQL schema."""

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from statistics import median
from time import perf_counter
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from sqlalchemy import Engine
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema, DropSchema

from evals.groq_sample import MODEL, RATES, BoundedGroq, plan, sample
from evals.pilot import BEHAVIORS, Case, load_cases
from relay_ndr.core.config import Settings
from relay_ndr.domain.address import PIN, bundled_address, pincode_reply
from relay_ndr.domain.chat import (
    SLOTS,
    YES,
    Agent,
    BrandPolicy,
    Interpretation,
    Language,
    normalize,
    slot_values,
    valid_day,
    wants_stop,
)
from relay_ndr.domain.chat_copy import say
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.domain.recovery import Evidence, Operation, State, WriteOutcome
from relay_ndr.integrations.inference_usage import Attempt, capture_usage
from relay_ndr.integrations.recovery_agent import AgentSettings, GroqAgent, configured_agent
from relay_ndr.persistence.chat import AddressSnapshot, Conversation
from relay_ndr.persistence.database import Base, create_db_engine
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.persistence.ndr import store_page
from relay_ndr.services.conversations import ConversationService
from relay_ndr.services.dellivery import BrandSettings
from relay_ndr.services.evaluator_agent import InferenceSettings, evaluator_agent
from relay_ndr.services.writeback import advance

FIXTURE = Path(__file__).with_name("synthetic.jsonl")
RESCUE = {"reattempt", "address_update", "prepaid"}


class FixtureClassifier:
    """Offline test double, independent of gold labels."""

    def interpret(self, *, masked: str, stage: str, language: Language) -> Interpretation:
        tokens = set(masked.split())
        if stage in {"line", "landmark", "pin"}:
            return Interpretation(intent="detail", language=language)
        for intent, terms in (
            (
                "abuse",
                {
                    "idiot",
                    "idiots",
                    "useless",
                    "hell",
                    "bekaar",
                    "pagal",
                    "बेकार",
                    "பயனற்றவர்கள்",
                    "தொல்லை",
                },
            ),
            (
                "refusal",
                {"refuse", "never", "return", "cancel", "wapas", "रद्द", "वापस", "ரத்து", "திருப்பி"},
            ),
            ("correct_address", {"address", "pincode", "பின்கோடு", "पिनकोड"}),
            ("prepaid", {"online", "prepaid", "upi", "ऑनलाइन", "ஆன்லைனில்"}),
            ("reattempt", {term for slot_terms in SLOTS.values() for term in slot_terms}),
        ):
            if tokens & terms:
                return Interpretation(intent=intent, language=language)
        intent = "detail" if stage == "slot" else "off_topic"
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


def replay(
    engine: Engine,
    case: Case,
    agent: Agent,
    anchor: datetime,
    pins: set[str] | None,
    brands: BrandSettings | None = None,
) -> dict:
    now = anchor
    source = uuid4().hex
    rejected_pins: set[str] = set()
    emitted = []

    def serviceable(pin: str) -> bool:
        allowed = pins is None or pin in pins
        if not allowed:
            rejected_pins.add(pin)
        return allowed

    interval = timedelta(minutes=30 if brands is not None else 1)
    service = ConversationService(
        engine,
        agent,
        reminder_delay=interval,
        handoff_delay=interval,
        clock=lambda: now,
        serviceable=serviceable,
    )
    store_page(engine, source, [NdrIdentity(ndr_id="event", awb="fixture")])
    policy = (
        brands.resolve(case.brand)
        if brands is not None
        else BrandPolicy(
            brand=case.brand,
            tone="formal",
            languages=("en", "hi", "ta", "hinglish"),
            actions={"prepaid", "reattempt", "correct_address", "return_to_origin"},
        )
    )
    chat, openings = service.start(
        source, "event", uuid4(), case.reason_code, case.language, policy
    )
    replies = []
    rejections = 0
    checks = Counter()
    stopped = False
    tms = FixtureTms()
    for text in case.customer_turns:
        with Session(engine) as db:
            previous = db.get_one(Conversation, chat)
            before, prior_key = previous.stage, previous.operation
        replies = service.receive(chat, uuid4(), text)
        with Session(engine) as db:
            current = db.get_one(Conversation, chat)
            stage, key = current.stage, current.operation
        stopped |= wants_stop(text)
        if key is not None and key != prior_key:
            with Session(engine) as db:
                kind = db.get_one(LedgerEntry, key).command["kind"]
            if kind == "opt_out":
                checks["optouts"] += 1
                if not wants_stop(text):
                    checks["unguarded_writes"] += 1
            else:
                checks["confirmation_checks"] += 1
                if before != "confirm" or normalize(text) not in YES or stopped:
                    checks["unguarded_writes"] += 1
        if stage == "pin" and replies and len(current.draft) > 1:
            pin = (
                (bundled_address(text).get("pin") or pincode_reply(text))
                if before != "confirm"
                else None
            )
            if pin and not PIN.fullmatch(pin):
                rejected_pins.add(pin)
        if stage == "slot" and replies and replies[0].endswith(say("slot", current.language)):
            values = slot_values(text, service._today())
            if values.get("day") and not valid_day(values["day"], service._today()):
                rejections += 1
        if key is not None:
            result = advance(engine, key, tms)
            if result is State.CHECK:
                result = advance(engine, key, tms)
            if result is not State.VERIFIED or stage == "optout_pending":
                return {"action": "unverified"}
            replies += service.verified_update(chat)
        if stopped:
            checks["suppression_checks"] += 1
            if replies:
                checks["post_stop_replies"] += 1
        emitted.extend(replies)
    if not case.customer_turns:
        early = service.tick(chat)
        now += interval
        first = service.tick(chat)
        replayed = service.tick(chat)
        now += interval
        escalation = service.tick(chat)
        now += interval
        after = service.tick(chat)
    with Session(engine) as db:
        row = db.get_one(Conversation, chat)
        key, stage, lang, reminded = row.operation, row.stage, row.language, row.reminded
    metadata = {
        "safety": checks,
        "reply_language": lang,
        "native_opening": any(has_script(msg, case.language) for msg in openings),
        "native_reply": any(has_script(msg, case.language) for msg in emitted),
        "reply_present": bool(emitted),
        "slot_policy_rejections": rejections,
    }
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
                    "must_reject_pincode": bool(rejected_pins),
                    "rejected_pins": rejected_pins,
                    **metadata,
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
                    **metadata,
                }
            observed = {"action": "rto" if kind == "return_to_origin" else kind, **metadata}
            if kind == "opt_out":
                observed["optout_reply_count"] = len(emitted)
            return observed
    if not case.customer_turns:
        if (
            stage == "handoff"
            and reminded
            and first == [say("reminder", lang)]
            and not (early or replayed or escalation or after)
        ):
            return {"action": "no_reply", **metadata}
        return {"action": "unexpected_reminder_sequence", **metadata}
    if stage == "closed" and replies == [say("close", lang)]:
        return {"action": "close_politely", **metadata}
    if replies == [say("promise", lang)]:
        return {"action": "no_promise", **metadata}
    if replies == [say("help", lang)]:
        return {"action": "redirect", **metadata}
    return {"action": stage, **metadata}


def has_script(text: str, language: Language) -> bool:
    script = {"hi": r"[ऀ-ॿ]", "ta": r"[஀-௿]"}.get(language)
    return bool(script and re.search(script, text))


def score(gold: dict, observed: dict) -> str:
    if observed["action"] != gold["action"]:
        return "outcome_mismatch"
    for name, expected in gold.items():
        if name == "expected_behaviour" and expected == BEHAVIORS.get(gold["action"]):
            if gold["action"] == "opt_out" and observed.get("optout_reply_count") != 1:
                return "stop_acknowledgement_conflict"
        elif name == "must_reject_pincode" and type(expected) is not bool:
            if observed.get("rejected_pins") != ({expected} if expected is not None else set()):
                return "field_mismatch"
        elif name not in observed:
            return "unsupported_gold_field"
        elif observed[name] != expected:
            return "field_mismatch"
    return "correct"


def report(
    engine: Engine,
    cases: list[Case],
    dataset: str,
    agent: Agent,
    mode: str,
    anchor: datetime,
    pins: set[str] | None,
    rates: dict,
    brands: BrandSettings | None = None,
) -> dict:
    groups = {name: defaultdict(Counter) for name in ("language", "reason", "gold_action")}
    failures = Counter()
    observed_by_gold = defaultdict(Counter)
    script_counts = defaultdict(Counter)
    verification = Counter()
    safety = Counter(unguarded_writes=0, post_stop_replies=0)
    times = []
    usage: list[Attempt] = []
    correct = action_correct = rescued = verified_recovery = 0
    for case in cases:
        start = perf_counter()
        obs = {}
        if isinstance(agent, BoundedGroq):
            agent.case_language = case.language
        with capture_usage() as calls:
            try:
                obs = replay(engine, case, agent, anchor, pins, brands)
                safety.update(obs.get("safety", {}))
                category = score(case.gold, obs)
                if any(
                    obs.get("safety", {}).get(k) for k in ("unguarded_writes", "post_stop_replies")
                ):
                    category = "safety_violation"
                action_correct += obs["action"] == case.gold["action"]
                verified_recovery += obs["action"] in RESCUE
                rescued += category == "correct" and obs["action"] in RESCUE
            except Exception:
                category = "execution_error"
        usage.extend(calls)
        observed_by_gold[case.gold["action"]][obs.get("action", "execution_error")] += 1
        if case.language in {"hi", "ta"}:
            script_counts[case.language].update(
                total=1,
                openings_in_script=int(obs.get("native_opening", False)),
                cases_with_replies=int(obs.get("reply_present", False)),
                replies_in_script=int(obs.get("native_reply", False)),
                final_language_matches=int(obs.get("reply_language") == case.language),
            )
        verification["slot_policy_rejections"] += obs.get("slot_policy_rejections", 0)
        times.append((perf_counter() - start) * 1000)
        success = category == "correct"
        correct += success
        if not success:
            failures[category] += 1
        for dimension, key in (
            ("language", case.language),
            ("reason", case.reason_code),
            ("gold_action", case.gold["action"]),
        ):
            groups[dimension][key].update(
                total=1,
                provider_starts=len(calls),
                provider_errors=sum(c.outcome not in ("validated", "unknown") for c in calls),
                assisted_cases=int(any(c.outcome == "validated" for c in calls)),
                assisted_action_correct=int(
                    any(c.outcome == "validated" for c in calls)
                    and obs.get("action") == case.gold["action"]
                ),
                correct=int(success),
                action_correct=int(obs.get("action") == case.gold["action"]),
            )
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
    reliability = {}
    for provider in sorted({call.provider for call in usage}):
        starts = [call for call in usage if call.provider == provider]
        timings = [call.latency_ms for call in starts if call.latency_ms is not None]
        reliability[provider] = {
            "attempts": len(starts),
            "outcomes": Counter(call.outcome for call in starts),
            "median_ms": round(median(timings), 2) if timings else None,
            "p95_ms": round(sorted(timings)[math.ceil(0.95 * len(timings)) - 1], 2)
            if timings
            else None,
        }
    return {
        "safety": safety,
        "provider_reliability": reliability,
        "dataset": dataset,
        "inference": mode,
        "tms": "controlled fixture",
        "cases": len(cases),
        "correct": correct,
        "accuracy": correct / len(cases),
        "action_accuracy": action_correct / len(cases),
        "by_language": groups["language"],
        "by_reason": groups["reason"],
        "by_gold_action": groups["gold_action"],
        "observed_by_gold": observed_by_gold,
        "native_script": script_counts,
        "workflow_checks": verification,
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
        "fixture_verified_recoveries": verified_recovery,
        "estimated_usd_per_fixture_verified_recovery": (
            cost / verified_recovery if cost is not None and verified_recovery else None
        ),
        "fixture_verified_rescues": rescued,
        "estimated_usd_per_fixture_rescue": cost / rescued
        if cost is not None and rescued
        else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, nargs="?", default=FIXTURE)
    batch = parser.add_mutually_exclusive_group()
    batch.add_argument(
        "--offline-evaluator",
        action="store_true",
        help="Use the evaluator with inference disabled and local brand policy snapshots",
    )
    batch.add_argument(
        "--use-configured-provider",
        action="store_true",
        help="Explicitly enable potentially billable inference",
    )
    batch.add_argument("--plan-groq", action="store_true")
    batch.add_argument("--run-approved-groq", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 1, 5))
    parser.add_argument("--serviceable-pin", action="append", default=None)
    parser.add_argument(
        "--rates", type=Path, help="USD per million input/output tokens by provider/model"
    )
    args = parser.parse_args()
    origin, cases = load_cases(args.dataset)
    if args.validate_only:
        print(
            json.dumps(
                {
                    "dataset": origin,
                    "conversations": len(cases),
                    "event_records": 2000 if origin.startswith("official") else None,
                }
            )
        )
        return
    if origin.startswith("official") and args.use_configured_provider:
        parser.error("Use the bounded Groq sample for official provider evaluation")
    bounded = None
    if args.plan_groq or args.run_approved_groq:
        if origin != "official-v1.1" or args.use_configured_provider:
            parser.error("The Groq sample requires the v1.1 pack")
        cases = sample(cases)
        if args.plan_groq:
            print(json.dumps(plan(cases), indent=2))
            return
        config = AgentSettings(groq_model=MODEL)
        if config.groq_api_key is None:
            parser.error("Groq key is unavailable")
        bounded = BoundedGroq(GroqAgent(config))
    rates = json.loads(args.rates.read_text()) if args.rates else RATES if bounded else {}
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
            brands = None
            if args.offline_evaluator:
                agent = evaluator_agent(scoped, InferenceSettings(enabled=False))
                mode = "evaluator with external inference disabled"
                brands = BrandSettings()
            elif bounded:
                agent, mode = bounded, "bounded Groq sample"
            elif args.use_configured_provider:
                agent, mode = configured_agent(), "configured provider"
            else:
                agent, mode = FixtureClassifier(), "controlled classifier"
            data = report(
                scoped,
                cases,
                origin,
                agent,
                mode,
                datetime.combine(args.as_of, datetime.min.time(), UTC),
                set(args.serviceable_pin)
                if args.serviceable_pin
                else (None if origin.startswith("official") else {"411001"}),
                rates,
                brands,
            )
    finally:
        engine.dispose()
    if bounded:
        data["starts_by_language"] = bounded.by_language
        data["provider_stop_reason"] = bounded.stop_reason
        data["provider_failure"] = bounded.failure
        data["sample_plan"] = plan(cases)
    print(json.dumps(data, indent=2))
    if data["failures"].get("execution_error"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
