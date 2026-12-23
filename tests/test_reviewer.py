import asyncio
import os
from uuid import UUID, uuid4

import httpx
import pytest
from sqlalchemy import func, select, update

from relay_ndr.main import create_app
from relay_ndr.persistence.chat import ChatTurn, Conversation, OperatorReply
from relay_ndr.persistence.ledger import AuditEvent, LedgerEntry
from relay_ndr.services import reviewer

ROOT = "/api/frontend"
ENTRY = {"X-Relay-Review": "1"}


def bearer(value):
    return {"Authorization": "Bearer " + value}


async def admit(client):
    response = await client.post(ROOT + "/reviewer", headers=ENTRY)
    assert response.status_code == 201, response.text
    assert response.headers["cache-control"] == "no-store"
    data = response.json()
    assert set(data) == {"access_token", "expires_at"}
    return bearer(data["access_token"])


def session_id(headers):
    return UUID(hex=headers["Authorization"].split(".")[1])


@pytest.fixture
def reviewer_app(monkeypatch, isolated_demo):
    monkeypatch.setenv("RELAY_FRONTEND_MODE", "demo")
    monkeypatch.setenv("RELAY_FRONTEND_REVIEWER_ENABLED", "true")
    monkeypatch.setenv("RELAY_FRONTEND_OPERATOR_TOKEN", "fixture-protected-operator-" * 2)
    monkeypatch.setenv("RELAY_FRONTEND_VIEWER_TOKEN", "fixture-protected-viewer-" * 2)
    monkeypatch.setenv("RELAY_EVAL_ENABLED", "true")
    return create_app()


