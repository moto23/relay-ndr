# RelayNDR

RelayNDR is a backend foundation for the India AI Open Round 2 Dellivery NDR Rescue pilot. Phase 1 ships a FastAPI service, PostgreSQL and Alembic setup, health checks, and a lint/test workflow. See [requirements](docs/REQUIREMENTS.md) for milestone status and [progress](docs/PROGRESS.md) for executed checks.

## Run with Docker Compose

Phase 2 adds a local pilot seed importer and a fixture-tested TMS read transport. With the database migrated and the backend installed on the host, run `python -m relay_ndr.services.import_seed inputs/ndr_events.jsonl --source pilot-v1`. Reuse the same non-secret source alias on replay. Only event and shipment IDs are stored. Live polling awaits the [TMS contract](docs/API_CONTRACT.md).

Use Python 3.12 for host development and Docker with Compose for local PostgreSQL. Copy `.env.example` to `.env` and set `RELAY_DB_PASSWORD` to a nonempty, local-only value. Keep private pilot materials under the ignored `inputs/` directory if you obtain a copy.

```sh
docker compose up -d --build --wait
docker compose exec api alembic upgrade head
curl -fsS http://127.0.0.1:8000/health/live
curl -fsS http://127.0.0.1:8000/health/ready
```

Compose binds the API and database to loopback. Set `RELAY_API_PORT` or `RELAY_DB_PORT` in `.env` if a local port is occupied. `docker compose down` stops the stack and retains local PostgreSQL data.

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
