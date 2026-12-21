"""Import a local pilot JSONL file using the same atomic persistence path as feed pages."""

import argparse
from collections.abc import Iterable
from itertools import batched
from pathlib import Path

from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError

from relay_ndr.core.config import Settings
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.persistence.ndr import store_page


def import_seed(engine: Engine, source: str, lines: Iterable[str]) -> int:
    inserted = 0
    for page_no, lines_page in enumerate(batched(lines, 50), start=1):
        try:
            events = [NdrIdentity.model_validate_json(line) for line in lines_page]
        except ValueError:
            raise ValueError(f"Invalid NDR record in seed batch {page_no}") from None
        inserted += store_page(engine, source, events)
    return inserted


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--source", required=True, help="Stable non-secret source alias")
    args = parser.parse_args()
    engine = create_db_engine(Settings())
    try:
        with args.file.open(encoding="utf-8") as stream:
            count = import_seed(engine, args.source, stream)
        print(f"Inserted {count} event identities")
    except SQLAlchemyError:
        parser.exit(1, "Database error while importing seed records\n")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