@pytest.mark.anyio
async def test_reviewer_workflows_and_cleanup(reviewer_app, monkeypatch):
    monkeypatch.setattr(reviewer, "STARTS_PER_MINUTE", 2)
    app = reviewer_app
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://fixture") as client,
    ):
        assert (await client.get(ROOT + "/reviewer")).json() == {"enabled": True}
        assert (await client.post(ROOT + "/reviewer")).status_code == 422
        assert (await client.get(ROOT + "/cases")).status_code == 401
        a, b = await admit(client), await admit(client)
        limit = await client.post(ROOT + "/reviewer", headers=ENTRY)
        assert limit.status_code == 429 and limit.headers["retry-after"] == "60"
        cases_a, cases_b = [
            (await client.get(ROOT + "/cases", headers=h)).json()["items"] for h in (a, b)
        ]
        assert len(cases_a) == len(cases_b) == 20
        assert {c["id"] for c in cases_a}.isdisjoint(c["id"] for c in cases_b)
        assert len({c["brand"] for c in cases_a}) == 3
        assert len({(c["reason"], c["language"]) for c in cases_a}) == 20
        for case in cases_a:
            if case["awb"] in {"SYNTHETIC-4", "SYNTHETIC-9", "SYNTHETIC-13"}:
                path = ROOT + "/cases/" + case["id"]
                timeline = (await client.get(path, headers=a)).json()["timeline"]
                voice = [x for x in timeline if x["state"] == "simulated_voice_reminder"]
                assert len(voice) == 1 and voice[0]["reason"].startswith(case["language"] + ":")
                assert (await client.get(path, headers=b)).status_code == 404
        assert {c["status"] for c in cases_a} >= {
            "open",
            "confirm",
            "human",
            "handoff",
            "stopped",
            "verified",
        }
        initial = (await client.get(ROOT + "/metrics", headers=a)).json()
        assert initial["cases"] == 20
        assert initial["rescued"] == 2 and initial["resolved"] == initial["timed_cases"] == 4
        assert initial["mean_resolution_seconds"] > 0
        assert initial["rescued_pct"] == 10
        pages = [
            (
                await client.get(ROOT + "/cases", headers=a, params={"limit": 10, "offset": offset})
            ).json()["items"]
            for offset in (0, 10)
        ]
        assert pages[0] + pages[1] == cases_a
        for field in ("brand", "reason", "language", "status"):
            expected = [c for c in cases_a if c[field] == cases_a[0][field]]
            page = await client.get(ROOT + "/cases", headers=a, params={field: cases_a[0][field]})
            assert page.json()["items"] == expected
        case_id = next(c["id"] for c in cases_a if c["awb"] == "SYNTHETIC-1")
        case, chat = ROOT + "/cases/" + case_id, ROOT + "/chat/" + case_id
        assert (await client.get(case, headers=b)).status_code == 404
        assert (await client.post(case + "/takeover", headers=b)).status_code == 404
        assert (await client.post(case + "/customer-access", headers=b)).status_code == 404
        viewer = bearer("fixture-protected-viewer-" * 2)
        assert (await client.get(case, headers=viewer)).status_code == 404
        protected_cases = (await client.get(ROOT + "/cases", headers=viewer)).json()["items"]
        assert len(protected_cases) == 3
        assert (
            await client.get(ROOT + "/cases/" + protected_cases[0]["id"], headers=a)
        ).status_code == 404
        assert (await client.get(chat, headers=a)).status_code == 404

        async def customer_token():
            response = await client.post(case + "/customer-access", headers=a)
            assert response.status_code == 201
            return bearer(response.json()["access_token"])

        old, customer = await customer_token(), await customer_token()
        assert (await client.get(chat, headers=old)).status_code == 404
        assert (await client.get(chat, headers=customer)).status_code == 200
        for wrong in next(c["id"] for c in cases_a if c["id"] != case_id), cases_b[0]["id"]:
            assert (await client.get(ROOT + "/chat/" + wrong, headers=customer)).status_code == 404
        assert (await client.get(ROOT + "/cases", headers=customer)).status_code == 401
        assert (await client.post("/api/eval/conversations", headers=a, json={})).status_code == 404
        path = chat + "/messages"
        proposal = await client.post(
            path, headers=customer | {"Idempotency-Key": str(uuid4())}, json={"text": "pay online"}
        )
        assert proposal.json()["status"] == "confirm"
        key = customer | {"Idempotency-Key": str(uuid4())}
        done = await client.post(path, headers=key, json={"text": "yes"})
        assert done.json()["status"] == "verified", done.text
        assert (await client.post(path, headers=key, json={"text": "yes"})).json() == done.json()
        assert (await client.get(ROOT + "/metrics", headers=b)).json()["resolved"] == initial[
            "resolved"
        ]
        changed = (await client.get(ROOT + "/metrics", headers=a)).json()
        assert changed["resolved"] == initial["resolved"] + 1
        assert changed["contacted"] == initial["contacted"] + 1
        assert changed["rescued"] == initial["rescued"] + 1

        engine = app.state.frontend.service.engine
        with engine.begin() as conn:
            conn.execute(
                update(reviewer.sessions)
                .where(reviewer.sessions.c.id == session_id(a))
                .values(remaining=0)
            )
        assert (await client.post(case + "/customer-access", headers=a)).status_code == 429
        assert (await client.get(case, headers=a)).status_code == 200
        with engine.begin() as conn:
            conn.execute(
                update(reviewer.sessions)
                .where(reviewer.sessions.c.id == session_id(a))
                .values(expires_at=func.now())
            )
        assert (await client.get(case, headers=a)).status_code == 401
        assert (await client.get(chat, headers=customer)).status_code == 401
        with engine.connect() as conn:
            assert conn.scalar(select(func.count()).select_from(AuditEvent)) > 0
        with engine.begin() as conn:
            source = reviewer.source_for(session_id(a))
            keys = conn.scalars(select(LedgerEntry.key).where(LedgerEntry.source == source)).all()
            assert len(keys) == 5
            assert reviewer.purge_expired(conn) == 1
            assert not conn.scalar(
                select(func.count())
                .select_from(AuditEvent)
                .where(AuditEvent.operation_key.in_(keys))
            )
            assert not conn.scalar(
                select(func.count()).select_from(LedgerEntry).where(LedgerEntry.source == source)
            )
            assert (
                conn.scalar(
                    select(func.count())
                    .select_from(ChatTurn)
                    .where(ChatTurn.chat_id == UUID(case_id))
                )
                == 0
            )
            assert (
                conn.scalar(
                    select(func.count())
                    .select_from(Conversation)
                    .where(Conversation.source == reviewer.source_for(session_id(b)))
                )
                == 20
            )
            conn.execute(
                update(reviewer.sessions)
                .where(reviewer.sessions.c.id == session_id(b))
                .values(expires_at=func.now())
            )
            assert reviewer.purge_expired(conn) == 1


