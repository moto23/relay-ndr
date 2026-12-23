"""One fixed test recipient. No webhook, redirect, retry or caller-supplied audio."""

import re
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

import httpx
from pydantic import SecretStr


@dataclass(frozen=True)
class Prompt:
    language: str
    text: str


class VoiceProvider(Protocol):
    def send(self, message: UUID, prompt: Prompt) -> str: ...
    def report(self, message: UUID) -> str: ...


class SimulatedVoice:
    def send(self, message: UUID, prompt: Prompt) -> str:
        return "simulated_voice_reminder"

    def report(self, message: UUID) -> str:
        return "simulated_voice_reminder"


class Infobip:
    def __init__(
        self,
        base: str,
        key: SecretStr,
        sender: SecretStr,
        recipient: SecretStr,
        *,
        transport: httpx.BaseTransport | None = None,
    ):
        self.base = base.rstrip("/")
        self.sender = sender.get_secret_value().removeprefix("+")
        self.recipient = recipient.get_secret_value().removeprefix("+")
        self.key = key
        self.transport = transport
        if not (
            re.fullmatch(r"https://(?:[a-z0-9-]+\.)?api\.infobip\.com", self.base)
            and re.fullmatch(r"[!-~]+", key.get_secret_value())
            and re.fullmatch(r"[1-9][0-9]{6,14}", self.sender)
            and re.fullmatch(r"91[6-9][0-9]{9}", self.recipient)
            and self.sender != self.recipient
        ):
            raise ValueError("Invalid trial configuration")

    def send(self, message: UUID, prompt: Prompt) -> str:
        # Only the standard English voice was verified on this trial.
        if prompt.language != "en":
            return "voice_unavailable"
        return self._request(message, prompt)

    def report(self, message: UUID) -> str:
        return self._request(message, None)

    def _request(self, message: UUID, prompt: Prompt | None) -> str:
        try:
            with httpx.Client(
                base_url=self.base,
                follow_redirects=False,
                trust_env=False,
                timeout=5,
                transport=self.transport,
                headers={
                    "Authorization": "App " + self.key.get_secret_value(),
                    "Accept": "application/json",
                },
            ) as client:
                if prompt is None:
                    response = client.get(
                        "/voice/1/reports", params={"messageId": str(message), "limit": 1}
                    )
                else:
                    body = {
                        "from": self.sender,
                        "destinations": [{"to": self.recipient, "messageId": str(message)}],
                        "text": prompt.text,
                        "language": "en",
                        "voice": {"name": "Joanna", "gender": "female"},
                        "ringTimeout": 45,
                        "callTimeout": 60,
                        "validityPeriod": 1,
                    }
                    response = client.post("/tts/3/advanced", json={"messages": [body]})
            if response.status_code != 200:
                if prompt and response.status_code in {400, 401, 403, 429}:
                    return "voice_rejected"
                return "voice_uncertain"
            read = prompt is None
            rows = response.json()["results" if read else "messages"]
            if read and rows == []:
                return "voice_pending"
            if not isinstance(rows, list) or len(rows) != 1:
                return "voice_uncertain"
            item = rows[0]
            if (
                item["messageId"] != str(message)
                or item["to"].removeprefix("+") != self.recipient
                or (read and item["from"].removeprefix("+") != self.sender)
            ):
                return "voice_uncertain"
            status = item["status"]
            group = status["groupName"]
            if group in {"EXPIRED", "REJECTED", "UNDELIVERABLE"}:
                return "voice_failed"
            if group == "PENDING":
                return "voice_pending"
            if read and group == "DELIVERED" and status["name"] == "DELIVERED_TO_HANDSET":
                call, error = item["voiceCall"], item["error"]
                if (
                    error["groupName"] == "OK"
                    and (error["id"], error["name"])
                    in {(10000, "NORMAL_HANGUP"), (5000, "VOICE_ANSWERED")}
                    and call.get("answerTime")
                    and call.get("endTime")
                    and type(call["duration"]) is int
                    and call["duration"] > 0
                ):
                    return "voice_provider_answered"
        except (httpx.HTTPError, ValueError, TypeError, AttributeError, KeyError):
            pass
        return "voice_uncertain"
