import httpx
import pytest

from deploy import smoke


@pytest.mark.parametrize("statuses", [[502, 503, 200], [401], [502] * 11])
def test_proxy_readiness_retries_only_temporary_failures(monkeypatch, statuses):
    calls = []

    def handle(request):
        assert request.method == "GET" and request.url.path == "/health/ready"
        calls.append(request.url.path)
        return httpx.Response(statuses[len(calls) - 1])

    monkeypatch.setattr(smoke, "sleep", lambda _: None)
    with httpx.Client(transport=httpx.MockTransport(handle), base_url="http://fixture") as client:
        if statuses[-1] == 200:
            smoke.wait_for_proxy(client)
        else:
            with pytest.raises(SystemExit, match="Proxy readiness failed"):
                smoke.wait_for_proxy(client)
    assert len(calls) == len(statuses)
