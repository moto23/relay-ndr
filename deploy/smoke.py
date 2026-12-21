"""Read-only release checks for the loopback demo or unbound evaluator."""

import argparse
import ssl
from pathlib import Path
from uuid import uuid4

import httpx
from dotenv import dotenv_values


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["demo", "evaluator"])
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

        check("/health/live", 200)
        check("/health/ready", 200)
        check("/openapi.json", 404)
        check("/api/unknown", 404)
        demo = args.mode == "demo"
        check("/api/frontend/identity", 401 if demo else 404)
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
        else:
            check("/", 404)
        # No real credential or adapter. A success response would be a release failure.
        path = "/api/eval/conversations"
        expected = 404 if demo else 503
        check(path, expected, body={"awb": "SYNTHETIC", "tms_api_key": "invalid"})
        check(f"{path}/{uuid4()}/messages", expected, body={"text": "hello"})
    print(f"{args.mode} release checks passed")


if __name__ == "__main__":
    main()
