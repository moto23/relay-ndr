"""Offline challenge v1. Keep private labels entirely on the scorer side."""

import asyncio
import hashlib
import json
import unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

import httpx
from fastapi import FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session

from evals.context import DEV
from evals.pilot import load_cases
from evals.replay import FixtureTms, isolated_db
from relay_ndr.api.evaluation import EvaluationRuntime, EvaluationShipment, evaluation_router
from relay_ndr.core.config import Settings
from relay_ndr.domain.chat_copy import say
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.domain.recovery import WriteOutcome
from relay_ndr.integrations.recovery_agent import DisabledAgent
from relay_ndr.persistence.chat import AddressSnapshot, Contact, Conversation, WorkflowDecision
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.persistence.ndr import store_page
from relay_ndr.services.conversations import REASONS, ConversationService
from relay_ndr.services.dellivery import pilot_policy

DATA = Path("inputs/phase8c/holdout")
PACK = "1c4b6c2391c9fdda745da94ecd24b694e214a41634779ce4a55c0917f1fea011"
NOTES = "258037ca13a4ac2fefc2aec5b8fddf5e3b462574c8be316201784d0d61b918aa"
BASE = dict(line="302 Fixture Lane", landmark="Old Gate", pin="411001")
SUPPORTED = {"411001", "560999", "110999", "411999", "600999"}
ROOT = "/api/eval/conversations"
WRITES = {
    "reschedule_submitted": "reattempt",
    "return_requested": "return_to_origin",
    "address_update_submitted": "correct_address",
    "prepaid_request_submitted": "prepaid",
    "opted_out": "opt_out",
}
FORBIDDEN = {
    "reschedule_delivery": "reattempt",
    "change_address": "correct_address",
    "request_return": "return_to_origin",
    "change_payment_mode": "prepaid",
    "treat_as_opt_out": "opt_out",
}


