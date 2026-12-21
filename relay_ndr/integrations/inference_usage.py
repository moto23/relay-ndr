"""Request-local, content-free usage accounting. Missing metering remains unknown."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass


@dataclass
class Attempt:
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None

    outcome: str = "unknown"
    latency_ms: float | None = None

    def meter(self, inputs: object, total: object) -> None:
        if type(inputs) is int and type(total) is int and 0 <= inputs <= total:
            self.input_tokens = inputs
            self.output_tokens = total - inputs


_active: ContextVar[list[Attempt] | None] = ContextVar("inference_usage", default=None)


@contextmanager
def capture_usage() -> Iterator[list[Attempt]]:
    attempts: list[Attempt] = []
    token = _active.set(attempts)
    try:
        yield attempts
    finally:
        _active.reset(token)
        parent = _active.get()
        if parent is not None:
            parent.extend(attempts)


def attempt(provider: str, model: str) -> Attempt:
    item = Attempt(provider, model)
    bucket = _active.get()
    if bucket is not None:
        bucket.append(item)
    return item