@pytest.mark.anyio
async def test_simultaneous_reviewers_share_capacity(reviewer_app, monkeypatch):
    monkeypatch.setattr(reviewer, "STARTS_PER_MINUTE", 3)
    app = reviewer_app
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://fixture") as client,
    ):
        responses = await asyncio.gather(
            *[client.post(ROOT + "/reviewer", headers=ENTRY) for _ in range(4)]
        )
        assert sorted(r.status_code for r in responses) == [201, 201, 201, 429]
        sessions = [r.json()["access_token"] for r in responses if r.status_code == 201]
        assert len(set(sessions)) == 3
        assert next(r for r in responses if r.status_code == 429).headers["retry-after"] == "60"


@pytest.mark.anyio
async def test_concurrent_admission_is_bounded(reviewer_app, monkeypatch):
    monkeypatch.setattr(reviewer, "MAX_SESSIONS", 1)
    app = reviewer_app
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://fixture") as client,
    ):
        responses = await asyncio.gather(
            *[client.post(ROOT + "/reviewer", headers=ENTRY) for _ in range(5)]
        )
        assert sorted(r.status_code for r in responses) == [201, 429, 429, 429, 429]
        with app.state.frontend.service.engine.begin() as conn:
            conn.execute(update(reviewer.sessions).values(expires_at=func.now()))
            assert reviewer.purge_expired(conn) == 1


@pytest.mark.anyio
async def test_reviewer_is_disabled_in_live_mode(monkeypatch):
    if os.getenv("RELAY_TEST_POSTGRES", "").lower() != "true":
        pytest.skip("requires migrated PostgreSQL")
    monkeypatch.setenv("RELAY_FRONTEND_MODE", "live")
    monkeypatch.setenv("RELAY_FRONTEND_SOURCE", "fixture")
    monkeypatch.setenv("RELAY_FRONTEND_REVIEWER_ENABLED", "false")
    monkeypatch.setenv("RELAY_EVAL_ENABLED", "false")
    app = create_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://fixture") as client,
    ):
        assert (await client.get(ROOT + "/reviewer")).json() == {"enabled": False}
        assert (await client.post(ROOT + "/reviewer", headers=ENTRY)).status_code == 404


