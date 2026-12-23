# Reviewer and frontend guide

## Reviewing a disputed write

The operator can take over a handoff or a failed write. A disputed verified operation or an escalated write keeps its original ledger reference. The desk can send a localized review reply, with manual shipment changes blocked. STOP still prevents takeover and replies. The hosted reviewer sees synthetic cases only. Evaluator transcripts stay in the evaluator database.

Use the generated [OpenAPI contract](frontend-openapi.json). All routes are under `/api/frontend` and use JSON over the same origin. Proxy that prefix to FastAPI in local development. Use HTTPS outside localhost. All responses carry `Cache-Control: no-store`. Keep role and customer tokens in memory, clear them on logout, and never include them in URLs, logs, telemetry, browser bundles or persistent storage. Render conversation text as plain text.

## Reviewer onboarding

Choose **Explore platform** at `/` for 20 private synthetic cases across three fictional brands. **Sign in** opens the separate operator form at `/login`. **Overview** at `/console` uses source-wide metrics with definitions on focus or hover. A dash means unavailable. The status breakdown covers up to the latest 100 cases. The queue shows up to eight of those, prioritizing attention and open work. In **Cases**, use the brand, reason, language or status filters, or page through ten shipments at a time. Shipment 01 starts open for a prepaid recovery. Shipment 06 shows a confirmed Hindi prepaid change and its simulated verification trail. Open the timeline on shipments 4, 9 and 13 for simulated voice reminders in Hindi, English and Hinglish respectively. These examples never dial a number.

- Expand **Evaluation results** under **Case status** for aggregate replay outcomes. After **Take over case**, choose a message in **Reply to customer**, preview the text, then select **Send reply**. Open customer chat to see it under **Delivery specialist**. Replies never confirm shipment operations.
- Select **Customer chat** at `/chat` and choose a shipment. Alternatively, select **Open customer chat** in the investigation panel, under **Resolve & Log** on mobile. Return with the back arrow to check the timeline. **Simulated deliveries** or **Simulation** identifies the environment. Reviewer verification uses a synthetic carrier.
- First selection issues case-scoped access. Reopening uses the existing in-memory credential. Only the case ID appears in `/chat/:caseId`. Protected operators must confirm replacement before issuing new access in the chooser. Viewers cannot issue access. An unauthenticated direct customer uses the separate case ID and access token form.

| Reviewer entry | Contract |
| --- | --- |
| GET /reviewer | 200 `{"enabled":true}` on a reviewer instance. Use this to display the entry action. |
| POST /reviewer | Send `X-Relay-Review: 1` from the same origin. No body or token required. 201 `{access_token,expires_at}`, where expiry is an absolute timestamp. 404 when disabled, 429 with `Retry-After` on capacity. |
| Browser start or resume | POST with the same review header plus `X-Relay-Browser: start` or `resume`. Start sets `__Host-relay-review` (Secure, HttpOnly, Strict, path /). Resume validates its digest and absolute expiry without admitting another session. The returned `workspace.<id>` is a selector. Send the ID in `X-Relay-Session` with the cookie on operations routes. Browser requests require same-origin Fetch Metadata. |
| DELETE /reviewer | The same selector and cookie revoke the session and its chat access. Success clears the cookie and returns 204. The original admission still counts until cleanup. |
| Non-browser session usage | Without the browser header, send the temporary bearer to existing operations routes. `GET /identity` reports `role:"operator",demo:true` for the private synthetic cases. Case chat still requires its own bearer from `POST /cases/{case_id}/customer-access`. |

Sessions expire after 45 minutes. Admission is capped globally at ten new sessions per minute and 60 active sessions. Each session has 90 mutations. Use fictional addresses only. Reviewer PINs 411001, 110001, 560001 and 600001 are serviceable in the fixture. Try 400999 for an unsupported destination or 411003 for a temporary lookup failure. Invalid input prompts correction. Real serviceability comes from the carrier in evaluator mode. On 401, return to entry. Reopen the same URL with the unexpired cookie to recover a case and its applied filters. Opening a chat again rotates its case credential and uses the session action budget. Another browser needs fresh admission. Sign-out revokes the reviewer cookie. Protected operator and manual chat credentials remain in memory only. An exhausted action budget returns 429 and still permits review of existing results. Concurrent writes can return 409 and should use the same idempotency key on retry. Reviewers should use fictional input only.

For the combined production-like local workflow see [deployment](DEPLOYMENT.md). For Vite development, set `RELAY_FRONTEND_MODE=demo` and `RELAY_FRONTEND_REVIEWER_ENABLED=true` in the ignored environment, start the backend, then run `npm ci` and `npm run dev` in `frontend/`. Set `VITE_API_PROXY_TARGET` if needed.

Actual operations still signs in with its configured bearer. Live mode requires `RELAY_FRONTEND_MODE=live` and one trusted `RELAY_FRONTEND_SOURCE`. Use trusted network access and a production identity gateway for public multi-user operations. Protected token-based synthetic review remains available through the existing private demo overlay. The backend defaults to disabled.

## Operations

| Method and path | Input | Success |
| --- | --- | --- |
| GET /identity | Operations bearer | 200 `{role,demo}`, role is viewer or operator |
| GET /metrics | Operations bearer | 200 `{demo,cases,contacted,resolved,rescued,rescued_pct,mean_resolution_seconds,median_resolution_seconds,timed_cases}` |
| GET /cases | Operations bearer. Exact-match `status`, `reason`, `brand`, `language`; `offset=0`, `limit=25` (1–100). | 200 `{demo,items,total,offset,limit}`. Each item has `id,ndr_id,awb,brand,language,reason,status,opened_at`. |
| GET /cases/{case_id} | Operations bearer; case UUID | 200 case item plus `demo,history,timeline,taken_over_at,allowed_manual_actions,reply_options`. History entries are `{role,text}`; timeline entries are `{key,at,action,state,reason}`. |
| POST /cases/{case_id}/takeover | Operator bearer | 204. Freezes automated replies and reminder scheduling. Customer inbound messages still appear in history. |
| POST /cases/{case_id}/replies | Operator bearer, UUID `Idempotency-Key`, `{text}` selected from current `reply_options` | 204. A human-owned case accepts only its policy-allowed localized previews. New replies after STOP or resolution and conflicting retries return 409. An identical retry adds no turn. History uses role `operator` and the audit records `operator_reply`. |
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
