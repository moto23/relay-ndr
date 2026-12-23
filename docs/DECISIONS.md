# Engineering decisions

## Reliability review after 6ba452e

The sandbox instructions say to retry 5xx. The kickoff requires keyed deduplication and the previous sandbox reattempt probe recorded one event after two same-key submissions. Retention is unknown. Restrict replay to an explicit 500, the original adapter and key, matching fresh evidence and a short deadline. Never cancel a possibly applied write as unsent. The existing ledger retains ambiguous operations and fences manual resolution while the operator can acknowledge a dispute. An accepted booking has no documented amendment route.

Preserve the per-key rolling limit and interactive timeout. Preserve unanswered opening replay, reminder history and database separation. The brief asks for desk visibility. The public reviewer cannot inspect evaluator traffic, which remains a demonstration limitation. No public cross-tenant access or extra evaluator endpoint is justified.

## Context rules for the local release candidate

Resolve relative timing against the current proposal or an explicitly rejected day within its original validity interval. A timing correction requires a fresh summary and confirmation. A pause invalidates immediate consent. Asking to resume can display the summary until the original lease expires.

For numeric address corrections, bind the labelled component and rejected value to the current carrier or draft snapshot. Separate a bounded address from prose after its terminal PIN. Check serviceability after confirmation and again before dispatch. Keep payment and return confirmation scoped to their respective proposals.

Keep the optional classifier's vocabulary projection, proposed-intent authority and provider gates. Local regressions in this phase measure deterministic behavior and provide no comparative evidence for enabling a provider.

## Targeted local remediation after the frozen holdout

Keep STOP, recipient mismatch and confirmation in deterministic code. Apply negation and reported-speech checks before looking for requests to stop contact. A recipient mismatch suppresses contact locally and records the reason for review without requesting a carrier mutation. An explicit opt-out also schedules the existing carrier operation.

Reserve two read-only checks for an accepted STOP when carrier unavailability exhausted the normal budget. Keep the active shipment constraint, original write key and audit trail. The first extra check becomes eligible after two seconds. A second outage check becomes eligible one minute later. Exhaustion requires review.

A customer correction can cancel only a queued write or a retry confirmed as unapplied. Preserve an uncertain write for read-back and route the correction to the desk. A verified earlier write does not close the newer handoff. Operator takeover becomes available after the previous write verifies or is rejected.

Optional inference remains gated. Its input is vocabulary-projected text and its output can only suggest a grounded proposal. The holdout provides no measured benefit from using external inference.

## Phase 9A.4 · suppression and delayed carrier evidence

Keep the existing unique active-operation constraint on source and AWB. STOP commits contact suppression even if another write owns the shipment. Use the existing `optout_pending` state and remaining read-back allowance to reconcile the blocker. A verified or definitively rejected blocker releases the shipment for the deterministic opt-out key. A locally stopped chat can also reconcile an inconclusive opt-out. No second mutation is authorized by an ambiguous response. Keep the prior ledger and audit entries after the conversation points to the opt-out. Exhaustion leaves the record escalated for investigation. No migration is needed.

Whole-turn agreement applies only to a current proposal. Bare “yeah” and “sure” are sufficient for a dated reattempt. Neutral timing acknowledgements repeat the summary under its original deadline. For payment, return and address changes, a neutral acknowledgement retains the draft and revokes the old authority. The customer must make a fresh request. The transport still cannot identify the proposal a delayed message with a new delivery ID refers to.

## Phase 8C.5A · pre-dispatch suppression and fresh sessions

Check local contact and active operation state after acquiring the final carrier permit. A STOP committed during preflight must prevent an unsent recovery. Do not keep a database lock over external I/O. Reconcile uncertain sends through the existing stable operation key. Unknown carrier outcomes may require manual review.

Require a full-turn statement to retain a proposal, never extend its expiry by replay, and decline ambiguous payment or return assent. Keep corrections available after hesitation without retaining permission to write.

Batch the twenty opening records per table only in a newly reserved synthetic reviewer session. Fail on collisions. Use the same opening data constructor and normal workflow for later actions. Keep resource caps and admission limits unchanged.

## Phase 8C Batch 2

