"""Plan or run one explicitly authorized Groq sample with fixture TMS only."""

import hashlib
from collections import Counter
from time import monotonic, sleep

from evals.pilot import Case
from relay_ndr.domain.chat import Agent, Interpretation, Language
from relay_ndr.integrations.recovery_agent import AgentUnavailable

MODEL = "openai/gpt-oss-20b"
RATES = {f"groq/{MODEL}": [0.17, 0.36]}
SIZE = 16
MAX_CALLS = 8
PER_LANGUAGE = 2
MAX_OUTPUT = 256
INPUT_ESTIMATE = 1500
INTERVAL = 16


def sample(cases: list[Case]) -> list[Case]:
    def strata(case: Case) -> tuple[str, str, str]:
        return case.language, case.reason_code, case.gold["action"]

    remaining = sorted(
        cases, key=lambda case: hashlib.sha256(case.conversation_id.encode()).digest()
    )
    coverage = Counter()
    chosen = []
    for _ in range(min(SIZE, len(remaining))):

        def priority(case: Case) -> tuple[int, int]:
            counts = [coverage[i, v] for i, v in enumerate(strata(case))]
            return sum(n == 0 for n in counts), -sum(counts)

        case = max(remaining, key=priority)
        remaining.remove(case)
        chosen.append(case)
        coverage.update(enumerate(strata(case)))
    # Keep the same stratified set and interleave languages before spending quota.
    buckets = [[c for c in chosen if c.language == lang] for lang in ("en", "hi", "hinglish", "ta")]
    return [b[i] for i in range(len(chosen)) for b in buckets if i < len(b)]


def plan(cases: list[Case]) -> dict:
    requests = sum(len(c.customer_turns) for c in cases)
    return {
        "cases": len(cases),
        "max_starts_per_language": PER_LANGUAGE,
        "language": Counter(c.language for c in cases),
        "reason": Counter(c.reason_code for c in cases),
        "gold_action": Counter(c.gold["action"] for c in cases),
        "request_upper_bound": min(requests, MAX_CALLS),
        "total_output_token_cap": min(requests, MAX_CALLS) * MAX_OUTPUT,
        "estimated_input_token_budget": min(requests, MAX_CALLS) * INPUT_ESTIMATE,
        "estimated_usd": min(requests, MAX_CALLS)
        * (INPUT_ESTIMATE * 0.17 + MAX_OUTPUT * 0.36)
        / 1e6,
        "min_seconds_between_starts": INTERVAL,
    }


class BoundedGroq:
    def __init__(self, agent: Agent):
        self.agent = agent
        self.started = 0
        self.by_language = Counter()
        self.case_language: Language | None = None
        self.next_start = 0.0
        self.stop_reason: str | None = None
        self.failure: dict | None = None

    def interpret(self, *, masked: str, stage: str, language: Language) -> Interpretation:
        if self.stop_reason or self.started >= MAX_CALLS:
            self.stop_reason = self.stop_reason or "request_budget"
            raise AgentUnavailable("Evaluation provider budget stopped")
        bucket = self.case_language or language
        if self.by_language[bucket] >= PER_LANGUAGE:
            raise AgentUnavailable("Language budget exhausted")
        self.by_language[bucket] += 1
        sleep(max(0, self.next_start - monotonic()))
        self.started += 1
        self.next_start = monotonic() + INTERVAL
        try:
            return self.agent.interpret(masked=masked, stage=stage, language=language)
        except (AgentUnavailable, ValueError) as exc:
            self.stop_reason = "provider_error"
            if isinstance(exc, AgentUnavailable):
                self.failure = {"status": exc.status, "category": exc.category, "code": exc.code}
            raise AgentUnavailable("Evaluation provider stopped after failure") from exc
