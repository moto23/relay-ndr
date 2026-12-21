"""Poll the configured local sandbox tenant. Only event identities are persisted."""

import argparse
import asyncio

from pydantic import SecretStr
from sqlalchemy.exc import SQLAlchemyError

from relay_ndr.core.config import Settings
from relay_ndr.integrations.dellivery import Dellivery
from relay_ndr.integrations.tms import TmsReadError
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.services.dellivery import ingest_open


class PollSettings(Settings):
    tms_api_key: SecretStr


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, help="Stop after this many pages (default: all)")
    parser.add_argument("--status", choices=("open", "closed"), default="open")
    args = parser.parse_args()
    settings = PollSettings()
    engine = create_db_engine(settings)
    try:
        client = Dellivery(settings.tms_api_key)
        count = asyncio.run(ingest_open(engine, client, pages=args.pages, status=args.status))
        print(f"Inserted {count} event identities")
    except (TmsReadError, SQLAlchemyError, ValueError):
        parser.exit(1, "Polling failed. Check tenant, rate budget and database readiness.\n")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
