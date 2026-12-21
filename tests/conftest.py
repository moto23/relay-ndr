import pytest


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def isolated_demo(monkeypatch):
    import os
    from uuid import uuid4

    from sqlalchemy.schema import DropSchema

    from relay_ndr.api import frontend
    from relay_ndr.core.config import Settings
    from relay_ndr.persistence.database import create_db_engine

    if os.getenv("RELAY_TEST_POSTGRES", "").lower() != "true":
        pytest.skip("requires migrated PostgreSQL")
    schema = "test_demo_" + uuid4().hex
    monkeypatch.setattr(frontend, "DEMO_SCHEMA", schema)
    yield
    engine = create_db_engine(Settings())
    try:
        with engine.begin() as db:
            db.execute(DropSchema(schema, cascade=True, if_exists=True))
    finally:
        engine.dispose()
