import asyncio
import os
from collections.abc import Iterator
from uuid import uuid4

import httpx
import pytest
from pydantic import BaseModel, SecretStr
from sqlalchemy import Engine, delete, select

from relay_ndr.core.config import Settings
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.integrations.tms import ReadBudget, TmsReadClient
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.persistence.ndr import NdrEvent, store_page
from relay_ndr.services.import_seed import import_seed
from relay_ndr.services.ingestion import Page, ingest_feed

pytestmark = pytest.mark.skipif(
    os.getenv("RELAY_TEST_POSTGRES", "").lower() != "true",
    reason="requires migrated test PostgreSQL",
)


@pytest.fixture
def target() -> Iterator[tuple[Engine, str]]:
    engine = create_db_engine(Settings())
    source = "fixture-" + uuid4().hex
    try:
        yield engine, source
    finally:
        with engine.begin() as conn:
            conn.execute(delete(NdrEvent).where(NdrEvent.source == source))
        engine.dispose()


class FixturePage(BaseModel):
    batch: tuple[NdrIdentity, ...]
    more: str | None


@pytest.mark.anyio
async def test_paged_ingestion_replay_and_resume(target: tuple[Engine, str]) -> None:
    engine, source = target
    calls = []
    item = {"ndr_id": "event-a", "awb": "parcel-a"}
    broken = True

    def handler(req: httpx.Request) -> httpx.Response:
        offset = req.url.params.get("fixture_position")
        calls.append(offset)
        if offset is None:
            return httpx.Response(200, json={"batch": [item], "more": "second"})
        if broken:
            return httpx.Response(200, json={"batch": [{"awb": "parcel-b"}], "more": None})
        return httpx.Response(
            200, json={"batch": [item, {"ndr_id": "event-b", "awb": "parcel-b"}], "more": None}
        )

    async with TmsReadClient(
        "https://fixture.invalid",
        ReadBudget(),
        credential_header="X-Fixture",
        credential=SecretStr("fixture-only"),
        transport=httpx.MockTransport(handler),
    ) as api:

        async def fetch(token: str | None) -> Page:
            raw = await api.get_json("fixture", {"fixture_position": token} if token else None)
            decoded = FixturePage.model_validate(raw)
            return Page(decoded.batch, decoded.more)

        with pytest.raises(ValueError):
            await ingest_feed(engine, source, fetch)
        broken = False
        assert await ingest_feed(engine, source, fetch) == 1
        assert await ingest_feed(engine, source, fetch) == 0
    assert calls == [None, "second"] * 3
    with engine.connect() as conn:
        assert set(conn.scalars(select(NdrEvent.ndr_id).where(NdrEvent.source == source))) == {
            "event-a",
            "event-b",
        }


@pytest.mark.anyio
async def test_concurrent_duplicate_and_conflicting_batch(target: tuple[Engine, str]) -> None:
    engine, source = target
    events = [NdrIdentity(ndr_id="event-a", awb="parcel-a")]
    counts = await asyncio.gather(
        *(asyncio.to_thread(store_page, engine, source, events) for _ in range(3))
    )
    assert sorted(counts) == [0, 0, 1]
    with pytest.raises(ValueError, match="Conflicting stored"):
        store_page(
            engine,
            source,
            [
                NdrIdentity(ndr_id="event-b", awb="parcel-b"),
                NdrIdentity(ndr_id="event-a", awb="different"),
            ],
        )
    assert import_seed(engine, source, ['{"ndr_id":"event-b","awb":"parcel-b"}']) == 1


@pytest.mark.anyio
async def test_repeated_cursor_terminates(target: tuple[Engine, str]) -> None:
    async def repeat(_: str | None) -> Page:
        return Page((), "same")

    with pytest.raises(ValueError, match="Repeated"):
        await ingest_feed(*target, repeat)
