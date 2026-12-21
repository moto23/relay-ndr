"""One reservation per permitted evaluator request. Never store prompts or credentials."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column

from relay_ndr.persistence.database import Base


class InferenceAttempt(Base):
    __tablename__ = "eval_inference"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    started: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    provider: Mapped[str] = mapped_column(server_default="groq")
    cooldown_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    latency_ms: Mapped[int | None]
    outcome: Mapped[str]
    input_tokens: Mapped[int | None]
    output_tokens: Mapped[int | None]
