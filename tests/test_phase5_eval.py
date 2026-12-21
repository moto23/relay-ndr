import json

import httpx
import pytest
from pydantic import SecretStr

from evals.replay import FIXTURE, load_cases, score
from relay_ndr.domain.chat import mask
from relay_ndr.integrations.inference_usage import capture_usage
from relay_ndr.integrations.recovery_agent import (
    AgentSettings,
    AgentUnavailable,
    FallbackAgent,
    GeminiAgent,
    GroqAgent,
    configured_agent,
)


def test_synthetic_dataset_and_conservative_scoring():
    label, cases = load_cases(FIXTURE)
    assert label == "synthetic" and len(cases) == 12
    assert score({"action": "prepaid"}, {"action": "confirm"}) == "outcome_mismatch"
    assert (
        score(
            {"action": "reattempt", "slot": "morning"}, {"action": "reattempt", "slot": "evening"}
        )
        == "field_mismatch"
    )
    assert (
        score({"action": "reattempt", "unknown": 1}, {"action": "reattempt"})
        == "unsupported_gold_field"
    )


@pytest.mark.parametrize(
    "primary_status,secondary_status,expected",
    [(429, 200, "prepaid"), (503, 503, None), (403, 200, None)],
)
def test_fallback_same_masked_schema_and_shared_attempt_budget(
    primary_status, secondary_status, expected
):
    cfg = AgentSettings(
        agent_provider="gemini",
        gemini_api_key=SecretStr("fake"),
        groq_api_key=SecretStr("fake"),
        groq_fallback=True,
        agent_attempts=2,
    )
    assert isinstance(configured_agent(cfg), FallbackAgent)
    calls = []

    def google(req):
        calls.append(req)
        return httpx.Response(primary_status)

    def groq(req):
        calls.append(req)
        body = json.loads(req.content)
        assert body["response_format"]["json_schema"]["strict"] is True
        assert body["max_completion_tokens"] == 256
        assert req.url.host == "api.groq.com"
        return httpx.Response(
            secondary_status,
            json={
                "usage": {"prompt_tokens": 123, "total_tokens": 130},
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps({"intent": "prepaid", "language": "en"})},
                    }
                ],
            },
        )

    agent = FallbackAgent(
        GeminiAgent(cfg, transport=httpx.MockTransport(google)),
        GroqAgent(cfg, transport=httpx.MockTransport(groq)),
    )
    with capture_usage() as usage:
        args = {
            "masked": mask("prepaid FixtureName 9998887776 fixture@example.invalid"),
            "language": "en",
            "stage": "open",
        }
        if expected:
            assert agent.interpret(**args).intent == expected
        else:
            with pytest.raises(AgentUnavailable):
                agent.interpret(**args)
    assert len(calls) == len(usage) == (1 if primary_status == 403 else 2)
    assert usage[0].input_tokens is None
    if expected:
        assert (usage[1].input_tokens, usage[1].output_tokens) == (123, 7)
    for req in calls:
        assert all(
            v not in req.content.lower()
            for v in (b"fixturename", b"9998887776", b"example.invalid")
        )


def test_fallback_rejects_untrusted_output_and_raw_input():
    cfg = AgentSettings(groq_api_key=SecretStr("fake"))
    calls = []

    def invalid(req):
        calls.append(req)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": '{"intent":"approve refund","language":"en"}'},
                    }
                ]
            },
        )

    provider = GroqAgent(cfg, transport=httpx.MockTransport(invalid))
    with pytest.raises(ValueError):
        provider.interpret(masked="private@example.invalid", stage="open", language="en")
    with pytest.raises(AgentUnavailable):
        provider.interpret(masked="refund", stage="open", language="en")
    assert len(calls) == 1


def test_cost_and_failure_denominators(monkeypatch):
    from datetime import UTC, datetime

    from evals import replay as harness
    from relay_ndr.integrations.inference_usage import attempt

    cases = load_cases(FIXTURE)[1][:2]

    def observe(engine, case, *args):
        call = attempt("fixture", "model")
        call.meter(100, 120)
        call.latency_ms = 67
        call.outcome = "validated"
        return {
            "action": "reattempt",
            "day_offset": 1,
            "slot": "morning" if case == cases[0] else "evening",
        }

    monkeypatch.setattr(harness, "replay", observe)

    def run(rates):
        return harness.report(
            None, cases, "synthetic", None, "metering fixture", datetime.now(UTC), set(), rates
        )

    result = run({"fixture/model": [1, 2]})
    assert result["provider_reliability"]["fixture"] == dict(
        attempts=2, outcomes={"validated": 2}, median_ms=67, p95_ms=67
    )
    assert result["by_language"]["en"]["assisted_action_correct"] == 1
    assert result["accuracy"] == 0.5 and result["action_accuracy"] == 1
    assert result["failures"] == {"field_mismatch": 1}
    assert result["reported_input_tokens"] == 200 and result["reported_output_tokens"] == 40
    assert result["estimated_usd_per_fixture_rescue"] == pytest.approx(0.00028)
    assert run({})["estimated_cost_usd"] is None

    def outage(*args):
        attempt("fixture", "model")
        raise RuntimeError("synthetic")

    monkeypatch.setattr(harness, "replay", outage)
    result = run({"fixture/model": [1, 2]})
    assert (
        result["estimated_cost_usd"] is None and result["estimated_usd_per_fixture_rescue"] is None
    )
    assert result["attempts_missing_usage"] == 2 and result["failures"] == {"execution_error": 2}