- Evaluate the shared service via the evaluator HTTP router with synthetic carrier state. Freeze labels and keep private adjudication out of runtime and Git. Count policy disagreements.
- Only scoped local interpretation can suppress a contact. Classifiers receive projected words and cannot grant consent or invent fields. Preserve valid address components from the current draft before consulting the initial carrier record. Confirm and recheck before a change.
- Reserve reviewer capacity in a short serialized transaction and seed separately under a session lock. Count unissued reservations until expiry to keep resource use bounded. Ignore arbitrary forwarded headers. Synthetic availability belongs exclusively to the reviewer and makes no claim about real PIN coverage.

## Phase 8C Batch 1

Interpret communication consent locally before agent fallback. Suppress wrong-recipient reports on the contact and require review without claiming a carrier opt-out. Explicit STOP uses the existing durable operation. Only affirmative whole turns can submit a current summarized change. The same check guards slow serviceability calls and the locked version check. A 30-minute deadline in the PostgreSQL draft limits stale authority without a migration. On missing authority require a fresh proposal. Reuse known details for corrections, remove disputed fields and never submit a Sunday substitute automatically.

Keep synthetic development scoring distinct from official action, exact and rescue measures. Holdout files require a separately recorded hash and disjoint conversations. No runtime code reads evaluation cases.

## Phase 8B homepage loading

Keep authentication and the query client above the lazy route boundary. Load recovery routes and their reduced-motion provider together on first navigation. The landing scene uses finite CSS playback with IntersectionObserver suspension. Scroll effects use native view timelines with static fallbacks. This keeps the homepage free of WebGL, scroll trapping, new dependencies and classifier calls.

## 22 December 2026 · Phase 8A.1 decision evidence

Commit a small workflow event with the transition that caused it. Store the conversation reference, time, execution source, language, outcome and a controlled topic. Do not duplicate message bodies, addresses, credentials or prompts. Scope reads through the authorized conversation and delete evidence with its parent. Leave historical gaps visible. The existing timeline transports the source in `action`, outcome in `state` and language and topic in `reason`. Only ledger entries carry write identities. This leaves both evaluator HTTP contracts intact.

Mark an interpretation LLM-assisted only with a validated provider attempt and an accepted grounded proposal. Show overrides, rule decisions and operator attestations separately. Language changes use the actual selection logic. A restricted language records both detection and policy choice. Consent, policy enforcement and write verification stay deterministic. The simulation badge covers the workspace, including the fixture ledger.

Keep the review limits. A bounded six-second retry of the transaction advisory lock absorbs small simultaneous starts. Each query returns promptly under the existing statement timeout. Counters are checked under the lock. A busy database can still return 429 before the quota fills.

## Phase 8A single-host release

Terminate TLS and apply ingress limits in host Nginx. Keep the existing production and review Compose files unchanged behind the loopback socket. Preserve separate PostgreSQL roles, volumes, migrations and network boundaries. Use the submitted tenant capability only at the evaluator boundary and keep all inference ceilings at zero. Exercise evaluator successes off-network with the deployed image. Encrypt snapshots for the owner's Windows profile before transfer. The [runbook](DEPLOYMENT.md#phase-8a-production-review) records the single-host and key-recovery dependencies.

## Multilingual disposition proposals

Keep refusal, payment and direct-abuse evidence in the shared domain interpreter. Treat negation of ordering separately from negation of cancellation. Preserve a separate confirmation turn for every shipment change. Repeated ambiguous dispositions go to operations after one clarification. Keep date alternatives and partially collected address fields in their existing collectors. Provider settings, masking and evaluator contracts remain unchanged.

## Phase 7B.4

- Resolve exact brand names from authenticated TMS events against validated deployment settings. Snapshot policy on creation and preserve the pilot default for unconfigured brands.
- Serialize global and provider admission under the existing PostgreSQL advisory lock. A secondary request needs its own admission. Retain failed and unknown reservations across restarts.
- Use single-use, path-restricted sandbox write permissions in the bounded check. Keep its ledger for inspection. Use disposable per-test schemas for synthetic frontend tests so repeated runs cannot reuse or expire a shared demo session.

### Phase 9A.3B · one-way reminders only

