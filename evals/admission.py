"""Bounded ASGI admission experiment. Use a disposable local database only."""

import asyncio
import json
import os
import time
from contextlib import ExitStack, asynccontextmanager
from datetime import date
from math import ceil
from statistics import median
from uuid import uuid4

import httpx
from sqlalchemy import event, func, update

from evals.challenge import observe
from evals.replay import isolated_db
from relay_ndr.api import frontend
from relay_ndr.core.config import Settings
from relay_ndr.main import create_app
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.services import reviewer

ROOT = "/api/frontend"
ENTRY = {"X-Relay-Review": "1"}


@asynccontextmanager
async def demo():
    app = create_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app, raise_app_exceptions=False),
            base_url="http://fixture",
        ) as client,
    ):
        yield client, app.state.frontend.service.engine


async def start(client, index=0):
    before = time.perf_counter()
    response = await client.post(
        ROOT + "/reviewer", headers=ENTRY | {"X-Forwarded-For": f"192.0.2.{index + 1}"}
    )
    if response.status_code == 429:
        assert response.headers.get("Retry-After") == "60"
    return response, (time.perf_counter() - before) * 1000


async def batch(n, scoped):
    frontend.DEMO_SCHEMA = "admission_" + uuid4().hex
    async with demo() as (client, engine):
        usage = []
        event.listen(engine.pool, "checkout", lambda *_: usage.append(engine.pool.checkedout()))
        cpu = time.process_time()
        burst = asyncio.gather(*(start(client, i) for i in range(n)))
        if n == 10:
            steps, _ = await observe(
                scoped,
                language="en",
                reason="FUTURE_DELIVERY_REQUESTED",
                mode="COD",
                day=date(2026, 1, 5),
                turns=["deliver tomorrow morning", "yes"],
            )
            assert steps[-1]["verified"]
        results = await burst
        cpu = time.process_time() - cpu
        times = sorted(t for _, t in results)
        owners = [
            {"Authorization": "Bearer " + r.json()["access_token"]}
            for r, _ in results
            if r.status_code == 201
        ]
        refused = sum(r.status_code == 429 for r, _ in results)
        assert len({x["Authorization"] for x in owners}) == len(owners) <= 10
        print(
            json.dumps(
                dict(
                    starts=n,
                    ok=len(owners),
                    limited=refused,
                    errors=n - len(owners) - refused,
                    p50_ms=round(median(times)),
                    p95_ms=round(times[ceil(n * 0.95) - 1]),
                    peak_pool=max(usage),
                    cpu_seconds=round(cpu, 2),
                )
            ),
            flush=True,
        )

        async def cases(headers):
            page = await client.get(ROOT + "/cases", headers=headers)
            assert page.status_code == 200
            return {case["id"] for case in page.json()["items"]}

        first = await cases(owners[0])
        assert len(first) == 20 and first == await cases(owners[0])
        if len(owners) > 1:
            assert first.isdisjoint(await cases(owners[1]))
            assert (
                await client.get(ROOT + "/cases/" + next(iter(first)), headers=owners[1])
            ).status_code == 404
    async with demo() as (client, engine):
        assert await cases(owners[0]) == first
        with engine.begin() as conn:
            conn.execute(update(reviewer.sessions).values(expires_at=func.now()))
            assert reviewer.purge_expired(conn) == len(owners)
        assert (await client.get(ROOT + "/cases", headers=owners[0])).status_code in (401, 403, 404)
        if n == 1:
            with ExitStack() as held:
                for _ in range(15):
                    held.enter_context(engine.connect())
                full, elapsed = await start(client)
            recovered, _ = await start(client)
            print(
                json.dumps(
                    dict(
                        saturated=full.status_code,
                        wait_ms=round(elapsed),
                        recovered=recovered.status_code,
                    )
                ),
                flush=True,
            )
            assert recovered.status_code == 201


async def run():
    cfg = Settings()
    if (
        cfg.db_host != "127.0.0.1"
        or cfg.db_port == 5432
        or os.getenv("RELAY_TEST_POSTGRES") != "true"
    ):
        raise ValueError("Select ephemeral local test PostgreSQL")
    os.environ.update(
        RELAY_FRONTEND_MODE="demo",
        RELAY_FRONTEND_REVIEWER_ENABLED="true",
        RELAY_EVAL_ENABLED="false",
        RELAY_AUTOMATION_ENABLED="false",
        RELAY_FRONTEND_OPERATOR_TOKEN=uuid4().hex,
        RELAY_FRONTEND_VIEWER_TOKEN=uuid4().hex,
    )
    engine = create_db_engine(cfg)
    try:
        with isolated_db(engine) as scoped:
            for n in (1, 5, 10, 12):
                await batch(n, scoped)
    finally:
        engine.dispose()


if __name__ == "__main__":
    asyncio.run(run())
