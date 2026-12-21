# API contract

## Internal write recovery service

`relay_ndr.services.writeback.submit` records a confirmed command for an existing source and NDR event. Reuse the same intent UUID on every caller retry. Supported internal commands are re-attempt with date and slot, address correction by protected reference, prepaid, return-to-origin, and opt-out. Upstream code owns authorization, customer confirmation and business eligibility.

After submission or restart, a worker can call `due_operations(engine)` and then `advance(engine, key, adapter)` for each candidate. Each advance performs at most one adapter call. The adapter receives the source alias, AWB, intent UUID and command. It must distinguish definite non-application from ambiguity, and provide operation-specific read-back evidence. A separate `timeline(engine, source, awb)` query returns ordered operation keys, timestamps, action types, states and reason codes.

These are internal Python interfaces. The remote write routes, payloads, authentication, deduplication lifetime and verification guarantees remain pending authoritative documentation.

## Outbound TMS reads

The pilot kickoff specifies a paginated feed with 50 records per page and 30 requests per minute per key. Seed events contain string `ndr_id` and `awb` fields. The transport accepts a caller-supplied HTTPS base URL, relative GET path, query parameters and secret header configuration. Header authentication is a transport capability. The actual sandbox credential placement and format are pending.

Generic retry policy allows four total attempts for network/timeouts, remote protocol failures, and HTTP 408, 429, 500, 502, 503 or 504. Backoff uses exponential jitter. Valid Retry-After values on 429/503 defer the shared budget. A delay above 30 seconds returns a deferred error to the caller. Authentication failures, redirects and invalid JSON terminate the read.

`ingest_feed` consumes an adapter that returns validated identities and an opaque continuation or end-of-feed. Only the test adapter defines a wire envelope. The official route, request parameters, response envelope, sorting, continuation/end semantics, and error payloads remain unverified. Phase 2 adds no inbound HTTP routes.

## Implemented health endpoints

| Request | Response | Meaning |
| --- | --- | --- |
| `GET /health/live` | `200 {"status":"ok"}` | The API process can respond independently of PostgreSQL. |
| `GET /health/ready` | `200 {"status":"ready"}` | The configured PostgreSQL database accepted `SELECT 1`. |
| `GET /health/ready` | `503 {"status":"unavailable"}` | A database connection or query failed. |

Health responses use `Cache-Control: no-store`. Unexpected request failures use `500 {"detail":"Internal server error"}`. Input validation errors return `422 {"detail":"Invalid request"}`. The API exposes OpenAPI at `/openapi.json` and Swagger UI at `/docs`.

## Reserved evaluator endpoints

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

Phase 1 leaves these routes unregistered. Future implementation must be disabled by default and enabled by an environment-controlled evaluation flag. Both routes must run the real shared recovery workflow and synchronously complete relevant write-backs before returning. Treat `tms_api_key` as a secret and exclude it from prompts, logs, and responses. Evaluator authorization and error mapping are pending.