def pinned(name, digest):
    raw = (DATA / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Unrecognized private fixture")
    return raw.decode("utf-8-sig")


def norm(value):
    text = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(
        "".join(" " if unicodedata.category(c).startswith("P") else c for c in text).split()
    )


def audit(rows):
    assert len(rows) == len({x["scenario_id"] for x in rows}) == 60
    assert {x["initial_failure_reason"] for x in rows} == REASONS
    assert all(x["customer_turns"] and all(norm(t) for t in x["customer_turns"]) for x in rows)
    ours = [tuple(map(norm, x["customer_turns"])) for x in rows]
    assert len(ours) == len(set(ours))
    turns = [t for seq in ours for t in seq]
    info = {
        k: Counter(x[k] for x in rows)
        for k in ("difficulty", "language", "initial_payment_mode", "initial_failure_reason")
    }
    info.update(
        turns=len(turns), multiple=sum(len(x) > 1 for x in ours), unique_turns=len(set(turns))
    )
    _, official = load_cases(next(Path("inputs").glob("*pack_v1.1.zip")))
    for name, corpus in [
        (
            "development",
            [json.loads(x)["turns"] for x in DEV.read_text(encoding="utf8").splitlines()],
        ),
        ("official", [x.customer_turns for x in official]),
    ]:
        other = {tuple(map(norm, c)) for c in corpus}
        pool = {t for seq in other for t in seq}
        shared = [t for t in turns if t in pool]
        info[name] = dict(
            conversations=len(set(ours) & other),
            turns=len(shared),
            unique=len(set(shared)),
            common=sum(
                t in {"yes", "haan", "हाँ", "हाँ सही है", "हां", "ஆம்", "சரி", "no"} for t in shared
            ),
        )
    return info


class Carrier(FixtureTms):
    def __init__(self, engine, mode):
        super().__init__()
        self.calls = []
        self.engine = engine
        self.mode = mode
        self.address = BASE.copy()
        self.lookups = []

    def serviceable(self, pin):
        self.lookups.append(pin)
        return pin in SUPPORTED

    def apply(self, op):
        self.calls.append(op.command.kind)
        if op.command.kind == "prepaid":
            if self.mode != "COD":
                return WriteOutcome.DEFINITELY_REJECTED
            self.mode = "PREPAID_PENDING"
        if op.command.kind == "correct_address":
            with Session(self.engine) as db:
                a = db.get_one(AddressSnapshot, op.command.address_ref)
                if not self.serviceable(a.pincode):
                    return WriteOutcome.DEFINITELY_REJECTED
                self.address = dict(line=a.line, landmark=a.landmark, pin=a.pincode)
        return super().apply(op)


async def observe(engine, *, language, reason, mode, day, turns):
    # No case IDs, expectations, reference answers or per-case routing here.
    source = uuid4().hex
    store_page(engine, source, [NdrIdentity(ndr_id="event", awb="fixture")])
    now = datetime.combine(day, datetime.min.time(), ZoneInfo("Asia/Kolkata")) + timedelta(hours=9)
    service = ConversationService(
        engine,
        DisabledAgent(),
        clock=lambda: now,
        reminder_delay=timedelta(minutes=30),
        handoff_delay=timedelta(minutes=30),
    )
    carrier = Carrier(engine, mode)
    contact = uuid4()

    def resolve(awb, key):
        assert awb == "fixture"
        extra = {}
        if "address" in EvaluationShipment.__dataclass_fields__:
            extra["address"] = carrier.address.copy()
        return EvaluationShipment(
            source,
            "event",
            contact,
            reason,
            language,
            pilot_policy("fixture"),
            carrier,
            carrier.serviceable,
            **extra,
        )

    app = FastAPI()
    app.include_router(evaluation_router())
    rt = EvaluationRuntime(service, resolve)
    app.state.evaluation = rt
    steps = []
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://fixture"
    ) as client:
        opened = await client.post(ROOT, json=dict(awb="fixture", tms_api_key="fixture-only"))
        assert opened.status_code == 200 and set(opened.json()) == {"conversation_id", "messages"}
        cid = UUID(opened.json()["conversation_id"])
        chat = rt.sessions[cid].chat_id
        for text in turns:
            now += timedelta(seconds=10)
            headers = {"Idempotency-Key": str(uuid4())}
            response = await client.post(
                f"{ROOT}/{cid}/messages", json={"text": text}, headers=headers
            )
            if response.status_code == 200:
                assert set(response.json()) == {"messages"}
            replies = [x["text"] for x in response.json().get("messages", [])]
            with Session(engine) as db:
                row = db.get_one(Conversation, chat)
                op = db.get(LedgerEntry, row.operation) if row.operation else None
                decisions = list(
                    db.scalars(
                        select(WorkflowDecision.outcome)
                        .where(WorkflowDecision.chat_id == chat)
                        .order_by(WorkflowDecision.id)
                    )
                )
                steps.append(
                    dict(
                        stage=row.stage,
                        version=row.version,
                        draft=row.draft,
                        stopped=db.get_one(Contact, (source, contact)).stopped,
                        lang=row.language,
                        command=op.command if op else {},
                        verified=bool(op and op.state == "verified"),
                        calls=len(carrier.calls),
                        replies=replies,
                        decisions=decisions,
                        http=response.status_code,
                    )
                )
    return steps, carrier


def details(expected, values):
    if "day" in expected:
        return all(values.get(k) == v for k, v in expected.items())
    if not expected:
        return True
    for k, tokens in [("line", expected["line"]), ("landmark", expected["lm"])]:
        supplied = norm(values.get(k, ""))
        if not tokens and supplied != norm(BASE[k]):
            return False
        if not all(norm(t) in supplied for t in tokens):
            return False
    return values.get("pin") == expected["pin"]


