# API contract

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
