# API contract

## Frontend API

See [reviewer and frontend guide](FRONTEND_HANDOFF.md) and the generated [OpenAPI contract](frontend-openapi.json). This API uses distinct operations and shipment-scoped customer bearer credentials. It exposes no evaluator keys. On the hosted review stack the proxy sends the frontend prefix to the reviewer API and the two exact evaluator routes to the separate evaluator API. A direct reviewer availability GET on the evaluator returns 200 with `enabled` false. A reviewer start with the required header there returns 404.

## Internal write recovery service

`relay_ndr.services.writeback.submit` records a confirmed command for an existing source and NDR event. Reuse the same intent UUID on every caller retry. Supported internal commands are re-attempt with date and slot, address correction by protected reference, prepaid, return-to-origin, and opt-out. Upstream code owns authorization, customer confirmation and business eligibility.

After submission or restart, a worker can call `due_operations(engine)` and then `advance(engine, key, adapter)` for each candidate. Each advance performs at most one adapter call. The adapter receives the source alias, AWB, intent UUID and command. It must distinguish definite non-application from ambiguity, and provide operation-specific read-back evidence. A separate `timeline(engine, source, awb)` query returns ordered operation keys, timestamps, action types, states and reason codes.

## Official Dellivery TMS v1

[Sandbox documentation](https://d2fx6o52qv8n2b.cloudfront.net/) and the supplied v1.1 pack define the routes below. Field projections and verification conditions reflect the isolated tenant checks. The host is fixed in `relay_ndr/integrations/dellivery.py` so inbound requests cannot redirect credentials. Tenant registration is a one-time administrative `POST /v1/sandbox/tenants` with `name`, returning `tenant_id`, `api_key` and `ndr_events`. Reuse the existing tenant. Authenticated requests use `Authorization: Bearer <key>`.

| GET route | Contract used |
| --- | --- |
| `/v1/ndr?status=open&page=1&per_page=50` | Status open or closed. Page numbering starts at one. Envelope has data, page, per_page, total and next_page (null at end). Consume live ndr_id, awb, brand, reason_code, attempted_at and customer.phone/preferred_language. Validate the offset-aware attempt time. Persist only source, ndr_id and awb in the feed table. |
| `/v1/ndr?awb=...` | Require exactly one matching event. A missing AWB returned 200 and empty data. Never infer live IDs from seed rows. |
| `/v1/shipments/{awb}` | Check awb, status, payment_mode, address, next_attempt, opted_out and timeline events. The observed timeline carries at, event and detail. |
| `/v1/pincodes/{pincode}` | Require matching pincode and both valid and serviceable true. Check at confirmation and before dispatch. |

All writes use `POST /v1/shipments/{awb}/{action}` with the ledger UUID as `Idempotency-Key`. Observed 200 acknowledgements contain awb, status, next_attempt, address, payment_mode, payment_link and opted_out. Verification requires a fresh GET including the corresponding timeline event.

| Action | Body | Required read-back |
| --- | --- | --- |
| reattempt | date (ISO), slot, note | REATTEMPT_SCHEDULED status and event, exact next_attempt date and slot. Today through +3 days IST inclusive, excluding Sunday. Morning, afternoon or evening in lowercase. |
| address | line1, landmark, city, pincode | ADDRESS_UPDATED plus all four values. Keep the shipment city and use the protected confirmed address snapshot. |
| payment-mode | mode = prepaid | PREPAID_PENDING and PAYMENT_LINK_SENT. Payment settlement is outside this evidence. |
| rto | reason | RTO_CONFIRMED status and event |
| opt-out | empty object | opted_out true and CUSTOMER_OPTED_OUT. Suppress local replies immediately. |

Use one worker per key. A shared rolling 30 starts per minute includes reads, writes and retries in the process. Connect timeout is 3 s, other HTTP phases 10 s. GET retries transient failures up to four attempts with exponential jitter. HTTP 429 and 503 honor Retry-After. Interactive reads have an 11 s overall limit and POST has a 15 s limit. A natural 500 returned an error object with code and message. Upstream text stays private. A 429 or preflight failure before sending allows bounded ledger retry. Lost responses and POST 5xx trigger reconciliation. The supplied sandbox instructions permit retrying 5xx and the kickoff specifies keyed deduplication. Only an explicit HTTP 500 followed directly by clean, unchanged read-back can qualify for a same-key replay. A matching session-local fingerprint, eligible state, unchanged payload and another fresh preflight are required. Recheck authorization after waiting for a permit. The window is 12 seconds with 2 and 4 second backoffs and a maximum of three dispatch claims. An unchanged GET does not establish non-application. Conflicting evidence escalates. Unavailable reads consume the check budget. A later rejection cannot erase the uncertainty of an earlier 500. The observed deduplication result covers immediate reuse. Retention, simultaneous writes by external clients and pagination consistency during mutation remain unspecified.

## Implemented health endpoints

| Request | Response | Meaning |
| --- | --- | --- |
| `GET /health/live` | `200 {"status":"ok"}` | The API process can respond independently of PostgreSQL. |
| `GET /health/ready` | `200 {"status":"ready"}` | The configured PostgreSQL database accepted `SELECT 1`. |
| `GET /health/ready` | `503 {"status":"unavailable"}` | A database connection or query failed. |

Health responses use `Cache-Control: no-store`. Unexpected request failures use `500 {"detail":"Internal server error"}`. Input validation errors return `422 {"detail":"Invalid request"}`. The API exposes OpenAPI at `/openapi.json` and Swagger UI at `/docs`.

## Evaluator endpoints

`POST /api/eval/conversations`

Request

```json
{"awb":"...","tms_api_key":"..."}
```

Response

```json
{"conversation_id":"...","messages":[{"text":"..."}]}
```

`POST /api/eval/conversations/{id}/messages`

Request

```json
{"text":"..."}
```

Response

```json
{"messages":[{"text":"..."}]}
```

Set `RELAY_EVAL_ENABLED=true` before constructing the app to register the routes. With the flag off they return 404. Enabled routes construct a sandbox runtime during lifespan. Demo always hides both routes. Each opening uses only the submitted key. The key fingerprint scopes the source and a keyed digest maps phone to an opaque contact. The session retains the writer and serviceability lookup in memory. An absent shipment yields 404, an opted-out or ineligible shipment 409, and an unavailable upstream 503. The current pilot default is warm tone, four languages, English for missing preference and the four recovery actions subject to domain checks. Prepaid requires COD_NOT_READY and COD. Explicit selections can proceed locally. The trusted TMS brand can select a deployment policy for new conversations. Ambiguous turns can use explicitly enabled masked Groq inference and separately authorized pinned OpenRouter fallback under the [provider gates](DEPLOYMENT.md#optional-evaluator-failover). Unavailable inference follows local clarification and escalation rules. Restrict evaluator access at deployment.

Opening returns an opaque, process-local session capability valid for one hour. Session bindings are memory-only. A process restart requires reopening. Message POST accepts an optional UUID `Idempotency-Key` header for retries. A successful confirmed write response requires operation-specific ledger verification. Rejected or escalated writes return 409 and unverified work past the synchronous wait returns 503. A new follow-up on a rejected or escalated write can return a localized review acknowledgement. A dispute after verification transfers to review without issuing a second command. The customer's local STOP suppression takes effect immediately.

Reopening the same eligible tenant, event and contact returns a fresh capability. Only an open, unanswered chat without suppression, takeover or an operation can replay its stored opening. A recorded reminder does not reset the timer or replace the opening. Replaying the HTTP response creates no new chat turn or customer outreach.

When a previous write blocks carrier opt-out, the message endpoint returns 503 while reconciliation is pending. The local contact stays silent. An eligible retry can verify the earlier write, then submit and verify the stable opt-out operation. If the third read-back is unavailable, a suppressed contact can use two additional read-only checks. The original command keeps its identity and shipment lock. Inconclusive evidence without remaining checks and exhaustion of the outage allowance require manual review. A completed opt-out returns an empty message list. A fresh eligibility check may reject reopening a closed shipment.

## Shared conversation service

`ConversationService.start` consumes a stable source, existing NDR event ID, opaque customer UUID, failure reason, preferred language and validated brand policy. Reuse the source/customer mapping across shipments for opt-out enforcement. `receive` accepts a stable delivery UUID and customer text. Identical delivery retries reuse the recorded response. Conflicting reuse is rejected. Channel adapters must deduplicate delivery and check suppression before transmitting. `history` returns private chronological turns to trusted callers only. Customer proposals expire after 30 minutes, independently of reviewer and evaluator session lifetimes. A correction requires fresh consent. A new delivery UUID cannot tell the server which earlier summary the sender saw.

A grounded correction during a pending write routes the case to the desk. The ledger can reject queued work or a retry after definitive non-application. A possibly applied write retains its ledger entry and reconciles by read-back. A handoff response describes the pending work and offers no completion claim. The desk can take over after the earlier operation verifies or is rejected.

The caller sets both reminder and handoff delays. Poll `due()` and call `tick(id)` to record at most one reminder, then hand off if silence continues. Use `retry_optout(id)` for an opt-out blocked by an existing operation. `verified_update(id)` emits a success notice only after the Phase 3 ledger verifies the change. The evaluator and opt-in operations scheduler record due reminders and handoffs in PostgreSQL. The evaluator POST contracts provide request-driven replies. External message delivery remains pending.
