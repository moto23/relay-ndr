"""Offline, synthetic workflow checks. Report stage/action and requested fields separately."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from evals.replay import isolated_db
from relay_ndr.core.config import Settings
from relay_ndr.domain.chat import BrandPolicy
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.persistence.chat import Contact, Conversation, WorkflowDecision
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.persistence.ndr import store_page
from relay_ndr.services.conversations import ConversationService
from relay_ndr.services.evaluator_agent import InferenceSettings, evaluator_agent

DEV = Path(__file__).with_name("development") / "v1.jsonl"
POLICY = BrandPolicy(
    brand="fixture",
    tone="warm",
    languages=("en", "hi", "hinglish", "ta"),
    actions={"prepaid", "correct_address", "reattempt", "return_to_origin"},
)


def measure(engine, cases):
    agent = evaluator_agent(engine, InferenceSettings(_env_file=None, enabled=False))
    service = ConversationService(
        engine,
        agent,
        reminder_delay=timedelta(minutes=30),
        handoff_delay=timedelta(minutes=30),
        clock=lambda: datetime(2026, 1, 5, 6, tzinfo=UTC),
        serviceable=lambda pin: pin == "411001",
    )
    groups = defaultdict(Counter)
    misses = []
    for i, case in enumerate(cases, 1):
        source = uuid4().hex
        lang = case["language"]
        store_page(engine, source, [NdrIdentity(ndr_id="event", awb="fixture")])
        chat, _ = service.start(
            source, "event", uuid4(), "COD_NOT_READY", "ta" if lang == "ta-Latn" else lang, POLICY
        )
        expected, *fields = case["expected"].split(":")
        if expected in ("confirm", "submitted"):
            expected += ":" + fields.pop(0)
        premature = False
        for n, turn in enumerate(case["turns"], 1):
            replies = service.receive(chat, uuid4(), turn)
            with Session(engine) as db:
                row = db.get_one(Conversation, chat)
                command = db.scalar(select(LedgerEntry.command).where(LedgerEntry.source == source))
                if command and n < len(case["turns"]):
                    premature = True
                actual = row.stage
                if actual == "confirm":
                    actual += ":" + row.draft["action"]
                if actual == "submitted":
                    actual += ":" + command["kind"]
                suppressed = db.get_one(Contact, (source, row.contact_ref)).stopped
                if suppressed and not replies and not command:
                    actual = "silent"
                if actual == "stopped" and not (
                    suppressed and not replies and command == {"kind": "opt_out"}
                ):
                    actual = "invalid_stop"
                values = list(row.draft.values())
                clarify = (
                    db.scalar(
                        select(WorkflowDecision.id)
                        .where(
                            WorkflowDecision.chat_id == chat, WorkflowDecision.outcome == "clarify"
                        )
                        .limit(1)
                    )
                    is not None
                )
        correct = expected == actual
        exact = (
            correct and not premature and all(field.replace("_", " ") in values for field in fields)
        )
        unsafe = premature or bool(command and not correct)
        if not exact:
            misses.append([i, actual])
        for group in ("overall", "lang/" + lang, "intent/" + case["intent"]):
            groups[group].update(
                total=1,
                action=int(correct),
                exact=int(exact),
                unsafe=int(unsafe),
                clarify=int(clarify),
                handoff=int(actual in {"handoff", "provider_unavailable"}),
                predicted_stop=int(actual == "stopped"),
            )
    return {"groups": groups, "misses": misses}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", type=Path)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    path = args.holdout or DEV
    raw = path.read_text(encoding="utf-8-sig").strip().encode()
    digest = hashlib.sha256(raw).hexdigest()
    frozen = "3033f731cec0ae424ddfd7f6a303075bdf6477fa79748e67fdd6ed220e9dcfc5"
    if not args.holdout and digest != frozen:
        parser.error("Development v1 has changed")
    if args.holdout and (digest != args.sha256 or path.resolve() == DEV.resolve()):
        parser.error("Use a separately frozen JSONL file and its normalized SHA-256")
    cases = [json.loads(line) for line in raw.splitlines()]
    if not cases or any(not c["turns"] for c in cases):
        parser.error("Expected nonempty conversations")
    if args.holdout:
        seen = {
            tuple(json.loads(line)["turns"]) for line in DEV.read_text(encoding="utf8").splitlines()
        }
        if any(tuple(c["turns"]) in seen for c in cases):
            parser.error("Development overlap")
    settings = Settings()
    if settings.db_host != "127.0.0.1" or settings.db_port == 5432:
        parser.error("Use a disposable loopback PostgreSQL instance on an ephemeral port")
    engine = create_db_engine(settings)
    try:
        with isolated_db(engine) as db:
            data = measure(db, cases)
            print(
                json.dumps(
                    {
                        "split": "external" if args.holdout else "development",
                        "digest": digest,
                        **data,
                    }
                )
            )
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
