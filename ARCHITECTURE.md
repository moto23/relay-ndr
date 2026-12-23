# RelayNDR architecture

A customer can change their mind while a carrier request is waiting. Two questions therefore need different evidence. **May we send this command now?** depends on current consent and policy. **Did the carrier apply it?** depends on read-back. The conversation, write ledger and audit trail preserve those answers separately.

[Review the product](README.md#two-minute-review) · [Wire contracts](docs/API_CONTRACT.md) · [Runbook](docs/DEPLOYMENT.md) · [Decision history](docs/DECISIONS.md)

## No-response voice reminders

The [scheduler](relay_ndr/services/conversations.py) commits the existing chat reminder and a voice reservation together. A [private trial](relay_ndr/services/voice.py) binds consent to one synthetic chat. A PostgreSQL transaction advisory lock serializes the lifetime budget check. Committed reservations count even if the process exits before sending. Message IDs derive from the conversation UUID. A restart polls outstanding decisions and never replays the POST.

The dispatcher reacquires the contact and chat locks in the same order as STOP. It rechecks version, consent, expiry, Sunday in India, takeover, replies and stage. It holds those locks during one bounded provider request. This can briefly delay a competing STOP. Suppression committed before dispatch wins. An already submitted call cannot be recalled by a chat message. Polling uses a separate lock and a filtered authenticated GET. Missing or uncertain reports become unresolved after three minutes. A report consumed immediately before a crash may need manual investigation.

The [Infobip adapter](relay_ndr/integrations/voice.py) uses fixed synthetic text and one configured test recipient. A report records an outcome in the existing decision timeline. It cannot confirm a proposal or submit a carrier operation. The original handoff deadline remains active. Reviewers receive a local simulation with a localized script. Evaluator jobs receive no voice provider.

## One host, two application boundaries

The [production Compose file](compose.production.yaml) and [review overlay](compose.review.yaml) run on the existing Mumbai VPS. Host Nginx terminates HTTPS. The [cutover inspection](docs/DEPLOYMENT.md#phase-8a-production-review) confirmed distinct per-IP limits in the host configuration. The repository does not provision those limits. Unprivileged web Nginx binds to loopback through Docker, serves the compiled React application and routes only approved API paths. The two FastAPI processes run the same code with different configuration.

```mermaid
flowchart TD
    accTitle: Public ingress and private data networks
    accDescr: HTTPS enters through two proxies. The reviewer and evaluator have separate private networks and databases. Only the evaluator has a carrier route.
    U["Browser or judge"] -->|HTTPS| N["Host Nginx"]
    N -->|Loopback 8080| W["Web Nginx and React"]
    subgraph Review["Synthetic review"]
        R["Reviewer API"] --> P[("Reviewer PostgreSQL")]
    end
    subgraph Eval["Credential-bound evaluation"]
        E["Evaluator API"] --> Q[("Evaluator PostgreSQL")]
    end
    W -->|Frontend| R
    W -->|Evaluator POSTs| E
    E -->|Authorized session| T["Dellivery sandbox"]
```

Only the web service publishes a host port. Separate proxy networks connect web to each API. Database networks are internal. Database owners are distinct from database administrators. A migration job per database runs Alembic before serving traffic. Both public schemas are at `0009_workflow_decision`. Only the reviewer also has `relay_frontend_demo`. Readiness queries PostgreSQL. Carrier and model availability require separate evidence.

| Boundary | What crosses it | What stays inside |
| --- | --- | --- |
| [HTTP](relay_ndr/api) | Validated envelopes, scoped access, public errors | Session bindings and authorization checks |
| [Domain](relay_ndr/domain) | Typed proposals, policy and language values | Consent, date, field and suppression rules |
| [Services](relay_ndr/services) | Workflow transitions, claims and adapter calls | Transaction ordering, recovery and scheduling |
| [Persistence](relay_ndr/persistence) | SQLAlchemy rows and queries | Private transcripts, confirmed snapshots, audit events and reservation history |
| [Integrations](relay_ndr/integrations) | Limited carrier payloads or masked classification input | HTTP behavior, response validation and evidence matching |

[Core settings](relay_ndr/core/config.py) supply database configuration. The [application lifespan](relay_ndr/main.py) constructs only enabled workflows. Access logging is disabled in the supplied deployment paths. SQL parameters are hidden. Private database contents and backups still need access controls and a retention policy.

## Database relationships

The diagram shows the foreign keys in the [SQLAlchemy models](relay_ndr/persistence) and [migrations through 0009](migrations/versions). Each child belongs to one parent per relationship. An event can have several historical writes and at most one conversation.

```mermaid
erDiagram
    accTitle: Recovery records and their foreign keys
    accDescr: An event links to writes and an optional conversation. A contact can have multiple conversations. Each write has its own audit history.
    ndr_event ||..o| conversation : identifies
    chat_contact ||..o{ conversation : links
    conversation ||..o{ chat_turn : records
    chat_turn ||--o| operator_reply : "may carry"
    conversation ||..o{ workflow_decision : logs
    conversation ||..o{ confirmed_address : preserves
    conversation ||--o| evaluation_chat : "may have"
    ndr_event ||..o{ write_operation : has
    write_operation ||..o{ write_audit : records
```

- **Identity.** Events use `(source, ndr_id)` and contacts use `(source, ref)`. Both conversation references include `source`. A unique `(chat_id, delivery_id)` prevents duplicate turns. Solid lines mark children whose foreign key is also their primary key.
- **Write safety.** The service links `conversation.operation` to `write_operation.key` without a database foreign key. A [partial unique index](migrations/versions/0003_write_ledger.py) allows only one operation per `(source, awb)` outside `verified` and `rejected`. An escalated write still blocks a competing command.
- **Independent records.** `eval_inference` stores provider reservations. The demo-only [reviewer_session](relay_ndr/services/reviewer.py) supplies a source derived from its UUID. Neither table has a conversation foreign key.

## Conversation memory and consent

The [conversation service](relay_ndr/services/conversations.py) stores an ordered history, language, failure reason, brand snapshot, version, draft, deadline and operation reference. Contact suppression applies within the source. A retry with the same delivery UUID and content can reuse the recorded result, subject to current suppression and proposal validity. Conflicting content is rejected.

```mermaid
stateDiagram-v2
    accTitle: Customer recovery and desk ownership
    accDescr: A summarized proposal requires fresh consent. Corrections return to collection. Human takeover prevents automation and contact suppression overrides all reply paths.
    [*] --> Open
    Open --> Collect: missing fields
    Collect --> Confirm: complete summary
    Open --> Confirm: complete request
    Confirm --> Collect: correction
    Confirm --> Open: expired or disputed
    Confirm --> Submitted: fresh consent
    Submitted --> Verified: matched evidence
    Open --> Desk: handoff
    Desk --> Human: takeover
    Open --> Human: takeover
    Human --> Submitted: attested resolution
    Open --> Closed: polite close
    Open --> Suppressed: STOP
    Confirm --> Suppressed: STOP
    Human --> Suppressed: STOP
```

This is a simplified view. Collection covers slot, house line, landmark and PIN. Desk work includes provider unavailability. Suppression is a contact flag checked across stages, including retries, reminders and human replies. Wrong recipients receive no shipment disclosure or automatic cancellation. An explicit opt-out also needs carrier synchronization. If another operation blocks it, the evaluator returns 503 while the contact stays silent. The worker or an eligible retry uses the remaining read-back budget before a pending opt-out can proceed. Exhaustion requires [manual review](docs/DECISIONS.md#phase-9a4--suppression-and-delayed-carrier-evidence).

1. **Interpret locally.** Detect communication scope, prohibited promises, language, negation and corrections. Collect fields from trusted shipment context and the customer. Relative dates use Asia/Kolkata. Slots run from today through day three, excluding Sundays. An alternative needs fresh consent.
2. **Classify only eligible ambiguity.** An optional model call occurs outside the database lock. It returns a constrained intent and language. Local evidence must support the suggestion. Address data, dates and permission come from trusted workflow code.
3. **Commit against current state.** Lock contact and conversation, check versions and recheck the customer capability. A changed version invalidates stale approval. A draft may retain useful fields while losing its authority. A proposal expires at 30 minutes, including the exact boundary. A neutral acknowledgement can repeat a delivery slot without extending that deadline. For payment, return or address changes it preserves details but clears authorization. A new delivery ID carries no reference to the proposal a sender saw.
4. **Record the decision.** Validate the brand action list, failure reason, date and serviceability as applicable. Store confirmation and the command together. An address command references a protected snapshot. The timeline distinguishes classifier provenance from the independent write audit.

The [operator path](relay_ndr/services/operator.py) requires takeover before a controlled reply or manual resolution. Disputes and escalated writes retain the operation reference after takeover. The desk can send a localized review reply. Manual mutations remain blocked. The operator attests confirmation for an eligible resolution. Sending a reply cannot approve a change. A shared operator role cannot identify an individual employee.

## A lost write response

The [ledger](relay_ndr/services/writeback.py) deduplicates by source and intent and holds a stable operation key. A worker commits its claim before calling an adapter. A 60-second lease lets another worker recover after a crash. An expired send claim enters verification.

```mermaid
sequenceDiagram
    accTitle: Reconciling a missing carrier acknowledgement
    accDescr: After a timeout the worker queries the shipment before deciding whether the operation succeeded or needs review.
    participant W as Worker
    participant L as Ledger
    participant T as Carrier
    W->>L: Claim confirmed operation
    W->>T: Preflight and keyed POST
    T--xW: Response lost
    W->>L: Mark for read-back
    W->>T: Read shipment and timeline
    T-->>W: Current evidence
    alt Matching change
        W->>L: Verified
    else Read unavailable
        W->>L: Delay bounded recheck
    else Inconclusive or partial
        W->>L: Escalate for review
    end
```

Both acknowledged and unknown writes require evidence. A proven transient non-application can retry with the same key. For HTTP 500, the [adapter](relay_ndr/services/dellivery.py) keeps a temporary fingerprint of the preflight shipment projection and request. The same adapter must observe no change on immediate read-back and again before a same-key retry. Keyed deduplication is essential because both reads could lag a successful write. The 12-second window starts before the original send and cannot renew. Reconstructed adapters, including the private polling worker, fall back to verification and review. The worker normally bounds writes and checks at three attempts each. A definitive rejection ends the write. An inconclusive read needs investigation. Before reporting success, the conversation service checks suppression again.

| Command | Required [carrier evidence](relay_ndr/integrations/dellivery.py) on the same shipment |
| --- | --- |
| Reattempt | Scheduled status, requested date and slot, scheduling event |
| Address | Matching confirmed address and update event |
| Prepaid | Pending prepaid mode and payment-link event |
| Return | Confirmed return status and event |
| Opt-out | Suppression flag and opt-out event |

The [shipment writer](relay_ndr/services/dellivery.py) checks the current shipment, prevents duplicate scheduling and rechecks date or PIN eligibility. A matching existing outcome takes the verification path. The reviewer uses a separate [simulation](relay_ndr/services/reviewer.py) that checks its own applied operation. It supplies no carrier evidence.

## Modes, credentials and background work

```mermaid
flowchart TD
    accTitle: Three ways into the shared workflow
    accDescr: Reviewer sessions use a simulated writer. Evaluator sessions bind a tenant writer in memory. Private polling needs a different deployment and an explicit write flag.
    R["Reviewer cookie or bearer"] --> S["Isolated synthetic cases"]
    S --> F["Simulated writer"]
    E["Evaluator opening"] --> B["Tenant binding in memory"]
    B --> V["Synchronous verification"]
    P["Separate private deployment"] --> I["Poll and prepare"]
    I --> G{"Writes enabled?"}
    G -->|Yes| D["Source-bound dispatch"]
    G -->|No| H["No dispatch"]
```

- **Reviewer.** Admission reserves a fresh source under a database lock. Each 45-minute session has a separate operator capability and rotating case-scoped customer access. Browser requests pair a Secure HttpOnly cookie with same-origin Fetch Metadata and a workspace selector. [Resume and logout](docs/FRONTEND_HANDOFF.md#reviewer-onboarding) check the server-side session. Revocation also blocks issued chat tokens. Caps are ten starts per minute, 60 active sessions and 90 mutations per session. HTTP 429 indicates a limit or temporary pressure. Respect `Retry-After` when present. Expired sessions are cleaned up. Public review cannot dispatch to the carrier.
- **Evaluator.** [Two POST routes](docs/API_CONTRACT.md#evaluator-endpoints) use tenant-scoped identities and an opaque one-hour session. The supplied credential stays in memory. A confirmed turn waits up to a 12-second verification loop. Unverified work can return 503. Restart requires reopening, even though evidence survives. An eligible same-tenant reopen can replay the stored opening of an unanswered conversation without creating another turn. Reopening can also rebind an outstanding send for reconciliation. Unbound work waits for a valid binding.
- **Private operations.** A separate live-mode process requires a configured source and matching credential. It is disabled on the public stack. [Polling](relay_ndr/services/automation.py) follows pagination every five minutes, subject to a 30-request-per-minute key budget. A page transaction deduplicates event identities. The preparation cycle selects up to four missing conversations every 30 seconds. A rotating selection cursor makes no upstream ordering guarantee. Dispatch requires a separate write flag.

Every ten seconds the enabled maintenance loops can select up to 100 deadlines and 25 pending operations. Intervals follow completion of the previous cycle. The evaluator uses a 30-minute reminder delay and another 30 minutes to handoff. A recorded opening or reminder does not prove external message delivery. The demo includes seeded examples of these states.

## Optional model boundary

Production runs with external inference disabled. The [evaluator harness](relay_ndr/services/evaluator_agent.py) has its own opt-ins, independent of general agent settings. Local masking retains allowlisted delivery vocabulary and replaces unfamiliar text. The model receives this reduced turn, stage and language. Masking loses nuance and cannot distinguish every name that is also a common word. Raw transcripts and addresses stay out of model prompts.

If approved and configured, Groq gets the first eligible ambiguous turn classification. A separately enabled OpenRouter route pinned to DeepInfra can handle quota, timeout or transient failure. Both use GPT-OSS-20B. Permanent errors stop fallback. PostgreSQL serializes provider reservations, spacing, cooldowns and a shared ceiling. A failed call or worker crash consumes its reservation. At most two provider starts are possible per turn.

Invalid, unsupported or late advice cannot authorize a write. The workflow can clarify or hand off when interpretation fails. Deterministic rules own STOP and authorization throughout. [AI development assistance](docs/AI_USAGE.md) is separate from both this optional path and scheduled automation.

## Security risks and mitigations

| Risk | Control | Remaining exposure |
| --- | --- | --- |
| Cross-tenant access | Separate databases, source checks and case-scoped customer credentials | A stolen token can be used until expiry or invalidation. |
| Sensitive data disclosure | Allowlisted model vocabulary, hidden SQL parameters and encrypted off-server backups | Authorized database readers can see transcripts and address snapshots. |
| Forged or stale approval | Local policy checks, version checks and expiring proposals | A fresh delivery ID cannot identify the summary the customer saw. |
| Duplicate writes or dispatch after STOP | Stable operation key, final suppression check and carrier read-back | A request already in flight may complete after STOP. |
| Resource exhaustion | Reviewer admission caps, bounded session mutations and per-key carrier budgets | Bursts can exhaust shared capacity. |

## Decision matrix

| Choice | Reason | Alternative | Accepted cost |
| --- | --- | --- | --- |
| Modular monolith | Share policy and transactions | Independent services | Deploy modules together |
| PostgreSQL memory | Recover drafts and audit decisions | In-process state | Locks, migrations and retention |
| Explicit authorization | Bound expensive effects | Model tool execution | More clarification turns |
| Optional classification | Cover uncertain wording | Model on every turn | Rules need language testing |
| Vocabulary masking | Minimize disclosure | Full transcript prompts | Lost context |
| Polling with deduplication | Cover missed webhooks | Webhook alone | Latency and request budget |
| Ledger and read-back | Handle lost responses | Blind POST retries | Extra reads and escalation |
| Single host | Fit existing capacity | Replicated deployment | Shared outage risk |
| Browser speech | Editable draft and local playback | Outbound calling | Device support and recognition privacy |

## Three failures worth examining

**STOP during a rate-limit wait.** A payment request passed preflight before STOP arrived. The worker could still POST after receiving its permit. [The correction](relay_ndr/services/dellivery.py) rechecks source, operation, claim, lease, stage and suppression after the wait. Controlled interleaving tests cover the race. A small check-to-send gap remains and an in-flight POST cannot be recalled.

**A high pilot score hid weak generalization.** The [independent challenge](docs/CHALLENGE.md) matched 12/60 actions with 52 clarifications and 11 flagged cases. Missing context, language recognition and consent handling contributed. Reusable field corrections and scoped safety rules brought replay to 58/60 with zero final flags. Two ambiguous consent cases remain. The original baseline is the only first exposure.

**Slow reviewer admission.** A fresh session used about 375 SQL executions, including 154 inserts. Instrumentation identified repeated setup for twenty contacts. [Batching five groups of opening rows](relay_ndr/services/reviewer.py) retained unique sources and normal subsequent transitions. Local ten-start p95 fell from 5,671 to 2,588 ms without raising caps. The [measurement record](docs/PHASE_8C_PROGRESS.md) separates these local bursts from staggered hosted probes.

## Local conversation interpretation

The shared workflow passes grounded requests to deterministic address, timing, payment and return collectors. Relative timing can use a date already present in a valid proposal. Replacing a slot or address field produces a new summary. A brief scheduling pause removes immediate consent and retains the original expiry for a requested repeat. Numeric address edits match a rejected value against the current snapshot before accepting a replacement.

The optional classifier sees a vocabulary projection and can suggest an intent. Contact suppression, proposal fields, acceptance and carrier effects remain under deterministic policy, ledger and read-back checks.

The reliability suite passed 726 PostgreSQL tests locally, up from 677. The latest replay retained 34/48. The frozen holdout matched 7/48 on first exposure, 18/48 after safety remediation and 34/48 in the release regression. The reviewer dashboard labels these separately from the official Monday replay. See [evaluation](docs/EVALUATION.md#local-release-candidate).