@pytest.mark.anyio
async def test_human_replies_are_scoped_audited_and_suppressed(reviewer_app):
    async with (
        reviewer_app.router.lifespan_context(reviewer_app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=reviewer_app), base_url="http://fixture"
        ) as client,
    ):
        owner, other = await admit(client), await admit(client)
        items = (await client.get(ROOT + "/cases", headers=owner)).json()["items"]
        case_id = next(c["id"] for c in items if c["awb"] == "SYNTHETIC-1")
        case = ROOT + "/cases/" + case_id
        chat = ROOT + "/chat/" + case_id
        issued = await client.post(case + "/customer-access", headers=owner)
        customer = bearer(issued.json()["access_token"])
        reply = case + "/replies"
        key = {"Idempotency-Key": str(uuid4())}
        text = {"text": "I’m reviewing the delivery issue. Is there anything else I should know?"}
        assert (await client.post(reply, headers=owner | key, json=text)).status_code == 409
        assert (await client.post(case + "/takeover", headers=owner)).status_code == 204
        assert (await client.post(reply, headers=other | key, json=text)).status_code == 404
        assert (await client.post(reply, headers=customer | key, json=text)).status_code == 401
        assert (await client.post(reply, headers=owner, json=text)).status_code == 422
        assert (
            await client.post(reply, headers=owner | key, json={"text": "Free delivery"})
        ).status_code == 409
        data = (await client.get(case, headers=owner)).json()
        assert text["text"] in data["reply_options"]
        for _ in range(2):
            assert (await client.post(reply, headers=owner | key, json=text)).status_code == 204
        assert (
            await client.post(reply, headers=owner | key, json={"text": data["reply_options"][1]})
        ).status_code == 409
        detail = (await client.get(case, headers=owner)).json()
        assert [event["action"] for event in detail["timeline"]] == [
            "automation",
            "takeover",
            "operator_reply",
        ]
        assert detail["timeline"][0]["reason"] == "en:COD_NOT_READY"
        assert detail["history"] == data["history"] + [text | {"role": "operator"}]
        assert (await client.get(chat, headers=customer)).json()["history"] == detail["history"]
        stopped = await client.post(
            chat + "/messages",
            headers=customer | {"Idempotency-Key": str(uuid4())},
            json={"text": "STOP"},
        )
        assert stopped.json() == {"status": "stopped", "messages": []}
        assert (
            await client.post(reply, headers=owner | {"Idempotency-Key": str(uuid4())}, json=text)
        ).status_code == 409
        assert (await client.get(case, headers=owner)).json()["reply_options"] == []
        with reviewer_app.state.frontend.service.engine.begin() as conn:
            conn.execute(update(reviewer.sessions).values(expires_at=func.now()))
            assert reviewer.purge_expired(conn) == 2
            assert conn.scalar(select(func.count()).select_from(OperatorReply)) == 0


@pytest.mark.anyio
async def test_review_address_report_without_inference(reviewer_app):
    from relay_ndr.domain.chat_copy import say

    app = reviewer_app
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://fixture"
        ) as client,
    ):
        owner = await admit(client)
        cases = (await client.get(ROOT + "/cases", headers=owner)).json()["items"]
        case = next(item for item in cases if item["awb"] == "SYNTHETIC-1")
        cid = case["id"]
        access = await client.post(f"{ROOT}/cases/{cid}/customer-access", headers=owner)
        result = await client.post(
            f"{ROOT}/chat/{cid}/messages",
            headers=bearer(access.json()["access_token"]) | {"Idempotency-Key": str(uuid4())},
            json={"text": "mera pata galat hai"},
        )
        assert result.json() == {"status": "line", "messages": [say("line", "hinglish")]}


