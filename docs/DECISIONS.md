# Engineering decisions

## Phase 2 read integration

- A single polling process must own each credential and share one `ReadBudget` across its clients. Every GET attempt consumes the rolling 30/minute budget. Multiple independent processes would need coordination before sharing a key.
- Ingest only the verified pilot identity projection, `ndr_id` and `awb`. A stable, non-secret local source alias scopes event IDs across datasets or tenants. The composite primary key prevents concurrent duplicates. A conflicting AWB rolls back the whole page for investigation.
- Commit validated pages individually. Restart polling at the beginning and replay already committed pages. Durable incremental checkpoints depend on confirmed ordering, continuation lifetime and replay semantics.

## Foundation

| Decision | Rationale and trade-off |
| --- | --- |
| Start with a modular monolith | A single application and database simplify local operation. Package boundaries keep future TMS, messaging and model providers replaceable. |
| Use synchronous SQLAlchemy and psycopg | Health routes run on FastAPI's worker thread pool. A single persistence style keeps transactions and migrations simple. Revisit concurrency once workload and I/O needs are measured. |
| Probe PostgreSQL directly and run migrations separately | A query proves connectivity and credentials. Deployment owns migration ordering and readiness currently does not check migration revision. The empty baseline reserves migration history before defining business entities. |
| Limit development exposure | Compose publishes on loopback, requires a local password and runs the API as a non-root user. Configure production credentials and database transport when production deployment enters scope. |
| Emit generic request errors and constant log events | Avoid retaining exception text, input values and request URLs from the provided launch paths. Future operations logging needs allowlisted context for traceability. |
| Keep model output advisory | Deterministic code will own consent, brand rules, state transitions, confirmation and TMS mutations. Use fixture evidence for workflow scenarios and authoritative TMS docs for wire contracts. |
| Reconcile ambiguous TMS results | Persist write intent and reuse its key under retry. Choose reconciliation using documented read-back and deduplication guarantees. This is a future design pending TMS documentation. |
| Build evaluator endpoints on the shared workflow | This measures actual recovery behavior. Enable evaluation explicitly and complete relevant writes synchronously. The exact wire contract lives in [API contract](API_CONTRACT.md). |
