"""Loopback release checks. Review mode creates one disposable synthetic session."""

import argparse
import ssl
from pathlib import Path
from time import sleep
from uuid import uuid4

import httpx
from dotenv import dotenv_values


def wait_for_proxy(client: httpx.Client) -> None:
    # A surviving Nginx can briefly cache the previous API address during recreation.
    for attempt in range(11):
        response = client.get("/health/ready")
        if response.status_code == 200:
            return
        if response.status_code not in {502, 503, 504} or attempt == 10:
            raise SystemExit(f"Proxy readiness failed (HTTP {response.status_code})")
        sleep(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["demo", "evaluator", "review"])
    parser.add_argument("env_file", type=Path)
    parser.add_argument("--tls", action="store_true")
    parser.add_argument("--ca", type=Path, help="Trust this local test certificate for TLS")
    args = parser.parse_args()
    env = dotenv_values(args.env_file, interpolate=False)
    tls = args.tls or args.ca is not None
    port = int((env.get("RELAY_TLS_PORT") or 8443) if tls else (env.get("RELAY_HTTP_PORT") or 8080))
    url = f"{'https' if tls else 'http'}://127.0.0.1:{port}"
    context = ssl.create_default_context(cafile=args.ca) if tls else True
    with httpx.Client(base_url=url, verify=context, trust_env=False, timeout=8) as client:

        def check(path: str, status: int, *, token=None, body=None) -> httpx.Response:
            response = client.request(
                "GET" if body is None else "POST",
                path,
                headers={"Authorization": f"Bearer {token}"} if token else {},
                json=body,
            )
            if response.status_code != status or "no-store" not in response.headers.get(
                "Cache-Control", ""
            ):
                raise SystemExit(f"Check failed for {path} (HTTP {response.status_code})")
            return response

        wait_for_proxy(client)
        check("/health/live", 200)
        check("/health/ready", 200)
        check("/openapi.json", 404)
        check("/api/unknown", 404)
        demo = args.mode == "demo"
        review = args.mode == "review"
        check("/api/frontend/identity", 401 if demo or review else 404)
        if demo:
            if 'id="root"' not in check("/chat", 200).text:
                raise SystemExit("SPA unavailable")
            for role in ("viewer", "operator"):
                token = env.get(f"RELAY_FRONTEND_{role.upper()}_TOKEN")
                if role == "operator" and not token:
                    continue
                identity = check("/api/frontend/identity", 200, token=token)
                if identity.json() != {"demo": True, "role": role}:
                    raise SystemExit("Unexpected identity")
                check("/api/frontend/metrics", 200, token=token)
                check("/api/frontend/cases?limit=1", 200, token=token)
        elif review:
            check("/", 200)
            if check("/api/frontend/reviewer", 200).json() != {"enabled": True}:
                raise SystemExit("Reviewer entry is unavailable")
            entry = client.post("/api/frontend/reviewer", headers={"X-Relay-Review": "1"})
            if entry.status_code != 201:
                raise SystemExit(f"Reviewer entry failed (HTTP {entry.status_code})")
            token = entry.json()["access_token"]
            metrics = check("/api/frontend/metrics", 200, token=token).json()
            if metrics["cases"] != 20 or metrics["median_resolution_seconds"] is None:
                raise SystemExit("Expected 20 synthetic cases with timed resolutions")
            check("/api/eval/conversations", 403, token=token)
            check(
                f"/api/eval/conversations/{uuid4()}/messages",
                404,
                token=token,
                body={"text": "fixture"},
            )
        else:
            check("/", 404)
        # Malformed envelopes must be rejected locally before any external request.
        path = "/api/eval/conversations"
        expected = 404 if demo else 422
        check(path, expected, body={})
        check(f"{path}/{uuid4()}/messages", expected, body={})
    print(f"{args.mode} release checks passed")


if __name__ == "__main__":
    main()
