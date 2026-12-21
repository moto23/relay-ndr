import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from sqlalchemy import Engine

from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.persistence.ndr import store_page


@dataclass(frozen=True)
class Page:
    """Internal adapter output. Continuation is opaque to the ingestion service."""

    events: tuple[NdrIdentity, ...]
    continuation: str | None


async def ingest_feed(
    engine: Engine,
    source: str,
    fetch: Callable[[str | None], Awaitable[Page]],
    *,
    max_pages: int = 1000,
) -> int:
    token = None
    seen: set[str] = set()
    inserted = 0
    for _ in range(max_pages):
        page = await fetch(token)
        if page.continuation in seen:
            raise ValueError("Repeated feed continuation")
        inserted += await asyncio.to_thread(store_page, engine, source, page.events)
        token = page.continuation
        if token is None:
            return inserted
        seen.add(token)
    raise ValueError("Feed page limit reached")
