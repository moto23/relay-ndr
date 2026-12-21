from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.concurrency import run_in_threadpool

from relay_ndr.api.errors import handle_unexpected_error, handle_validation_error
from relay_ndr.api.evaluation import (
    EvalSettings,
    EvaluationRuntime,
    evaluation_router,
    sandbox_runtime,
)
from relay_ndr.api.frontend import FrontendSettings, build_runtime
from relay_ndr.api.frontend import router as frontend_router
from relay_ndr.api.health import router as health_router
from relay_ndr.core.config import Settings
from relay_ndr.persistence.database import create_db_engine


def create_app(
    settings: Settings | None = None, *, evaluation: EvaluationRuntime | None = None
) -> FastAPI:
    cfg = FrontendSettings()
    enable_eval = cfg.mode != "demo" and EvalSettings().eval_enabled

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_db_engine(settings if settings is not None else Settings())
        app.state.db_engine = engine
        try:
            if cfg.mode != "disabled":
                app.state.frontend = await run_in_threadpool(build_runtime, engine, cfg)
            if enable_eval and evaluation is None:
                app.state.evaluation = sandbox_runtime(engine)
            yield
        finally:
            await run_in_threadpool(engine.dispose)

    app = FastAPI(title="RelayNDR", version="0.1.0", lifespan=lifespan, debug=False)
    app.middleware("http")(handle_unexpected_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)

    @app.middleware("http")
    async def private_frontend(request: Request, call_next):
        response = await call_next(request)
        if request.url.path.startswith(("/api/frontend/", "/api/eval/")):
            response.headers["Cache-Control"] = "no-store"
        return response

    app.include_router(frontend_router)
    app.include_router(health_router)
    if enable_eval:
        app.state.evaluation = evaluation
        app.include_router(evaluation_router())
    return app


app = create_app()
