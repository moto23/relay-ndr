# Requirements traceability

| Requirement | Status | Implementation | Verification |
| --- | --- | --- | --- |
| Phase 1 foundation | Implemented | FastAPI, health routes, settings, SQLAlchemy, Alembic baseline, Docker and CI | `tests/`, migration checks and [executed checks](PROGRESS.md) |
| M1 discovery | Delivered with evidence gaps | [Discovery](discovery.md) covers users, process, metrics, scope and risks | Brief, kickoff and representative fixture records reviewed. TMS docs unavailable. |
| M2 TMS integration | Partial, read and write foundations | Phase 2 read transport and ingestion. Phase 3 durable idempotency keys, bounded retries for proven non-application, and read-back after ambiguous writes. Live adapters pending. | HTTP and write-adapter fixtures plus PostgreSQL tests in [progress](PROGRESS.md). |
| M3 controlled chat | Implemented and fixture-tested | Durable multilingual turns, five seed reason openings, validated slot/address/prepaid proposals, explicit confirmation, one unanswered reminder, refusal, abuse and handoff | Synthetic multilingual service and PostgreSQL tests. Live model quality and pilot replay pending. |
| M4 writes and timeline | Foundation verified locally | Operation-specific verification, escalation, transactional shipment timeline. Live TMS evidence mapping and operations UI pending. | PostgreSQL concurrency, partial failure, restart and lost-response tests with a controlled adapter. |
| M5 operations console | Pending | Live filters, conversation history, human takeover, contacted/resolved/rescued percentages and time to resolve | UI and takeover race checks, plus metric assertions on known fixtures |
| M6 safety | Conversation controls implemented | Masked model inputs, controlled replies, source-scoped contact suppression, and ledger opt-out. Private transcripts stay in trusted storage. | Fixture tests for privacy, prohibited promises, STOP and unavailable providers. Live channel enforcement pending. |
| G1 evaluation and cost | Contract documented | 300-conversation harness and cost per rescued shipment pending | Gold replay, metered usage and an auditable cost calculation |
| G2 brand policy | Implemented in shared service | Trusted brand policy snapshots constrain tone, response languages and recovery actions. | PostgreSQL policy, language and refusal scenarios. Client brand matrix pending. |
| Bonus | Pending | Voice calling, pincode serviceability and Hindi/Tamil script handling | Gateway and serviceability checks, native-script evaluation |
| Evaluator HTTP contract | Implemented behind environment flag | Both routes use the shared conversation service and synchronous ledger verification. Authorized shipment resolution and live TMS adapter pending. | HTTP contract, disabled mode, verified and inconclusive write tests with fixtures. |
