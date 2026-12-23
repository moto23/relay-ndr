"""Internal confirmed intents and adapter evidence, independent of the TMS wire format."""

from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Annotated, Literal, Protocol
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class Reattempt(Command):
    kind: Literal["reattempt"]
    day: date
    slot: Literal["morning", "afternoon", "evening"]


class CorrectAddress(Command):
    kind: Literal["correct_address"]
    # Reference an immutable confirmed address in a future protected store.
    address_ref: UUID


class ChangeDisposition(Command):
    kind: Literal["prepaid", "return_to_origin", "opt_out"]


type RecoveryCommand = Annotated[
    Reattempt | CorrectAddress | ChangeDisposition, Field(discriminator="kind")
]
commands = TypeAdapter(RecoveryCommand)


@dataclass(frozen=True)
class Operation:
    key: UUID
    source: str
    awb: str
    command: RecoveryCommand
    replay: bool = False


class WriteOutcome(StrEnum):
    ACKNOWLEDGED = "acknowledged"
    DEFINITELY_REJECTED = "definitely_rejected"
    RETRYABLE_NOT_APPLIED = "retryable_not_applied"
    HTTP_500 = "http_500"
    UNKNOWN = "unknown"


class Evidence(StrEnum):
    VERIFIED = "verified"
    UNAVAILABLE = "unavailable"
    INCONCLUSIVE = "inconclusive"
    PARTIAL = "partial"
    UNCHANGED = "unchanged_after_500"


class WriteAdapter(Protocol):
    """Use the same operation key on every dispatch. Verify the entire specific intent."""

    def apply(self, op: Operation) -> WriteOutcome: ...
    def verify(self, op: Operation) -> Evidence: ...


class State(StrEnum):
    QUEUED = "queued"
    SENDING = "sending"
    RETRY_WRITE = "retry_write"
    CHECK = "check"
    VERIFYING = "verifying"
    VERIFIED = "verified"
    REJECTED = "rejected"
    ESCALATED = "escalated"


TERMINAL = (State.VERIFIED, State.REJECTED, State.ESCALATED)
