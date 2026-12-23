import asyncio
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from datetime import timedelta
from logging import getLogger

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
from relay_ndr.integrations.dellivery import Dellivery
from relay_ndr.integrations.recovery_agent import DisabledAgent
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.services.automation import AutomationSettings, Operations, maintain, periodic
from relay_ndr.services.conversations import ConversationService
from relay_ndr.services.reviewer import cleanup
from relay_ndr.services.voice import TrialSettings, trial_cycle

logger = getLogger(__name__)


async def expire_reviewers(engine) -> None:
    while True:
        try:
            await run_in_threadpool(cleanup, engine)
        except Exception:
            logger.warning("reviewer_cleanup_failed")
        await asyncio.sleep(60)


def create_app(
    settings: Settings | None = None, *, evaluation: EvaluationRuntime | None = None
) -> FastAPI:
    cfg = FrontendSettings()
    enable_eval = cfg.mode != "demo" and EvalSettings().eval_enabled

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_db_engine(settings if settings is not None else Settings())
        app.state.db_engine = engine
        tasks = []
        try:
            if cfg.mode != "disabled":
                app.state.frontend = await run_in_threadpool(build_runtime, engine, cfg)
                if cfg.reviewer_enabled:
                    tasks.append(
                        asyncio.create_task(expire_reviewers(app.state.frontend.service.engine))
                    )
            if enable_eval and evaluation is None:
                runtime = sandbox_runtime(engine)
                app.state.evaluation = runtime

                async def resume_sessions() -> None:
                    await asyncio.to_thread(
                        maintain, runtime.service, bindings=runtime.active_bindings()
                    )

                tasks.append(asyncio.create_task(periodic(resume_sessions, 10)))
            automation = AutomationSettings()
            if (
                cfg.mode == "disabled"
                and not enable_eval
                and not automation.enabled
                and os.getenv("RELAY_INFOBIP_VOICE_ENABLED", "").lower() == "true"
            ):
                # Dedicated, operator-prepared synthetic database only. No TMS binding.
                trial = TrialSettings()
                private = ConversationService(
                    engine,
                    DisabledAgent(),
                    reminder_delay=timedelta(minutes=30),
                    handoff_delay=timedelta(minutes=30),
                )

                async def check_trial() -> None:
                    await asyncio.to_thread(trial_cycle, private, trial)

                tasks.append(asyncio.create_task(periodic(check_trial, 10)))
            if automation.enabled:
                if enable_eval or cfg.mode != "live" or not automation.tms_key:
                    raise ValueError("Automation requires dedicated live operations")
                service = app.state.frontend.service
                operations = Operations(
                    service, Dellivery(automation.tms_key), cfg.source, automation.writes
                )
                service.serviceable = operations.serviceable
                for job, seconds in (
                    (operations.ingest, 300),
                    (operations.prepare, 30),
                    (operations.reconcile, 10),
                ):
                    tasks.append(asyncio.create_task(periodic(job, seconds)))
            yield
        finally:
            for task in tasks:
                task.cancel()
            for task in tasks:
                with suppress(asyncio.CancelledError):
                    await task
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
