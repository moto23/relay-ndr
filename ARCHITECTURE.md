# RelayNDR architecture

## Single-host deployment

The [release stack](docs/DEPLOYMENT.md) serves the compiled React application from unprivileged Nginx. Browsers use same-origin paths. Nginx publishes only loopback HTTP by default or a configured TLS socket. It routes explicitly allowed paths to one non-root Uvicorn process. The proxy and database use separate private networks. The API joins both, with no external provider route. Only PostgreSQL mounts durable application storage.

PostgreSQL initializes a non-superuser database owner. A separate Alembic job upgrades the public schema after database health succeeds. Compose starts FastAPI only after a successful migration and waits for a real database query before starting the proxy. Demo startup additionally creates and seeds its isolated schema idempotently. Health probes do not prove upstream availability. The host remains a single failure domain.

| Project | Exposed workflow | Isolation |
| --- | --- | --- |
| Demo | SPA, operations and customer API, health | Dedicated volume and synthetic schema, scoped bearer credentials, deterministic classifier, no dispatcher |
| Evaluator | Two evaluator POST paths and health | Separate project and volume, no frontend tokens or demo runtime. Missing live adapter returns 503. Session bindings are process-local. |

## Package boundaries

| Package | Responsibility |
| --- | --- |
| `api` | HTTP validation, response mapping, health routes and error handling |
| `core` | Environment settings and shared safety policies |
| `domain` | Shipment, conversation and brand rules |
| `services` | Workflow transitions, reminder scheduling and reconciliation |
| `integrations` | TMS, messaging and configurable model provider adapters |
| `persistence` | SQLAlchemy engines, durable shipment, conversation and ledger state |

## Recovery flow and remaining integrations

Phase 4 adds a shared conversation service for channel and evaluator callers. PostgreSQL holds contact suppression, ordered private turns, the current proposal and confirmed address references. One masked-turn classifier suggests an intent and language outside the transaction. The service checks the conversation version, applies brand and confirmation rules under a contact lock, then commits the turn and Phase 3 intent together. Evaluator sessions use this same service and wait for ledger verification through a supplied TMS adapter.

Phase 2 implements a transport and paginated ingestion service with one database transaction per page. The seed importer uses the same persistence operation. Revision `0002_ndr_identity` adds source-scoped event identities. The live feed adapter remains pending.

1. Poll the paginated TMS feed within its per-key budget. Persist new events and a durable checkpoint. A webhook can later reduce latency while polling covers missed events.
2. Resolve brand policy, obtain chat eligibility and send outreach. Pass masked context to a configurable model provider for language and outcome extraction. A deterministic workflow validates proposed actions, obtains confirmation and controls outbound messages. STOP and takeover suppress automation.
3. Persist the confirmed intent and a stable idempotency key before attempting a TMS mutation. Reconcile ambiguous responses against verified upstream capabilities and append the result to the shipment timeline.
4. Read the conversation, shipment timeline and metrics from application state in the operations console. Evaluation calls enter the same workflow through a gated API and complete relevant write-backs synchronously.

Keep external calls outside database transactions. Define durable claims and concurrency rules before running multiple workers. Live messaging, production identity, pilot policy and the TMS wire contract remain pending. The production Compose overlays intentionally disable external inference.
