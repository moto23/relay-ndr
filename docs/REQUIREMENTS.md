# Requirements traceability

| Requirement | Status | Implementation | Verification |
| --- | --- | --- | --- |
| Phase 1 foundation | Implemented | FastAPI, health routes, settings, SQLAlchemy, Alembic baseline, Docker and CI | `tests/`, migration checks and [executed checks](PROGRESS.md) |
| M1 discovery | Delivered with evidence gaps | [Discovery](discovery.md) covers users, process, metrics, scope and risks | Brief, kickoff and representative fixture records reviewed. TMS docs unavailable. |
| M2 TMS integration | Partial, read and write foundations | Phase 2 read transport and ingestion. Phase 3 durable idempotency keys, bounded retries for proven non-application, and read-back after ambiguous writes. Live adapters pending. | HTTP and write-adapter fixtures plus PostgreSQL tests in [progress](PROGRESS.md). |
| M3 controlled chat | Pending | English, Hindi, Hinglish and Tamil. Structured slot, address, pincode, landmark and prepaid intents. Confirmation, one unanswered reminder, refusal and abuse transitions. | State transition tests and gold conversation replay |
| M4 writes and timeline | Foundation verified locally | Operation-specific verification, escalation, transactional shipment timeline. Live TMS evidence mapping and operations UI pending. | PostgreSQL concurrency, partial failure, restart and lost-response tests with a controlled adapter. |
| M5 operations console | Pending | Live filters, conversation history, human takeover, contacted/resolved/rescued percentages and time to resolve | UI and takeover race checks, plus metric assertions on known fixtures |
| M6 safety | Foundation only | Generic errors and allowlisted request error events. Prompt/log masking, STOP enforcement and promise policy pending. | Phase 1 error redaction tests. Future PII, opt-out and prompt policy tests. |
| G1 evaluation and cost | Contract documented | 300-conversation harness and cost per rescued shipment pending | Gold replay, metered usage and an auditable cost calculation |
| G2 brand policy | Pending | Per-brand tone, languages and allowed actions | Brand policy isolation and scenario tests |
| Bonus | Pending | Voice calling, pincode serviceability and Hindi/Tamil script handling | Gateway and serviceability checks, native-script evaluation |
| Evaluator HTTP contract | Documented | [Exact routes and payloads](API_CONTRACT.md) | Future disabled-mode, schema and synchronous write-back tests |
