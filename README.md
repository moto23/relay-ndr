# RelayNDR

RelayNDR is a multilingual delivery recovery application for India AI Open Round 2. The React console and customer chat use FastAPI, PostgreSQL and a controlled command ledger. The **synthetic reviewer demo** has been tested on a local single-host stack. The gated evaluator is bound to the official Dellivery sandbox. See [sandbox setup](docs/DEPLOYMENT.md#evaluator-and-provider-gates). See [requirements](docs/REQUIREMENTS.md) and [executed checks](docs/PROGRESS.md).

## Single-host release

Follow [the deployment runbook](docs/DEPLOYMENT.md) for isolated demo and evaluator Compose projects, private credentials, HTTPS, release checks and recovery. Use `compose.production.yaml` with exactly one mode overlay. Both configurations disable paid inference and expose only the reverse proxy. The evaluator uses the tenant credential supplied with each conversation.

## Develop with Docker Compose

Phase 2 adds a local pilot seed importer and a fixture-tested TMS read transport. With the database migrated and the backend installed on the host, run `python -m relay_ndr.services.import_seed inputs/ndr_events.jsonl --source pilot-v1`. Reuse the same non-secret source alias on replay. Only event and shipment IDs are stored. See the [TMS contract](docs/API_CONTRACT.md) for live polling.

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

See [discovery](docs/discovery.md), [architecture](ARCHITECTURE.md), and the [API contract](docs/API_CONTRACT.md) for the planned recovery workflow and evaluator routes.

## Controlled conversations

After `alembic upgrade head`, import `ConversationService` from `relay_ndr.services.conversations`. Supply the engine, pilot-approved reminder and handoff delays, and an optional trusted pincode serviceability lookup. Unknown serviceability routes a confirmed address correction to the desk. Opening requires a `BrandPolicy` with a brand identifier, warm or formal tone, an ordered language list and an action allowlist. The service snapshots that policy per conversation. The [API contract](docs/API_CONTRACT.md) describes the service and gated evaluator routes.

The optional primary provider is Gemini Flash-Lite. The example disables inference. Obtain approval before any billable call. Configure `RELAY_AGENT_PROVIDER=gemini`, `RELAY_GEMINI_MODEL=gemini-3.1-flash-lite`, and `RELAY_GEMINI_API_KEY` in the ignored local `.env` or a deployment secret manager. Use an unbilled project for free-tier-only operation. The adapter defaults to one attempt and 256 output tokens. `RELAY_AGENT_PROVIDER=disabled` or an absent key routes model-dependent turns to the desk. Synthetic demo turns use a deterministic classifier. The demo has no remote dispatcher.

Run the offline evaluation with `python -m evals.replay` from the repository root. See [evaluation](docs/EVALUATION.md) for pilot input support, metrics, Groq fallback configuration and the live Gemini smoke result.
