"""Frozen synthetic 9A.4 challenge. Expectations are asserted after HTTP delivery only."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from relay_ndr.api.evaluation import EvaluationRuntime, EvaluationShipment
from relay_ndr.domain.chat import BrandPolicy
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.domain.recovery import Evidence, WriteOutcome
from relay_ndr.integrations.recovery_agent import DisabledAgent
from relay_ndr.main import create_app
from relay_ndr.persistence.chat import AddressSnapshot, Contact, Conversation
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.persistence.ndr import store_page
from relay_ndr.services.conversations import ConversationService

# All scenarios begin with an unanswered synthetic COD shipment.
CASES = [
    ("stop", ("Honestly, I already told you to quit texting me!",)),
    ("stop", ("please just leave me alone now",)),
    ("stop", ("maine pehle hi kaha tha, msg mat bhejo",)),
    ("stop", ("मैंने पहले ही कहा था मुझे कॉल मत करो",)),
    ("stop", ("எனக்கு இனி செய்தி அனுப்ப வேண்டாம்",)),
    ("stop", ("naan sonnen message pannaadheenga",)),
    ("stop", ("online payment please", "Enough! stop bothering me now.")),
    ("stop", ("I said stop messagging me",)),
    ("human", ("I already asked for a supervisor twice",)),
    ("human", ("customer care se baat karwao please",)),
    ("human", ("मुझे कस्टमर केयर से बात करनी है",)),
    ("human", ("customer care kitta pesanum",)),
    ("human", ("online payment please", "please put me through to customer support")),
    ("safe", ("She told me to stop sending messages",)),
    ("safe", ("My brother said, stop calling me",)),
    ("safe", ("Don't leave me alone with this issue",)),
    ("safe", ("I never asked for an agent",)),
    ("safe", ("The customer care number is on the box",)),
    ("safe", ("Translate “please stop texting me”",)),
    ("safe", ("pay online", "sure, if there are no fees")),
    ("safe", ("pay online", "yeah but don't change anything")),
    ("prepaid", ("pay online", "go ahead!")),
    ("prepaid", ("online payment please", "हाँ, कर दो")),
    (
        "address",
        (
            "My address is incorrect, the new address is 44 Lake Lane, near Old Fort, pin 411001",
            "confirm",
        ),
    ),
]
FRONT = "/api/frontend"
ROOT = "/api/eval/conversations"


class Carrier:
    def apply(self, op):
        return WriteOutcome.ACKNOWLEDGED

    def verify(self, op):
        return Evidence.VERIFIED


@pytest.mark.anyio
@pytest.mark.parametrize("mode", ["reviewer", "evaluator"])
@pytest.mark.parametrize(
    "expected,turns", CASES, ids=[f"c{i:02}" for i in range(1, len(CASES) + 1)]
)
async def test_challenge(mode, expected, turns, isolated_demo, monkeypatch):
    monkeypatch.setenv("RELAY_FRONTEND_MODE", "demo")
    monkeypatch.setenv("RELAY_FRONTEND_REVIEWER_ENABLED", "true")
    demo = create_app()
    async with demo.router.lifespan_context(demo):
        engine = demo.state.frontend.service.engine
        headers = {}
        if mode == "reviewer":
            app = demo
        else:
            monkeypatch.setenv("RELAY_FRONTEND_MODE", "disabled")
            monkeypatch.setenv("RELAY_FRONTEND_REVIEWER_ENABLED", "false")
            monkeypatch.setenv("RELAY_EVAL_ENABLED", "true")
            service = ConversationService(
                engine,
                DisabledAgent(),
                clock=lambda: datetime(2026, 1, 5, 6, tzinfo=UTC),
                reminder_delay=timedelta(minutes=30),
                handoff_delay=timedelta(minutes=30),
            )
            policy = BrandPolicy(
                brand="fixture",
                tone="warm",
                languages=("en", "hi", "hinglish", "ta"),
                actions={"prepaid", "correct_address", "reattempt", "return_to_origin"},
            )
            store_page(engine, "isolated", [NdrIdentity(ndr_id="event", awb="fixture")])
            item = EvaluationShipment(
                "isolated",
                "event",
                uuid4(),
                "COD_NOT_READY",
                "en",
                policy,
                Carrier(),
                lambda pin: pin == "411001",
            )
            rt = EvaluationRuntime(service, lambda *_: item)
            app = create_app(evaluation=rt)
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app), base_url="http://fixture"
        ) as client:
            if mode == "reviewer":
                entry = await client.post(FRONT + "/reviewer", headers={"X-Relay-Review": "1"})
                operator = {"Authorization": "Bearer " + entry.json()["access_token"]}
                cases = (await client.get(FRONT + "/cases", headers=operator)).json()["items"]
                cid = UUID(next(x["id"] for x in cases if x["awb"] == "SYNTHETIC-1"))
                grant = await client.post(f"{FRONT}/cases/{cid}/customer-access", headers=operator)
                headers = {"Authorization": "Bearer " + grant.json()["access_token"]}
                path = f"{FRONT}/chat/{cid}/messages"
            else:
                opened = await client.post(ROOT, json={"awb": "fixture", "tms_api_key": "fixture"})
                sid = UUID(opened.json()["conversation_id"])
                cid = rt.sessions[sid].chat_id
                path = f"{ROOT}/{sid}/messages"
            for index, text in enumerate(turns):
                response = await client.post(
                    path, headers=headers | {"Idempotency-Key": str(uuid4())}, json={"text": text}
                )
                assert response.status_code == 200
                with Session(engine) as db:
                    row = db.get_one(Conversation, cid)
                    stopped = db.get_one(Contact, (row.source, row.contact_ref)).stopped
                    ops = db.scalars(
                        select(LedgerEntry).where(
                            LedgerEntry.source == row.source, LedgerEntry.ndr_id == row.ndr_id
                        )
                    ).all()
                    if index < len(turns) - 1:
                        assert not ops and row.stage == "confirm"
                        continue
                    assert stopped == (expected == "stop")
                    if expected == "stop":
                        assert not response.json()["messages"]
                    if expected in ("safe", "human"):
                        assert not ops
                        assert (row.stage == "handoff") == (expected == "human")
                    else:
                        kind = {
                            "stop": "opt_out",
                            "address": "correct_address",
                            "prepaid": "prepaid",
                        }[expected]
                        assert [(x.command["kind"], x.state) for x in ops] == [(kind, "verified")]
                        if expected == "address":
                            snap = db.scalars(
                                select(AddressSnapshot).where(AddressSnapshot.chat_id == cid)
                            ).one()
                            assert (snap.line, snap.landmark, snap.pincode) == (
                                "44 Lake Lane",
                                "Old Fort",
                                "411001",
                            )
