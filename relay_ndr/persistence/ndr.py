from collections.abc import Sequence

from sqlalchemy import Engine, String, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Mapped, mapped_column

from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.persistence.database import Base


class NdrEvent(Base):
    __tablename__ = "ndr_event"

    source: Mapped[str] = mapped_column(String, primary_key=True)
    ndr_id: Mapped[str] = mapped_column(String, primary_key=True)
    awb: Mapped[str] = mapped_column(String)


def store_page(engine: Engine, source: str, events: Sequence[NdrIdentity]) -> int:
    """Commit the page together. Replays must agree on the shipment identity."""
    if not source.strip():
        raise ValueError("A stable source alias is required")
    identities: dict[str, str] = {}
    for event in events:
        if identities.setdefault(event.ndr_id, event.awb) != event.awb:
            raise ValueError("Conflicting shipment identity within page")
    if not identities:
        return 0
    rows = [dict(source=source, ndr_id=key, awb=identities[key]) for key in sorted(identities)]
    with engine.begin() as conn:
        inserted = conn.execute(
            insert(NdrEvent).values(rows).on_conflict_do_nothing().returning(NdrEvent.ndr_id)
        ).all()
        stored = conn.execute(
            select(NdrEvent.ndr_id, NdrEvent.awb).where(
                NdrEvent.source == source, NdrEvent.ndr_id.in_(identities)
            )
        ).all()
        if dict(stored) != identities:
            raise ValueError("Conflicting stored shipment identity")
        return len(inserted)
