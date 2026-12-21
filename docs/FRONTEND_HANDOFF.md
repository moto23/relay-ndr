# Antigravity frontend handoff

Use the generated [OpenAPI contract](frontend-openapi.json). All routes are under `/api/frontend` and use JSON over the same origin. Proxy that prefix to FastAPI in local development. Use HTTPS outside localhost. All responses carry `Cache-Control: no-store`. Keep role and customer tokens in memory, clear them on logout, and never include them in URLs, logs, telemetry, browser bundles or persistent storage. Render conversation text as plain text.

## Local synthetic test login

Set `RELAY_FRONTEND_MODE=demo` and `RELAY_FRONTEND_OPERATOR_TOKEN` in the ignored local `.env`. Generate a random 32-byte token with a password manager and paste it into the operator sign-in form at runtime. For read-only testing use a separate random `RELAY_FRONTEND_VIEWER_TOKEN`. Each configured token must have at least 32 characters. Restart the API after changing settings. There is no password exchange endpoint. The sign-in form validates the supplied bearer token with `GET /identity`. Run migrations for normal deployments. Demo creates a separate PostgreSQL schema and seeds three fake cases. It uses a deterministic local classifier, has no TMS dispatcher, and disables evaluator routes. Demo writes stay queued. Show a persistent **Synthetic demo** label anywhere `demo=true`.


### Reviewer onboarding

Provision a dedicated synthetic instance and generate separate viewer and operator tokens. Send reviewers the base URL and the least-privileged demo token through an approved private channel. A reviewer can enter the viewer token at `/login` and inspect the dashboard, queue and workspace. Provide the operator token to reviewers who need takeover, manual queueing and customer chat access. In the workspace, issue a customer token, then open the linked chat or transfer the case UUID and shipment-scoped token privately to a separate browser session. Sign-in and chat operate without any model-provider or TMS credential.

For a local run, use the backend Compose commands in the README and run `npm ci` then `npm run dev` from `frontend/`. To verify a production build locally, run `npm run build` and `npm run preview`. Set `VITE_API_PROXY_TARGET` if the API uses a nondefault port. A deployment must serve the built assets with SPA fallback and proxy `/api/frontend/*` to FastAPI on the same HTTPS origin. Reviewers reload or switch devices by signing in again because browser credentials are memory-only. Rotate demo bearer tokens after the review and use a separate synthetic instance for repeatable destructive walkthroughs. Evaluator API routes are disabled in demo mode.

Live mode requires `RELAY_FRONTEND_MODE=live` and a single trusted `RELAY_FRONTEND_SOURCE`. Operations tokens are scoped to that source. Deploy behind trusted network access and use a production identity gateway before public multi-user use. The backend default is `disabled`. Chat entry assumes a trusted channel or operator has delivered the customer token to the correct recipient.

## Operations

| Method and path | Input | Success |
| --- | --- | --- |
| GET /identity | Operations bearer | 200 `{role,demo}`, role is viewer or operator |
| GET /metrics | Operations bearer | 200 `{demo,cases,contacted,resolved,rescued,rescued_pct,mean_resolution_seconds,timed_cases}` |
| GET /cases | Operations bearer. Exact-match `status`, `reason`, `brand`, `language`; `offset=0`, `limit=25` (1–100). | 200 `{demo,items,total,offset,limit}`. Each item has `id,ndr_id,awb,brand,language,reason,status,opened_at`. |
| GET /cases/{case_id} | Operations bearer; case UUID | 200 case item plus `demo,history,timeline,taken_over_at,allowed_manual_actions`. History entries are `{role,text}`; timeline entries are `{key,at,action,state,reason}`. |
| POST /cases/{case_id}/takeover | Operator bearer | 204. Freezes automated replies and reminder scheduling. Customer inbound messages still appear in history. |
| POST /cases/{case_id}/resolve | Operator bearer, UUID `Idempotency-Key`, `{customer_confirmed:true,command:{kind:...}}` | 202 `{operation_id,state}`. This queues a ledger operation; poll the case for verification. |
| POST /cases/{case_id}/customer-access | Operator bearer | 201 `{access_token}`. Issuance rotates this case’s existing customer token. Deliver it through a trusted channel. |

Manual actions require takeover and explicit operator attestation of customer confirmation. Allowed commands are `{kind:"reattempt",day:"YYYY-MM-DD",slot:"morning"|"afternoon"|"evening"}`, `{kind:"prepaid"}` or `{kind:"return_to_origin"}`. Use `allowed_manual_actions` to populate controls. Address changes still use the validated chat workflow. Never mark a queued change complete locally.

The list and metrics cover conversation-backed cases from the configured source. The contacted count proxies contact with an inbound customer turn. Resolved means a verified ledger operation. Rescued counts verified re-attempt, address correction or prepaid as an operational proxy and divides by all cases. Mean time measures opening to first verified ledger operation; earlier rows with unknown opening time are excluded and `timed_cases` gives the sample size. Render null metrics as unavailable, and label rescue as a proxy for final delivery.

## Customer chat

| Method and path | Input | Success |
| --- | --- | --- |
| GET /chat/{case_id} | Shipment-scoped customer bearer | 200 `{demo,id,status,history}` |
| POST /chat/{case_id}/messages | Same bearer, UUID `Idempotency-Key`, `{text}` (1–2000 characters) | 200 `{status,messages}`, with assistant replies as strings |

Keep the UUID stable when retrying the same message or resolution. Use a new UUID for a new intent. Never pass an evaluator or provider key to the UI. After STOP, replies are suppressed. A human-owned conversation may accept a message without returning a reply. Verified status comes from the ledger.

## Components and UI states

- **Sign-in:** check identity and show an inline error on 401. Viewer can browse but cannot trigger operator actions.
- **Dashboard:** metric cards, skeleton while loading, empty state, retry action. List filters reset offset. Distinguish zero cases and unavailable metrics.
- **Case details:** refresh status, transcript and chronological audit timeline independently of navigation. Show action controls only for eligible operators. Disable duplicate submission while pending and poll for queued writes.
- **Chat:** show private history, pending delivery state, explicit retry, and disable sending after STOP. Show a handoff banner for `handoff`, `provider_unavailable`, or `human`.
- **Errors:** display generic messages from `{detail}` as plain text. 401 means operations authentication required, 403 means insufficient role, 404 means hidden/missing case or expired-by-rotation token, 409 means refresh before retrying or action unavailable, 422 means invalid input, and 503 means the API is disabled or unavailable. `escalated` or `rejected` ledger status requires review. Polling is sufficient; no push transport is exposed.
