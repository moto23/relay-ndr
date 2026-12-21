from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.concurrency import run_in_threadpool

from relay_ndr.api.errors import handle_unexpected_error, handle_validation_error
from relay_ndr.api.evaluation import EvalSettings, EvaluationRuntime, evaluation_router
from relay_ndr.api.health import router as health_router
from relay_ndr.core.config import Settings
from relay_ndr.persistence.database import create_db_engine


def create_app(
    settings: Settings | None = None, *, evaluation: EvaluationRuntime | None = None
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_db_engine(settings if settings is not None else Settings())
        app.state.db_engine = engine
        try:
            yield
        finally:
            await run_in_threadpool(engine.dispose)

    app = FastAPI(title="RelayNDR", version="0.1.0", lifespan=lifespan, debug=False)
    app.middleware("http")(handle_unexpected_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.include_router(health_router)
    if EvalSettings().eval_enabled:
        app.include_router(evaluation_router(evaluation))
    return app


app = create_app()
