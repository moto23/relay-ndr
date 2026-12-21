# RelayNDR architecture

Phase 1 runs one FastAPI application and one PostgreSQL database. The API lifespan creates and disposes the SQLAlchemy engine. Liveness is process-only. Readiness performs `SELECT 1` against the configured PostgreSQL database. Alembic runs separately from application startup and currently tracks only the baseline revision. See [decisions](docs/DECISIONS.md) for rationale and trade-offs.

## Package boundaries

| Package | Responsibility |
| --- | --- |
| `api` | HTTP validation, response mapping, health routes and error handling |
| `core` | Environment settings and shared safety policies |
| `domain` | Shipment, conversation and brand rules |
| `services` | Workflow transitions, reminder scheduling and reconciliation |
| `integrations` | TMS, messaging and configurable model provider adapters |
| `persistence` | SQLAlchemy infrastructure and future transaction and repository boundaries |

## Planned recovery flow

Phase 4 adds a shared conversation service for channel and evaluator callers. PostgreSQL holds contact suppression, ordered private turns, the current proposal and confirmed address references. One masked-turn classifier suggests an intent and language outside the transaction. The service checks the conversation version, applies brand and confirmation rules under a contact lock, then commits the turn and Phase 3 intent together. Evaluator sessions use this same service and wait for ledger verification through a supplied TMS adapter.

Phase 2 implements a transport and paginated ingestion service with one database transaction per page. The seed importer uses the same persistence operation. Revision `0002_ndr_identity` adds source-scoped event identities. The live feed adapter remains pending.

1. Poll the paginated TMS feed within its per-key budget. Persist new events and a durable checkpoint. A webhook can later reduce latency while polling covers missed events.
2. Resolve brand policy, obtain chat eligibility and send outreach. Pass masked context to a configurable model provider for language and outcome extraction. A deterministic workflow validates proposed actions, obtains confirmation and controls outbound messages. STOP and takeover suppress automation.
3. Persist the confirmed intent and a stable idempotency key before attempting a TMS mutation. Reconcile ambiguous responses against verified upstream capabilities and append the result to the shipment timeline.
4. Read the conversation, shipment timeline and metrics from application state in the operations console. Evaluation calls enter the same workflow through a gated API and complete relevant write-backs synchronously.

Keep external calls outside database transactions. Define durable claims and concurrency rules before running multiple workers. Model provider, messaging channel, authentication, TMS wire details and business schemas are pending discovery.
