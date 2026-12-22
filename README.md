# RelayNDR

RelayNDR is a multilingual delivery recovery application for India AI Open Round 2. The React console and customer chat use FastAPI, PostgreSQL and a controlled command ledger. The synthetic reviewer and separate Dellivery evaluator have been exercised on a local single-host stack.

For a reviewer-enabled instance, choose **Explore platform**, then **Customer chat** and a shipment. **Voice assistance** adds an editable draft. Send it manually. The browser may forward audio to a speech provider. Playback uses an installed local voice. Outbound calls and external messaging are pending. [Reviewer onboarding](docs/FRONTEND_HANDOFF.md#reviewer-onboarding)

See [feature status](docs/REQUIREMENTS.md), [evaluation evidence](docs/EVALUATION.md), [AI assistance](docs/AI_USAGE.md) and [release checks](docs/PROGRESS.md). Both hosted CI jobs passed on `bd31ccf`. The [local release verification](docs/PROGRESS.md#final-local-release-verification) used the deterministic evaluator with external inference off. Public deployment is pending.

## Single-host release

Follow [the deployment runbook](docs/DEPLOYMENT.md) for credentials, HTTPS, release checks and recovery. Use `compose.production.yaml` with exactly one mode overlay. Review combines isolated synthetic and evaluator services behind one proxy. Demo, evaluator and private automation can also run separately. Inference defaults to disabled. The evaluator uses the tenant credential supplied with each conversation.

## Develop with Docker Compose

For optional offline ingestion, with the database migrated and the backend installed on the host, run `python -m relay_ndr.services.import_seed inputs/ndr_events.jsonl --source pilot-v1`. Reuse the same non-secret source alias on replay. Only event and shipment IDs are stored. See the [TMS contract](docs/API_CONTRACT.md) for live polling.

Use Python 3.12 for host development and Docker with Compose for local PostgreSQL. Copy `.env.example` to `.env` and set `RELAY_DB_PASSWORD` to a nonempty, local-only value. Keep private pilot materials under the ignored `inputs/` directory if you obtain a copy.

```sh
docker compose up -d --build --wait
docker compose exec api alembic upgrade head
curl -fsS http://127.0.0.1:8000/health/live
curl -fsS http://127.0.0.1:8000/health/ready
```

Compose binds the API and database to loopback. Set `RELAY_API_PORT` or `RELAY_DB_PORT` in `.env` if a local port is occupied. `docker compose down` stops the stack and retains local PostgreSQL data.

For the local React application use the [demo login instructions](docs/FRONTEND_HANDOFF.md#local-synthetic-test-login) and recreate the API after setting tokens. In `frontend/` run `npm ci`, then `npm run dev`. Verify with `npm run lint`, `npm run typecheck` and `npm run build`. Never include private credentials in frontend env files.

## Develop and test on the host

Create and activate a virtual environment with Python 3.12. On Windows use `py -3.12 -m venv .venv` and `.\.venv\Scripts\Activate.ps1`. If the launcher cannot find 3.12, invoke its `python.exe` directly. On Unix use `python3.12 -m venv .venv` and `source .venv/bin/activate`.

```sh
python -m pip install -e '.[dev]'
ruff check .
ruff format --check .
pytest -q
```

The default test run skips PostgreSQL integration cases. To include them, start the development database with `docker compose up -d --wait db`, then set `RELAY_TEST_POSTGRES=true` in the shell (`$env:RELAY_TEST_POSTGRES = 'true'` in PowerShell). Run `alembic upgrade head`, `alembic check`, and `pytest -q`. To run the API on the host use `uvicorn relay_ndr.main:app --no-access-log`.

See [discovery](docs/discovery.md), [architecture](ARCHITECTURE.md), and the [API contract](docs/API_CONTRACT.md) for recovery behavior and evaluator routes.

## Controlled conversations

After `alembic upgrade head`, import `ConversationService` from `relay_ndr.services.conversations`. Supply the engine, pilot-approved reminder and handoff delays, and an optional trusted pincode serviceability lookup. Unknown serviceability routes a confirmed address correction to the desk. Opening requires a `BrandPolicy` with a brand identifier, warm or formal tone, an ordered language list and an action allowlist. The service snapshots that policy per conversation. The [API contract](docs/API_CONTRACT.md) describes the service and gated evaluator routes.

Reviewer sessions use a deterministic classifier. Evaluator inference requires dedicated Groq approval and a separate opt-in for pinned OpenRouter fallback. General agent credentials do not enable evaluator calls. Configure trusted brand policies, provider ceilings and the private automation boundary using the [deployment runbook](docs/DEPLOYMENT.md#evaluator-and-provider-gates).

Run `python -m evals.replay` and `python -m evals.replay evals/adversarial.jsonl` against disposable PostgreSQL. The [evaluation guide](docs/EVALUATION.md) covers the supplied archive and separates offline, fixture and prior live evidence.
