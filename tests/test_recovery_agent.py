import json

import httpx
import pytest
from pydantic import SecretStr

from relay_ndr.integrations.recovery_agent import (
    AgentSettings,
    AgentUnavailable,
    GeminiAgent,
    configured_agent,
)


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
