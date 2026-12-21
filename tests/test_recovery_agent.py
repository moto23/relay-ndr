import json

import httpx
import pytest
from pydantic import SecretStr

from evals.groq_sample import BoundedGroq
from relay_ndr.integrations.recovery_agent import (
    AgentSettings,
    AgentUnavailable,
    GeminiAgent,
    GroqAgent,
    configured_agent,
)


@pytest.mark.parametrize(
    "status,category,code",
    [
        (400, "permanent", "invalid_request_error"),
        (429, "quota", None),
        (503, "transient", None),
        (None, "timeout", None),
        (200, "permanent", "malformed"),
    ],
)
def test_groq_sanitizes_failure_and_stops_batch(status, category, code):
    calls = []

    def handle(request):
        calls.append(request)
        body = json.loads(request.content)
        assert body["reasoning_effort"] == "low"
        assert body["max_completion_tokens"] == 256
        schema = body["response_format"]["json_schema"]
        assert schema["strict"] and not schema["schema"]["additionalProperties"]
        assert set(schema["schema"]["required"]) == {"intent", "language"}
        if status is None:
            raise httpx.ReadTimeout("private")
        return httpx.Response(
            status,
            json={
                "error": {
                    "type": "invalid_request_error" if status == 400 else "private",
                    "code": "private",
                    "message": "private",
                    "failed_generation": "private",
                }
            },
        )

    agent = BoundedGroq(
        GroqAgent(
            AgentSettings(groq_api_key=SecretStr("fixture"), groq_model="openai/gpt-oss-20b"),
            transport=httpx.MockTransport(handle),
        )
    )
    for _ in range(2):
        with pytest.raises(AgentUnavailable):
            agent.interpret(masked="delivery later", stage="open", language="en")
    assert len(calls) == 1
    assert agent.failure == {"status": status, "category": category, "code": code}


@pytest.mark.parametrize("finish,refusal", [("length", None), ("stop", "private")])
def test_groq_rejects_partial_or_refused_predictions(finish, refusal):
    def handle(request):
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": finish,
                        "message": {
                            "content": '{"intent":"prepaid","language":"en"}',
                            "refusal": refusal,
                        },
                    }
                ]
            },
        )

    agent = GroqAgent(
        AgentSettings(groq_api_key=SecretStr("fixture")), transport=httpx.MockTransport(handle)
    )
    with pytest.raises(AgentUnavailable) as failure:
        agent.interpret(masked="upi", stage="open", language="en")
    assert failure.value.code == "incomplete"


@pytest.mark.parametrize(
    "statuses,reason",
    [
        ([429], "quota"),
        ([503, 503], "transient"),
        ([403], "rejected"),
        ([200], "Invalid classification"),
    ],
)
def test_provider_fails_closed(statuses, reason):
    calls = []

    def handle(req):
        calls.append(req)
        return httpx.Response(statuses[len(calls) - 1], json={})

    agent = GeminiAgent(
        AgentSettings(gemini_api_key=SecretStr("fixture")),
        transport=httpx.MockTransport(handle),
        attempts=2,
    )
    with pytest.raises(AgentUnavailable, match=reason):
        agent.interpret(masked="prepaid", stage="open", language="en")
    assert len(calls) == len(statuses)


def test_provider_schema_timeout_and_budget():
    calls = []

    def handle(req):
        calls.append(req)
        if len(calls) == 1:
            raise httpx.ReadTimeout("fixture")
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {
                            "parts": [
                                {"text": json.dumps({"intent": "prepaid", "language": "hinglish"})}
                            ]
                        },
                    }
                ]
            },
        )

    cfg = AgentSettings(gemini_api_key=SecretStr("fixture"), gemini_model="fixture-model")
    agent = GeminiAgent(cfg, transport=httpx.MockTransport(handle), attempts=2)
    result = agent.interpret(masked="pay online _", stage="open", language="hinglish")
    assert result.intent == "prepaid"
    request = calls[-1]
    assert "fixture-model" in str(request.url)
    assert request.extensions["timeout"]["read"] == 8
    assert json.loads(request.content)["generationConfig"]["maxOutputTokens"] == 256
    with pytest.raises(ValueError):
        agent.interpret(masked="secret@example.com", stage="open", language="en")
    assert len(calls) == 2


def test_disabled_provider():
    agent = configured_agent(AgentSettings(agent_provider="disabled"))
    with pytest.raises(AgentUnavailable, match="disabled"):
        agent.interpret(masked="_", stage="open", language="en")


def test_blank_dotenv_key_escalates(tmp_path, monkeypatch):
    monkeypatch.delenv("RELAY_GEMINI_API_KEY", raising=False)
    path = tmp_path / ".env"
    path.write_text("RELAY_GEMINI_API_KEY=\n")
    cfg = AgentSettings(_env_file=path)
    with pytest.raises(AgentUnavailable):
        configured_agent(cfg).interpret(masked="prepaid", stage="open", language="en")