@pytest.mark.anyio
@pytest.mark.parametrize(
    "pin,expected",
    [
        ("110001", "verified"),
        ("560001", "verified"),
        ("600001", "verified"),
        ("400999", "pin"),
        ("411003", "handoff"),
        ("01234", "pin"),
    ],
)
async def test_synthetic_pin_and_address_retention(reviewer_app, pin, expected):
    from relay_ndr.domain.chat_copy import say
    from relay_ndr.persistence.chat import AddressSnapshot

    app = reviewer_app
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://fixture"
        ) as client,
    ):
        owner = await admit(client)
        items = (await client.get(ROOT + "/cases", headers=owner)).json()["items"]
        cid = next(item["id"] for item in items if item["awb"] == "SYNTHETIC-3")
        issued = await client.post(f"{ROOT}/cases/{cid}/customer-access", headers=owner)
        customer = bearer(issued.json()["access_token"])

        async def send(text):
            reply = await client.post(
                f"{ROOT}/chat/{cid}/messages",
                headers=customer | {"Idempotency-Key": str(uuid4())},
                json={"text": text},
            )
            assert reply.status_code == 200
            return reply.json()

        first = await send("landmark: Example Museum")
        assert first["status"] == "confirm"
        assert "12 Fixture Lane" in first["messages"][0] and "411001" in first["messages"][0]
        line = await send("house: 9 Example Square")
        assert "Example Museum" in line["messages"][0] and "411001" in line["messages"][0]
        offer = await send(f"pincode: {pin}")
        if pin == "01234":
            assert offer["status"] == "pin"
            assert (await send("yes"))["status"] == "pin"
        else:
            assert offer["status"] == "confirm"
            assert "Example Museum" in offer["messages"][0]
            result = await send("yes please")
            assert result["status"] == expected
            if expected != "verified":
                assert result["messages"] == [
                    say("pin_unavailable" if expected == "handoff" else "pin_unserviceable", "en")
                ]
        with app.state.frontend.service.engine.begin() as conn:
            snapshots = conn.execute(
                select(
                    AddressSnapshot.line, AddressSnapshot.landmark, AddressSnapshot.pincode
                ).where(AddressSnapshot.chat_id == UUID(cid))
            ).all()
            if expected == "verified":
                assert snapshots == [("9 Example Square", "Example Museum", pin)]
            else:
                assert not snapshots
                assert (
                    conn.scalar(select(Conversation.operation).where(Conversation.id == UUID(cid)))
                    is None
                )
        if expected == "pin":
            corrected = await send("411001")
            assert corrected["status"] == "confirm" and "Example Museum" in corrected["messages"][0]
            assert (await send("yes"))["status"] == "verified"


@pytest.mark.anyio
async def test_pool_timeout_has_retry_and_does_not_create_session(reviewer_app, monkeypatch):
    from sqlalchemy.exc import TimeoutError as PoolTimeout

    def saturated(conn):
        raise PoolTimeout()

    app = reviewer_app
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://fixture"
        ) as client,
    ):
        with monkeypatch.context() as mp:
            mp.setattr(reviewer, "admit", saturated)
            r = await client.post(ROOT + "/reviewer", headers=ENTRY)
            assert r.status_code == 429 and r.headers["Retry-After"] == "60"
        with app.state.frontend.service.engine.connect() as conn:
            assert conn.scalar(select(func.count()).select_from(reviewer.sessions)) == 0
        await admit(client)


@pytest.mark.anyio
async def test_unissued_reservation_is_capped_after_seed_failure(reviewer_app, monkeypatch):
    def fail(service, conn, source):
        raise reviewer.CapacityExhausted()

    app = reviewer_app
    monkeypatch.setattr(reviewer, "STARTS_PER_MINUTE", 1)
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://fixture"
        ) as client,
    ):
        with monkeypatch.context() as mp:
            mp.setattr(reviewer, "seed", fail)
            r = await client.post(ROOT + "/reviewer", headers=ENTRY)
            assert r.status_code == 429 and "access_token" not in r.json()
        r = await client.post(ROOT + "/reviewer", headers=ENTRY | {"X-Forwarded-For": "192.0.2.7"})
        assert r.status_code == 429
        with app.state.frontend.service.engine.begin() as conn:
            assert conn.scalar(select(func.count()).select_from(reviewer.sessions)) == 1
            conn.execute(update(reviewer.sessions).values(expires_at=func.now()))
            assert reviewer.purge_expired(conn) == 1
        await admit(client)


