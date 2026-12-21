import os
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr

from relay_ndr.core.config import Settings
from relay_ndr.main import create_app

pytestmark = [
    pytest.mark.anyio,
    pytest.mark.skipif(
        os.environ.get("RELAY_TEST_POSTGRES", "").lower() != "true",
        reason="set RELAY_TEST_POSTGRES=true to exercise real PostgreSQL",
    ),
]


async def test_readiness_queries_real_postgres() -> None:
    app = create_app()
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app), base_url="http://test") as client,
    ):
        response = await client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


async def test_postgres_authentication_failure_keeps_liveness_healthy() -> None:
    settings = Settings(db_password=SecretStr(uuid4().hex))
    app = create_app(settings)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app), base_url="http://test") as client,
    ):
        ready = await client.get("/health/ready")
        live = await client.get("/health/live")
    assert ready.status_code == 503
    assert ready.json() == {"status": "unavailable"}
    assert live.status_code == 200
