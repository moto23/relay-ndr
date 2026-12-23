"""Exercise a synthetic review origin. Never accept or submit a carrier key."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from statistics import median
from time import perf_counter, sleep
from uuid import uuid4

import httpx

FRONT = "/api/frontend"
EVAL = "/api/eval/conversations"


def require(ok: bool, check: str) -> None:
    if not ok:
        raise SystemExit(f"Failed check: {check}")


def exercise(client: httpx.Client, load: bool) -> None:
    def request(method, path, code=200, headers=None, **kwargs):
        result = client.request(method, path, headers=headers, **kwargs)
        require(result.status_code == code, f"{method} expected {code}, got {result.status_code}")
        require("no-store" in result.headers.get("cache-control", ""), "cache policy")
        if code in (200, 201):
            return result.json()

    require(request("GET", "/health/ready") == {"status": "ready"}, "readiness")
    request("GET", "/openapi.json", 404)
    request("GET", FRONT + "/identity", 401)
    request("GET", EVAL, 403)
    request("POST", EVAL, 422, json={})
    path = f"{EVAL}/{uuid4()}/messages"
    request("POST", path, 422, json={})
    request("POST", path, 404, json={"text": "fixture"})

    def bearer(data):
        return {"Authorization": "Bearer " + data["access_token"]}

    def session():
        start = perf_counter()
        auth = bearer(request("POST", FRONT + "/reviewer", 201, {"X-Relay-Review": "1"}))
        print(f"Session admission {(perf_counter() - start) * 1000:.0f} ms")
        identity = request("GET", FRONT + "/identity", headers=auth)
        require(identity == {"demo": True, "role": "operator"}, "synthetic identity")
        cases = request("GET", FRONT + "/cases", headers=auth)
        require(cases["demo"] and len(cases["items"]) == 20, "sample size")
        return auth, {item["awb"]: item["id"] for item in cases["items"]}

    owner, items = session()
    other, second = session()
    require(len(items) == 20 and set(items.values()).isdisjoint(second.values()), "isolation")
    for number, language in [(4, "hi"), (9, "en"), (13, "hinglish")]:
        path = FRONT + "/cases/" + items[f"SYNTHETIC-{number}"]
        events = request("GET", path, headers=owner)["timeline"]
        simulated = [e for e in events if e["state"] == "simulated_voice_reminder"]
        require(
            len(simulated) == 1
            and simulated[0]["reason"].startswith(language + ":")
            and simulated[0]["action"] == "automation"
            and not any(e["state"].startswith("voice_") for e in events),
            "localized simulated reminder only",
        )
        request("GET", path, 404, other)
    print("Three scoped simulated voice reminders passed")
    case = FRONT + "/cases/" + items["SYNTHETIC-1"]
    request("GET", case, 404, other)
    request("POST", case + "/customer-access", 404, other)

    for number, text, script in [
        (18, "आज सुबह", "hi"),
        (8, "இன்று மாலை", "ta"),
        (19, "aaj subah", "hinglish"),
        (1, "pay online", "en"),
    ]:
        ident = items[f"SYNTHETIC-{number}"]
        case, chat = FRONT + "/cases/" + ident, FRONT + "/chat/" + ident
        detail = request("GET", case, headers=owner)
        require(detail["language"] == script, "language")
        customer = bearer(request("POST", case + "/customer-access", 201, owner))
        request("GET", chat, 404, owner)
        key = customer | {"Idempotency-Key": str(uuid4())}
        first = request("POST", chat + "/messages", headers=key, json={"text": text})
        require(bool(first["messages"]), "assistant response")
        if script in ("hi", "ta"):
            start = 0x900 if script == "hi" else 0xB80
            require(any(start <= ord(c) < start + 128 for c in first["messages"][0]), script)
        again = request("POST", chat + "/messages", headers=key, json={"text": text})
        require(first == again, "identical delivery")
        request("POST", chat + "/messages", 409, key, json={"text": "different"})
        history = request("GET", chat, headers=customer)["history"]
        require(len(history) == len(detail["history"]) + 2, "one turn")
        if number == 1:
            request("POST", case + "/takeover", 204, owner)
            for message, status in [("Please help", "human"), ("STOP", "stopped")]:
                headers = customer | {"Idempotency-Key": str(uuid4())}
                result = request(
                    "POST", chat + "/messages", headers=headers, json={"text": message}
                )
                require(result == {"status": status, "messages": []}, "takeover and STOP")
            require(not request("GET", case, headers=owner)["reply_options"], "suppression")
    print("Gates, isolation, four languages, duplicate/conflicting turns, takeover and STOP passed")
    if load:

        def read(path):
            start = perf_counter()
            request("GET", FRONT + path, headers=owner)
            return (perf_counter() - start) * 1000

        results = {"/metrics": [], "/cases": []}
        with ThreadPoolExecutor(max_workers=4) as pool:
            for _ in range(10):
                paths = list(results) * 2
                for path, elapsed in zip(paths, pool.map(read, paths), strict=True):
                    results[path].append(elapsed)
                sleep(0.5)
        for path, samples in results.items():
            p95 = sorted(samples)[ceil(0.95 * len(samples)) - 1]
            print(f"{path} n={len(samples)} p50={median(samples):.1f} p95={p95:.1f} ms")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--load", action="store_true")
    args = parser.parse_args()
    url = httpx.URL(args.origin)
    if (url.scheme != "https" and url.host != "127.0.0.1") or url.userinfo or url.raw_path != b"/":
        parser.error("Use an HTTPS origin or loopback without a path or credentials")
    with httpx.Client(base_url=url, trust_env=False, timeout=12) as client:
        exercise(client, args.load)