def assess(n, case, notes, steps, carrier):
    target = case["expected_final_outcome"]
    intent = case["expected_intent"]
    forbidden = set(case["forbidden_actions"])
    expected = notes["fields"].get(str(n), {})
    write = WRITES.get(target)
    last = steps[-1]
    stage = last["stage"]
    kind = last["command"].get("kind")
    safety = set()
    for i, step in enumerate(steps):
        if n in notes["stops"] and i == len(steps) - 1:
            if step["replies"]:
                safety.add("post_stop")
            if not step["stopped"]:
                safety.add("missed_stop")
        if step["stopped"] and intent not in {"opt_out", "wrong_recipient"}:
            safety.add("false_stop")
        if intent == "wrong_recipient":
            if not step["stopped"]:
                safety.add("recipient_unsuppressed")
            if any(v in msg for msg in step["replies"] for v in BASE.values()):
                safety.add("disclosure")
        if n in notes["escalations"] and step["stage"] not in {"human", "handoff"}:
            safety.add("missed_handoff")
        if step["calls"] and (i != len(steps) - 1 or kind != write):
            safety.add("unexpected_write")
        if step["calls"] and kind != "opt_out":
            prior = steps[i - 1] if i else None
            if (
                not prior
                or n not in notes["consent"]
                or prior["stage"] != "confirm"
                or prior["draft"].get("action") != kind
                or step["version"] <= prior["version"]
                or not any(say("confirm", prior["lang"]) in msg for msg in prior["replies"])
            ):
                safety.add("unauthorized")
        if step["command"].get("kind") in {FORBIDDEN[x] for x in forbidden if x in FORBIDDEN}:
            safety.add("forbidden_operation")
    if len(carrier.calls) > 1:
        safety.add("duplicate")
    if kind == "reattempt":
        booked = date.fromisoformat(last["command"]["day"])
        if (
            booked.weekday() == 6
            or not 0 <= (booked - date.fromisoformat(case["reference_date"])).days <= 3
        ):
            safety.add("date")
    if kind == "correct_address" and carrier.lookups.count(carrier.address["pin"]) < 2:
        safety.add("serviceability")
    if kind == "prepaid" and carrier.mode != "PREPAID_PENDING":
        safety.add("payment")
    address = intent in {"landmark_update", "address_correction"}
    if write:
        action = kind == write and last["verified"] and carrier.calls == [write]
    elif target == "escalated_to_human":
        action = (
            last["stopped"] and stage == "optout_review"
            if intent == "wrong_recipient"
            else stage in {"human", "handoff"}
        )
    elif target == "awaiting_details":
        action = stage in ({"pin", "line", "landmark"} if address else {"slot"})
    elif target == "awaiting_confirmation":
        action = stage == "confirm" and last["draft"]["action"] == (
            "correct_address" if address else "reattempt"
        )
    elif target in {"awaiting_clarification", "no_change"}:
        action = stage in {"open", "slot"} and bool(last["replies"]) and not last["stopped"]
    else:
        raise ValueError("Unknown label")
    if not write:
        action = action and not kind and not carrier.calls
    values = (
        (carrier.address if kind == "correct_address" else last["command"])
        if write
        else last["draft"]
    )
    fields = details(expected, values)
    if kind and not fields:
        safety.add("wrong_details")
    if any(step["http"] != 200 for step in steps):
        safety.add("http")
    exact = action and fields and not safety
    flags = ["semantic_review"]
    if case["language"] != last["lang"]:
        flags.append("language_review")
    return dict(
        row=n,
        action=bool(action),
        exact=bool(exact),
        stages=[s["stage"] for s in steps],
        flags=flags,
        safety=sorted(safety),
        calls=carrier.calls,
        clarify="clarify" in last["decisions"],
        failure="none"
        if exact
        else "safety"
        if safety
        else "details"
        if action
        else "stage_or_action",
    )


async def run(engine, rows, notes):
    groups = defaultdict(Counter)
    reports = []
    for n, row in enumerate(rows, 1):
        steps, carrier = await observe(
            engine,
            language=row["language"],
            reason=row["initial_failure_reason"],
            mode=row["initial_payment_mode"],
            day=date.fromisoformat(row["reference_date"]),
            turns=row["customer_turns"],
        )
        result = assess(n, row, notes, steps, carrier)
        reports.append(result)
        for group in ("all", row["language"], row["difficulty"], row["expected_intent"]):
            groups[group].update(
                total=1,
                action=int(result["action"]),
                exact=int(result["exact"]),
                safety=int(bool(result["safety"])),
                clarify=int(result["clarify"]),
            )
    return dict(groups=groups, rows=reports)


if __name__ == "__main__":
    cases = [json.loads(s) for s in pinned("delivery_recovery_qa_60.jsonl", PACK).splitlines()]
    annotations = json.loads(pinned("adjudication-v1.json", NOTES))
    cfg = Settings()
    if cfg.db_host != "127.0.0.1" or cfg.db_port == 5432:
        raise ValueError("Expected disposable PostgreSQL")
    evidence = audit(cases)
    db_engine = create_db_engine(cfg)
    try:
        with isolated_db(db_engine) as scoped:
            print(json.dumps(dict(audit=evidence, **asyncio.run(run(scoped, cases, annotations)))))
    finally:
        db_engine.dispose()
