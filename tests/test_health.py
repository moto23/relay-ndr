import logging

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, SecretStr
from sqlalchemy.exc import OperationalError

from relay_ndr.api.health import get_engine
from relay_ndr.core.config import Settings
from relay_ndr.main import create_app

pytestmark = pytest.mark.anyio


async def test_liveness_does_not_connect_to_database() -> None:
    app = create_app(Settings(db_password=SecretStr("test-only")))

    def unexpected_engine_access() -> None:
        raise AssertionError("liveness accessed the database")

    app.dependency_overrides[get_engine] = unexpected_engine_access
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app), base_url="http://test") as client,
    ):
        response = await client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["Cache-Control"] == "no-store"


async def test_readiness_masks_database_errors(caplog: pytest.LogCaptureFixture) -> None:
    app = create_app(Settings(db_password=SecretStr("test-only")))
    private_detail = "private-database-detail"

    class FailedEngine:
        def connect(self) -> None:
            raise OperationalError(None, None, OSError(private_detail))

    app.dependency_overrides[get_engine] = FailedEngine
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app), base_url="http://test") as client,
    ):
        response = await client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert response.headers["Cache-Control"] == "no-store"
    assert "database_readiness_failed" in caplog.messages
    assert private_detail not in caplog.text


async def test_unexpected_errors_do_not_echo_private_details(
    caplog: pytest.LogCaptureFixture,
) -> None:
    app = create_app(Settings(db_password=SecretStr("test-only")))
    private_detail = "private-request-detail"

    @app.get("/test-error")
    def fail() -> None:
        raise ValueError(private_detail)

    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app), base_url="http://test") as client,
    ):
        response = await client.get("/test-error")
    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert "unhandled_request_error" in caplog.messages
    assert private_detail not in caplog.text


async def test_validation_error_does_not_echo_invalid_input(
    caplog: pytest.LogCaptureFixture,
) -> None:
    app = create_app(Settings(db_password=SecretStr("test-only")))
    private_detail = "private-validation-input"

    class Payload(BaseModel):
        count: int

    @app.post("/test-validation")
    def validate(payload: Payload) -> Payload:
        return payload

    with caplog.at_level(logging.INFO):
        async with (
            app.router.lifespan_context(app),
            AsyncClient(transport=ASGITransport(app), base_url="http://test") as client,
        ):
            response = await client.post("/test-validation", json={"count": private_detail})
    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid request"}
    assert private_detail not in caplog.text
