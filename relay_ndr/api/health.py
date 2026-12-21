from logging import getLogger
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError
from starlette.status import HTTP_503_SERVICE_UNAVAILABLE

logger = getLogger(__name__)
router = APIRouter(prefix="/health", tags=["health"])


class LiveStatus(BaseModel):
    status: Literal["ok"]


class ReadyStatus(BaseModel):
    status: Literal["ready", "unavailable"]


def get_engine(request: Request) -> Engine:
    engine: Engine = request.app.state.db_engine
    return engine


@router.get("/live")
def live(response: Response) -> LiveStatus:
    response.headers["Cache-Control"] = "no-store"
    return LiveStatus(status="ok")


@router.get("/ready", responses={503: {"model": ReadyStatus}})
def ready(response: Response, engine: Annotated[Engine, Depends(get_engine)]) -> ReadyStatus:
    response.headers["Cache-Control"] = "no-store"
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.warning("database_readiness_failed")
        response.status_code = HTTP_503_SERVICE_UNAVAILABLE
        return ReadyStatus(status="unavailable")
    return ReadyStatus(status="ready")
