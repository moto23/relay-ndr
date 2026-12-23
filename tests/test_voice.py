"""Synthetic workflow and provider fixtures. No credentials, speech synthesis or network."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema, DropSchema

from relay_ndr.core.config import Settings
from relay_ndr.domain.chat import BrandPolicy
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.integrations.recovery_agent import DisabledAgent
from relay_ndr.integrations.voice import Infobip, SimulatedVoice
from relay_ndr.persistence.chat import Conversation, WorkflowDecision
from relay_ndr.persistence.database import Base, create_db_engine
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.persistence.ndr import store_page
from relay_ndr.services.conversations import ConversationService
from relay_ndr.services.operator import takeover
from relay_ndr.services.voice import (
    PROMPTS,
    TRIAL_SOURCE,
    TrialSettings,
    VoiceReminders,
    message_id,
    trial_cycle,
)

NOW = datetime(2026, 12, 23, 4, tzinfo=UTC)


def grant(chat, **changes):
    values = dict(
        voice_enabled=True,
        max_calls=2,
        previous_attempts=0,
        base_url="https://fixture.api.infobip.com",
        api_key="fixture",
        from_number="12025550123",
        test_to_number="919999999999",
        consent_until=NOW + timedelta(hours=1),
        expires_at=NOW + timedelta(days=2),
        consent_chat=chat,
    )
    return TrialSettings(**(values | changes))


def adapter(handler, **changes):
    cfg = grant(uuid4(), **changes)
    return Infobip(
        cfg.base_url,
        cfg.api_key,
        cfg.from_number,
        cfg.test_to_number,
        transport=httpx.MockTransport(handler),
    )


@pytest.mark.parametrize(
    "case,expected",
    [
        ("answered", "voice_provider_answered"),
        ("legacy", "voice_provider_answered"),
        ("expired", "voice_failed"),
        ("busy", "voice_failed"),
        ("not_yet", "voice_pending"),
        ("wrong_number", "voice_uncertain"),
        ("sender", "voice_uncertain"),
        ("wrong_id", "voice_uncertain"),
        ("duplicate", "voice_uncertain"),
        ("no_answer_time", "voice_uncertain"),
        ("zero", "voice_uncertain"),
        ("invalid", "voice_uncertain"),
        ("untrusted", "voice_uncertain"),
        ("denied", "voice_uncertain"),
    ],
)
def test_report(case, expected):
    mid = uuid4()

    def handler(r):
        assert r.method == "GET" and r.url.path == "/voice/1/reports"
        assert dict(r.url.params) == {"messageId": str(mid), "limit": "1"}
        assert r.headers["authorization"] == "App fixture"
        row = dict(
            messageId=str(mid),
            to="919999999999",
            **{"from": "12025550123"},
            voiceCall=dict(
                duration=9, answerTime="2026-12-23T09:20:00Z", endTime="2026-12-23T09:20:09Z"
            ),
            status=dict(groupName="DELIVERED", name="DELIVERED_TO_HANDSET"),
            error=dict(groupName="OK", name="NORMAL_HANGUP", id=10000),
        )
        rows = [row]
        if case == "legacy":
            row["error"].update(name="VOICE_ANSWERED", id=5000)
        if case == "denied":
            return httpx.Response(403)
        if case == "invalid":
            return httpx.Response(200, content=b"invalid")
        if case == "not_yet":
            rows = []
        if case == "duplicate":
            rows *= 2
        if case == "expired":
            row["status"]["groupName"] = "EXPIRED"
        if case == "busy":
            row["status"]["groupName"] = "UNDELIVERABLE"
        if case == "wrong_number":
            row["to"] = "other"
        if case == "wrong_id":
            row["messageId"] = str(uuid4())
        if case == "sender":
            row["from"] = "other"
        if case == "untrusted":
            row["error"]["id"] = 123
        if case == "no_answer_time":
            del row["voiceCall"]["answerTime"]
        if case == "zero":
            row["voiceCall"]["duration"] = 0
        return httpx.Response(200, json={"results": rows})

    assert adapter(handler).report(mid) == expected


@pytest.mark.parametrize("code", [0, 200, 301, 401, 403, 429, 503])
def test_fixed_single_post(code):
    mid = uuid4()
    seen = []

    def handler(r):
        seen.append(r.method)
        assert r.url.path == "/tts/3/advanced" and r.headers["authorization"] == "App fixture"
        assert json.loads(r.content) == {
            "messages": [
                {
                    "from": "12025550123",
                    "destinations": [{"to": "919999999999", "messageId": str(mid)}],
                    "text": PROMPTS["en"].text,
                    "language": "en",
                    "voice": {"name": "Joanna", "gender": "female"},
                    "ringTimeout": 45,
                    "callTimeout": 60,
                    "validityPeriod": 1,
                }
            ]
        }
        if code == 0:
            raise httpx.ReadTimeout("lost")
        return httpx.Response(
            code,
            headers={"Location": "https://invalid.example/"},
            json={
                "messages": [
                    {
                        "messageId": str(mid),
                        "to": "919999999999",
                        "status": {"groupName": "PENDING"},
                    }
                ]
            },
        )

    a = adapter(handler)
    assert a.send(mid, PROMPTS["hi"]) == "voice_unavailable"
    expected = "voice_rejected" if code in (401, 403, 429) else "voice_uncertain"
    assert a.send(mid, PROMPTS["en"]) == ("voice_pending" if code == 200 else expected)
    assert seen == ["POST"]


@pytest.mark.parametrize(
    "base",
    [
        "http://api.infobip.com",
        "https://api.infobip.com.example",
        "https://user@api.infobip.com",
        "https://api.infobip.com/x",
    ],
)
def test_reject_bad_origin(base):
    with pytest.raises(ValueError):
        adapter(None, base_url=base)


class Lab:
    now = NOW

    def __init__(self, engine):
        self.engine = engine
        self.restart()
        self.calls = []
        self.reports = []

    def restart(self):
        self.service = ConversationService(
            self.engine,
            DisabledAgent(),
            clock=lambda: self.now,
            reminder_delay=timedelta(minutes=3),
            handoff_delay=timedelta(minutes=6),
        )

    def start(self, source=TRIAL_SOURCE, language="en", evaluation=False, awb="SYNTHETIC-1"):
        key = uuid4().hex
        store_page(self.engine, source, [NdrIdentity(ndr_id=key, awb=awb)])
        policy = BrandPolicy(
            brand="fixture",
            tone="warm",
            languages=tuple(PROMPTS),
            actions={"prepaid", "reattempt", "correct_address", "return_to_origin"},
        )
        cid, _ = self.service.start(
            source, key, uuid4(), "COD_NOT_READY", language, policy, evaluation=evaluation
        )
        self.now += timedelta(minutes=3)
        return cid

    def send(self, mid, prompt):
        self.calls.append((mid, prompt))
        raise TimeoutError

    def report(self, mid):
        self.reports.append(mid)
        return "voice_provider_answered"

    def states(self, cid):
        with Session(self.engine) as db:
            return db.scalars(
                select(WorkflowDecision.outcome)
                .where(WorkflowDecision.chat_id == cid)
                .order_by(WorkflowDecision.id)
            ).all()


@pytest.fixture
def lab():
    if os.getenv("RELAY_TEST_POSTGRES", "").lower() != "true":
        pytest.skip("PostgreSQL")
    name = "voice_test_" + uuid4().hex
    engine = create_db_engine(Settings()).execution_options(schema_translate_map={None: name})
    try:
        with engine.begin() as db:
            db.execute(CreateSchema(name))
            Base.metadata.create_all(db)
        yield Lab(engine)
        with Session(engine) as db:
            assert not db.scalars(
                select(LedgerEntry).where(LedgerEntry.command["kind"].astext != "opt_out")
            ).all()
    finally:
        with engine.begin() as db:
            db.execute(DropSchema(name, cascade=True, if_exists=True))
        engine.dispose()


def test_concurrent_lost_response_restart_and_duplicate_report(lab):
    cid = lab.start()
    voice = VoiceReminders(lab, grant(cid))
    with ThreadPoolExecutor(5) as workers:
        list(workers.map(lambda _: lab.service.tick(cid, voice=voice), range(10)))
    assert lab.states(cid)[-2:] == ["voice_reserved", "voice_uncertain"]
    lab.engine.dispose()
    lab.restart()
    lab.now += timedelta(seconds=12)
    with ThreadPoolExecutor(3) as workers:
        list(workers.map(lambda _: voice.reconcile(lab.service), range(4)))
    assert lab.reports == [message_id(cid)]
    lab.now += timedelta(minutes=6)
    lab.service.tick(cid, voice=voice)
    assert lab.states(cid)[-2:] == ["voice_provider_answered", "silent_handoff"]
    assert lab.calls == [(message_id(cid), PROMPTS["en"])]


@pytest.mark.parametrize("event", ["STOP", "wrong number", "hello", "takeover", "expiry"])
def test_dispatch_race(lab, event, monkeypatch):
    cid = lab.start()
    voice = VoiceReminders(lab, grant(cid))
    real = voice.dispatch

    def between(service, chat, version):
        if event == "takeover":
            takeover(service, cid)
        elif event == "expiry":
            lab.now += timedelta(hours=2)
        else:
            service.receive(cid, uuid4(), event)
        real(service, chat, version)

    monkeypatch.setattr(voice, "dispatch", between)
    lab.service.tick(cid, voice=voice)
    assert lab.states(cid)[-1] == "voice_suppressed" and not lab.calls


@pytest.mark.parametrize("language", list(PROMPTS))
def test_reviewer_is_simulated(lab, language):
    cid = lab.start("review-" + uuid4().hex, language)
    lab.service.tick(cid, voice=VoiceReminders(SimulatedVoice()))
    assert lab.states(cid)[-1] == "simulated_voice_reminder"
    with Session(lab.engine) as db:
        assert VoiceReminders.latest(db, cid) is None
        assert (
            db.scalar(
                select(WorkflowDecision.subject).where(
                    WorkflowDecision.outcome == "simulated_voice_reminder"
                )
            )
            == PROMPTS[language].text
        )


@pytest.mark.parametrize(
    "case",
    [
        "expired",
        "withdrawn",
        "other",
        "evaluator",
        "reviewer",
        "disabled",
        "unbound",
        "quota",
        "sunday",
        "unsupported",
        "real",
    ],
)
def test_denied_keeps_original_handoff(lab, case):
    if case == "sunday":
        lab.now = datetime(2026, 12, 26, 18, 29, tzinfo=UTC)
    cid = lab.start(
        source={"other": "tenant", "reviewer": "review-1"}.get(case, TRIAL_SOURCE),
        language="hi" if case == "unsupported" else "en",
        evaluation=case == "evaluator",
        awb="other" if case == "real" else "SYNTHETIC-2",
    )
    cfg = grant(
        cid,
        expires_at=NOW if case == "expired" else lab.now + timedelta(hours=4),
        consent_until=NOW if case == "withdrawn" else lab.now + timedelta(hours=2),
        voice_enabled=case != "disabled",
        previous_attempts=2 if case == "quota" else 0,
    )
    if case == "unbound":
        cfg.consent_chat = uuid4()
    voice = VoiceReminders(lab, cfg)
    assert len(lab.service.tick(cid, voice=voice)) == 1
    lab.now += timedelta(minutes=6)
    lab.service.tick(cid, voice=voice)
    assert not lab.calls and lab.states(cid)[-1] == "silent_handoff"


def test_persistent_budget_across_conversations(lab):
    ids = [lab.start() for _ in range(2)]
    with ThreadPoolExecutor(2) as pool:
        list(
            pool.map(
                lambda cid: lab.service.tick(
                    cid, voice=VoiceReminders(lab, grant(cid, max_calls=1))
                ),
                ids,
            )
        )
    assert len(lab.calls) == 1
    assert sum("voice_budget_exhausted" in lab.states(cid) for cid in ids) == 1


def test_private_scheduler_and_recovery(lab, monkeypatch):
    cid = lab.start()
    cfg = grant(cid)
    monkeypatch.setattr("relay_ndr.services.voice.Infobip", lambda *_: lab)
    trial_cycle(lab.service, cfg)
    lab.now += timedelta(minutes=4)
    trial_cycle(lab.service, cfg)
    assert lab.states(cid)[-1] == "voice_unresolved"
    assert len(lab.calls) == 1 and not lab.reports
    with Session(lab.engine) as db:
        assert db.get_one(Conversation, cid).stage == "open"


def test_private_tick_through_infobip_transport(lab, monkeypatch):
    cid = lab.start()
    mid = str(message_id(cid))
    methods = []

    def handler(request):
        methods.append(request.method)
        row = {"messageId": mid, "to": "919999999999", "from": "12025550123"}
        if request.method == "POST":
            message = json.loads(request.content)["messages"][0]
            assert message["destinations"] == [{"to": row["to"], "messageId": mid}]
            assert message["text"] == PROMPTS["en"].text
            row["status"] = {"groupName": "PENDING"}
            return httpx.Response(200, json={"messages": [row]})
        assert request.url.params["messageId"] == mid
        row.update(
            status={"groupName": "DELIVERED", "name": "DELIVERED_TO_HANDSET"},
            voiceCall={"duration": 9, "answerTime": "09:00:00", "endTime": "09:00:09"},
            error={"groupName": "OK", "name": "NORMAL_HANGUP", "id": 10000},
        )
        return httpx.Response(200, json={"results": [row]})

    monkeypatch.setattr("relay_ndr.services.voice.Infobip", lambda *_: adapter(handler))
    cfg = grant(cid)
    trial_cycle(lab.service, cfg)
    assert lab.states(cid)[-1] == "voice_pending"
    lab.restart()
    lab.now += timedelta(seconds=12)
    trial_cycle(lab.service, cfg)
    lab.now += timedelta(seconds=15)
    trial_cycle(lab.service, cfg)
    assert methods == ["POST", "GET"]
    assert lab.states(cid)[-1] == "voice_provider_answered"
    assert len(lab.service.history(cid)) == 2


def test_spent_default_and_invalid_provider_fall_back(lab):
    cid = lab.start()
    cfg = grant(cid)
    cfg.previous_attempts = TrialSettings.model_fields["previous_attempts"].default
    lab.service.tick(cid, voice=VoiceReminders(lab, cfg))
    assert lab.states(cid)[-1] == "voice_budget_exhausted" and not lab.calls
    other = lab.start()
    bad = grant(other, base_url="https://example.invalid")
    trial_cycle(lab.service, bad)
    assert lab.states(other)[-1] == "reminder"
    lab.now += timedelta(minutes=6)
    trial_cycle(lab.service, bad)
    assert lab.states(other)[-1] == "silent_handoff"