Choose an authenticated, message-filtered delivery report over a public callback. Infobip serves a report once, so preserve the receipt and reconcile uncertain results without redialing. Only a private synthetic trial can use the provider. The two approved attempts are spent. The [architecture](../ARCHITECTURE.md#no-response-voice-reminders) describes the dispatch lock and the trade-off between duplicate prevention and missed sends. Use chat for consent and operator contact. One English reminder was heard. No live interactive recovery or outbound bonus is claimed.

### Earlier outbound telephony assessment

The current speech controls require a customer in the browser. An outbound pilot would need an approved calling account and number, verified consent and suppression checks before dialing, authenticated callbacks, caller verification before discussing a shipment, stable delivery IDs, and a staffed transfer path. Reuse the conversation service for reviewed transcripts and explicit confirmation. Evaluate language accuracy, interruption handling, call latency, retention and cost per verified rescue using approved synthetic numbers first. Vendor access, policy approval and measurements are pending. No outbound bonus claimed.

## Phase 7B.3 customer speech boundary

Keep dictation in browser memory until the customer edits and sends the draft. RelayNDR has no audio endpoint or recording store. Disclose that the browser can send audio to its own service before each microphone session. Use installed local synthesis voices for explicitly requested playback. Locale selection configures the browser only. The existing chat endpoint owns message authentication, language policy, classification and recovery decisions.

## Phase 6A frontend boundary

- Frontend roles are installation-local bearer identities scoped to one deployment source. Operators issue revocable random case tokens and record customer confirmation for manual actions. Scope live deployments to trusted access until individual identity is available.
- Demo lives in a separate schema with fixture classification and no dispatcher. Evaluator routes are disabled in demo. Dashboard metrics count conversation-backed cases and use verified recovery outcomes as a rescue proxy. See [handoff](FRONTEND_HANDOFF.md) for metric and endpoint definitions.

## Phase 5 evaluation and fallback

- Default to offline replay. Score observed transitions, private structured fields and fixture-verified writes against the supplied gold only after replay. Use a temporary PostgreSQL schema to preserve application data. See [evaluation](EVALUATION.md) for provenance, score definitions and cost denominators.
- Share a maximum two-attempt budget across providers when Groq fallback is enabled. Forward only the existing masked classifier request. Preserve unknown metering as unknown cost. Billable model calls require separate authorization.

## Phase 4 controlled conversations

- A single model classifies masked turns. Only fixed vocabulary, a stage and a language hint reach the provider. Raw history, customer identifiers, address values and evaluator credentials stay inside trusted application boundaries. Template rendering and operational rehydration happen locally. Callers must protect transcript and address storage and restrict access. Retention policy is pending.
- Use a version check after inference and a shared contact lock for recording turns. Explicit confirmation, its private address snapshot where applicable, and the ledger submission commit together. Direct STOP is an explicit opt-out instruction and suppresses all chats for the source/contact immediately. Model-only opt-out classifications suppress locally for review.
- Use India local dates provisionally for the three-day re-attempt window. Clients supply the two reminder deadlines, brand policy and stable source/customer identity until pilot rules are finalized.
- Gemini 3.1 Flash-Lite is a documented stable, cost-oriented model with structured output. The adapter sends a bounded masked turn and JSON schema, permits at most two configured attempts and defaults to one. Quota, timeout and transient failure categories are available for a future Groq adapter using the same validated schema, mask and total request/token budget. Current failures hand off. Keep billing disabled for free-only use and never rotate keys to evade quota. [Google model documentation](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite)

## Phase 3 write recovery

- The caller supplies a stable UUID for one confirmed intent. The service binds it to an ingested event and a typed command. Changed payloads require a distinct intent. Only one unresolved write may exist per source and AWB. Address corrections carry an immutable protected-record reference. The protected address store is future work.
- Claim a write under a row lock and commit its audit event before calling the adapter. Every completion must match its claim token. An expired 60-second claim permits verification only. This covers interruption anywhere between claim and recorded completion.
- Only explicit evidence of retryable non-application permits a repeat write using the same key. Writes and verification each have a three-attempt budget with persisted two- and four-second retry delays. Permanent rejection closes the operation. An acknowledgement, lost response or unclassified write exception requires independent verification.
- Verification must establish the full effect for the specific source, shipment and intent. Partial or inconclusive evidence, or exhausted verification attempts, escalate and keep the shipment blocked. Operator resolution and the live evidence mapping require a later contract. A future adapter must apply the per-credential traffic budget to dispatch and verification.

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