@pytest.mark.anyio
async def test_batched_openings_are_scoped_and_cannot_overwrite_a_session(reviewer_app):
    from sqlalchemy.exc import IntegrityError

    from relay_ndr.api.frontend import reviewer_service
    from relay_ndr.domain.chat_copy import say
    from relay_ndr.persistence.chat import WorkflowDecision

    app = reviewer_app
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://fixture"
        ) as client,
    ):
        owner = await admit(client)
        source = reviewer.source_for(session_id(owner))
        engine = app.state.frontend.service.engine
        with pytest.raises(IntegrityError), engine.begin() as conn:
            reviewer.seed(reviewer_service(conn), conn, source)
        with engine.begin() as conn:
            rows = conn.execute(
                select(
                    Conversation.id,
                    Conversation.policy,
                    Conversation.reason,
                    Conversation.opened_at,
                    WorkflowDecision.at,
                    WorkflowDecision.language,
                    WorkflowDecision.subject,
                    ChatTurn.outbound,
                    ChatTurn.delivery_id,
                )
                .join(WorkflowDecision, WorkflowDecision.chat_id == Conversation.id)
                .join(ChatTurn, ChatTurn.chat_id == Conversation.id)
                .where(Conversation.source == source, WorkflowDecision.outcome == "opening")
            ).all()
            from uuid import uuid5

            first = [r for r in rows if r.delivery_id == uuid5(r.id, "open")]
            assert len({r.id for r in first}) == len(first) == 20
            for row in first:
                assert row.at == row.opened_at and row.subject == row.reason
                assert row.outbound == say(row.policy["tone"], row.language) + " " + say(
                    row.reason, row.language
                )
        assert (await client.get(ROOT + "/metrics", headers=owner)).json()["cases"] == 20


@pytest.mark.anyio
@pytest.mark.parametrize("expire", [False, True])
async def test_cookie_session_scope_and_revocation(reviewer_app, expire):
    app = reviewer_app
    url = ROOT + "/reviewer"
    site = {"Sec-Fetch-Site": "same-origin"}
    start = ENTRY | site | {"X-Relay-Browser": "start"}
    resume = start | {"X-Relay-Browser": "resume"}
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app), base_url="https://fixture.test"
        ) as client,
    ):
        assert (await client.post(url, headers=resume)).status_code == 401
        assert (
            await client.post(url, headers=start | {"Sec-Fetch-Site": "cross-site"})
        ).status_code == 403
        issued = await client.post(url, headers=start)
        assert issued.status_code == 201
        cookie = issued.headers["set-cookie"].lower()
        assert all(
            flag in cookie
            for flag in ("httponly", "secure", "samesite=strict", "max-age=2700", "path=/")
        )
        selector = issued.json()["access_token"]
        assert selector.startswith("workspace.") and selector not in cookie
        saved = client.cookies["__Host-relay-review"]
        assert saved not in issued.text
        scoped = site | {"X-Relay-Session": selector.split(".")[1]}
        assert (await client.post(url, headers=resume)).json() == issued.json()
        assert (await client.get(ROOT + "/cases")).status_code == 401
        assert (await client.get(ROOT + "/cases", headers=bearer(selector))).status_code == 401
        spoofed = scoped | {"X-Relay-Session": uuid4().hex}
        assert (await client.get(ROOT + "/cases", headers=spoofed)).status_code == 401
        for path, method, headers in [
            (url, "POST", resume),
            (url, "DELETE", scoped),
            (ROOT + "/cases", "GET", scoped),
        ]:
            assert (
                await client.request(
                    method, path, headers=headers | {"Sec-Fetch-Site": "same-site"}
                )
            ).status_code == 403
        cases = (await client.get(ROOT + "/cases", headers=scoped)).json()["items"]
        cid = next(c["id"] for c in cases if c["awb"] == "SYNTHETIC-1")
        access = await client.post(ROOT + f"/cases/{cid}/customer-access", headers=scoped)
        chat = bearer(access.json()["access_token"])
        assert (await client.get(ROOT + "/chat/" + cid, headers=chat)).status_code == 200
        if expire:
            with app.state.frontend.service.engine.begin() as conn:
                conn.execute(update(reviewer.sessions).values(expires_at=func.now()))
        else:
            assert (await client.delete(url, headers=scoped)).status_code == 204
            assert "__Host-relay-review" not in client.cookies
            client.cookies.set("__Host-relay-review", saved)
        assert (await client.post(url, headers=resume)).status_code == 401
        assert (await client.get(ROOT + "/cases", headers=scoped)).status_code == 401
        assert (await client.get(ROOT + "/chat/" + cid, headers=chat)).status_code == 401
