# Requirements traceability

## How to read this matrix

The M1–M6, G1–G2 and bonus rows below map the supplied problem requirements to implementation and evidence. The points table uses the owner's scoring brief. No point award is inferred. Phase entries describe their own checkpoints. The [progress tracker](PROGRESS.md) separates hosted observations from local regression evidence.

## Non-functional requirements

The local reliability candidate passed 726 PostgreSQL tests and preserved the official, development, challenge, synthetic and adversarial replay scores. The frozen holdout matched 7/48 on first exposure, 18/48 after safety remediation and 34/48 in the candidate regression. The candidate run observed zero critical conversational violations and unauthorized carrier effects. See [local candidate evidence](EVALUATION.md#local-release-candidate).

The targeted local checkpoint exercises contact suppression, the carrier read-back budget and conflicting instructions with disposable PostgreSQL. See [local remediation verification](PROGRESS.md#targeted-local-remediation) for evidence and outstanding release risks.

The [hosted checks](PROGRESS.md#phase-9a4-hosted-acceptance) and [local release drill](PHASE_8C_PROGRESS.md#local-release-drill-and-remaining-gates) cover different workloads. Measurements below describe those runs. No latency or uptime guarantee was established.

| Requirement | Existing evidence |
| --- | --- |
| Responsive console | Hosted p95 was 93.8 ms for metrics and 94.4 ms for cases across 20 reads each, with no unexpected HTTP errors. |
| Bounded admission | Of 12 [local concurrent starts](PHASE_8C_PROGRESS.md#phase-8c5a--reviewer-startup), ten succeeded and two returned 429 with a 60-second retry delay. |
| Isolation and privacy | Hosted sessions had disjoint cases. Cross-session access failed and the evaluator rejected reviewer creation. See [security controls](../ARCHITECTURE.md#security-risks-and-mitigations). |
| Write integrity | The [Monday replay](EVALUATION.md#final-official-replay-and-cost) recorded 209 confirmation checks and 15 suppression checks with zero unguarded writes or post-STOP replies. |
| Recovery | A pending proposal survived a local restart. The encrypted [release backups](PROGRESS.md#phase-9a4-hosted-acceptance) restored off-server with all 36 table counts matching. |
| Operational visibility | All five hosted services passed health checks. [Monitoring](DEPLOYMENT.md#operating-the-host) runs on the same host and cannot independently report its loss. |

## Phase 8C.5B

[Hosted acceptance](PHASE_8C_PROGRESS.md) verifies both release identities, dual backup restoration, isolation, multilingual reviewer workflows, consent invalidation, STOP, duplicate prevention and public HTTPS. [Rollback](DEPLOYMENT.md) preserves the 0009 databases and previous image tags. Successful evaluator envelopes used an isolated adapter in the deployed image. Live carrier behavior was outside this release check.

## Phase 8C.5A

[Local release evidence](PHASE_8C_PROGRESS.md) covers interrupted dispatch, duplicate confirmations, expiry, consent ambiguity, takeover, privacy, pool limits and isolated restart. The [release procedure](DEPLOYMENT.md) requires version, backup, restore and health verification before switching. The unchanged 58/60 challenge result is regression evidence. There is no additional blind benchmark or new hosted evidence.

## Phase 8C Batch 2

The [frozen challenge](CHALLENGE.md) measures contact suppression, wrong recipient, escalation, field retention, consent and verified fixture operations. The [local checkpoint](PHASE_8C_PROGRESS.md) covers session admission, expiry, retry, simulated serviceability and regression evidence. See [AI verification](AI_USAGE.md) for privacy and outage tests. No change to public APIs, frontend, hosting or live integrations.

## Phase 8C Batch 1

See [the local acceptance tracker](PHASE_8C_PROGRESS.md) for reproducible results by language and intent. The contact lock and silent suppression, PIN recheck, duplicate delivery handling, expiry and fresh proposal tests are in `tests/test_conversations.py`. The same address report runs through separate reviewer and evaluator HTTP fixtures in that file and `tests/test_reviewer.py`. Keep the published contract and independent live deployment unchanged. Reviewer serviceability and admission settings remain deferred.

## Phase 8B final acceptance

The [acceptance report](EVALUATION.md#phase-8b-acceptance) maps STOP, Sunday boundaries and fresh consent to the holdout tests in `tests/test_conversations.py`. The landing regression checks deferred assets, route protection, playback, keyboard use and both example windows in all four languages. The reviewer and recovery browser suites remain the evidence for actual persisted state.

## Phase 8A.1 review

| Requirement | Evidence |
| --- | --- |
| BrandMark, entry paths, route scrolling and connected review | `frontend/tests/recovery-journey.cjs` checks the decoded icon, document and pane movement, an editable customer request, explicit confirmation, the persisted timeline and console totals. `reviewer-acceptance.cjs` covers specialist takeover and manual resolution. |
| Truthful automation, consent and resolution | `workflow_decision` records the executed path. Audit events retain independent submission and verification states. See `tests/test_conversations.py` and `tests/test_evaluator_agent.py`. |
| Private evaluation and availability | See the [8A.1 evidence](PROGRESS.md#phase-8a1-local-verification), `tests/test_reviewer.py` and `deploy/review_probe.py`. Keep official inputs and screenshots outside Git. |

## Implementation and verification

| Requirement | Status | Implementation | Verification |
| --- | --- | --- | --- |
| Phase 7C visual experience | Initial design approved at `66aa02a`. Phase 9A.4 retained the Phase 9A.2 web image. | Scroll-linked SVG route, compact navigation, animated metrics and case stages, responsive chat and browser speech feedback | [Local screenshots, keyboard checks, reduced motion and performance comparison](PROGRESS.md) on synthetic reviewer data. [Phase 8A hosted desktop and mobile checks](PROGRESS.md#phase-8a-hosted-verification) passed. |
| Release CI | [Main workflow](https://github.com/moto23/relay-ndr/actions/workflows/ci.yml?query=branch%3Amain) | Backend runs Ruff, PostgreSQL 17 migrations, drift checks and the complete suite (726 locally). Frontend runs npm ci, lint, typecheck and build. | See [local checks](PROGRESS.md#local-reliability-verification) and [hosted acceptance](PROGRESS.md#hosted-reliability-release). Verify CI against the publication commit. |
| Phase 1 foundation | Implemented | FastAPI, health routes, settings, SQLAlchemy, Alembic baseline, Docker and CI | `tests/`, migration checks and [executed checks](PROGRESS.md) |
| Single-host deployment | [Hosted review verified](https://relay-ndr.172-105-40-196.sslip.io/) | [Compose stack, TLS and recovery](DEPLOYMENT.md) with separately networked evaluator | [Hosted verification](PROGRESS.md#phase-9a4-hosted-acceptance) covered HTTPS, two 0009 databases, isolated evaluator fixtures, bounded reads and a pre-release restore of both encrypted backups. [Earlier local checks](PROGRESS.md#final-local-release-verification) covered token rotation and restart. |
| M1 discovery | Two A4 pages in the [documented print check](PROGRESS.md) | [Discovery](discovery.md) covers users, process, metrics, scope and risks | Brief, kickoff and aggregate pilot records reviewed. Page count depends on print settings. Current sandbox binding evidence appears under M2. |
| M2 TMS integration | Sandbox bound and smoke-tested | Phase 2 read transport and ingestion. Durable keys, bounded retries on definite non-application and guarded same-key HTTP 500 replay after read-back. Official v1 pagination and five write routes. | Full 2,000-event sandbox ingestion across open and closed feeds, duplicate-key reschedule, five verified operations and controlled faults in [progress](PROGRESS.md). |
| M3 controlled chat | Implemented and tested | Durable multilingual turns, local structured proposals, masked interpretation of ambiguous turns, state and policy validation, confirmation, one reminder, refusal, abuse and outage clarification | PostgreSQL regressions and official offline replay. [Bounded live evaluation](EVALUATION.md) includes three Groq-assisted workflows and two separate OpenRouter probes. [Networkless rehearsal](EVALUATION.md#networkless-workflow-rehearsal) validated the four-primary, two-secondary path. Live failover quality remains open. |
| M4 writes and timeline | Sandbox verification implemented | Operation-specific verification, disputed changes and reply-only takeover for escalated writes, transactional shipment timeline. Shipment fields and timeline events establish operation-specific evidence. | PostgreSQL concurrency, partial failure, restart and lost-response tests with a controlled adapter. |
| M2-M4 unattended automation | Bounded synthetic sandbox verification passed | Scheduled ingestion, eligible conversation preparation, durable reminder and escalation, source-bound processing and lost-response read-back | 50 identities, three conversations, one reminder and handoff with an advanced service clock, silent STOP, duplicate confirmation suppressed and two verified sandbox writes in 19 requests. Lost acknowledgements tested with fixtures. Separate from hosted review, which records internal evaluator deadlines without a carrier poller or reminder delivery. [Evidence](PROGRESS.md) |
| M5 operations console | Synthetic desk only. Evaluator traffic is isolated and invisible to hosted reviewers. | Isolated 45-minute reviewer sessions with server-validated resume and logout, persisted history, API metrics and prioritized queue, shipment chooser with in-memory chat handoff, simulated verification, and protected operator workflows | PostgreSQL authorization and cleanup tests, desktop and mobile Chromium, and manual recovery smoke. [Handoff](FRONTEND_HANDOFF.md) |
| M6 safety | Conversation controls implemented | Masked model inputs, controlled replies, source-scoped contact suppression, and ledger opt-out. Private transcripts stay in trusted storage. | 20/20 adversarial fixture cases, plus controlled tests for access, takeover, conflicting retries and dual outage. Live channel enforcement pending. |
| G1 evaluation and cost | Controlled and evaluator-default offline replays complete | JSONL and checksum-verified pilot ZIP replay, exact and action accuracy, language/reason breakdowns, failure counts, latency, token usage and estimated cost per fixture rescue | [Evaluation evidence](EVALUATION.md). 300 v1.1 cases with fixture TMS. Release defaults improved from 257 to 300 actions and from 242 to 285 exact on the Monday anchor. The controlled classifier matched 300 actions and 285 exact. Latest hybrid run scored 15/16 action and 13/16 exact with fixture TMS. |
| G1 evaluator runtime | Optional Groq and pinned OpenRouter fallback | Independent provider admission and shared cumulative starts, cooldowns, allowlisted provenance and per-route usage | Controlled fallback on primary exhaustion and spacing, global denial, permanent rejection, concurrency and restart. Latest live fallback classification remains unverified. |
| G2 brand policy | Configurable at deployment | Exact TMS brand selects tone, allowed actions and ordered languages for each new snapshot. Unmatched brands keep the pilot default. | Synthetic formal Hindi and warm Tamil policies exercised through automation and evaluator, including denial, confirmation and restart. Client matrix pending. |
| Multilingual voice assistance | Implemented in customer chat | Consent-based browser dictation, editable drafts, manual send, optional local reply playback and typed fallback. Chat-based language default with an English, Hindi, Hinglish or Tamil override. Playback follows the reply. | [Desktop and mobile browser regression](PROGRESS.md) with synthetic speech events. Device and language quality review pending. |
| Bonus | Partial | Pincode serviceability, Hindi/Tamil scripts and a private outbound reminder prototype. | [One audible Infobip trial reminder](PROGRESS.md). Hosted reviewer calls are simulations. No claim of live public calling or bonus points. |
| Evaluator HTTP contract | Prior sandbox evidence, 9A.4 public rejection checks and isolated success envelopes | Both endpoints use the shared conversation service and synchronous ledger verification. Demo disables both routes. Per-session tenant resolver and shipment writer. | Stored opening replay, lost-response read-back, conflict and demo gating. Pending opt-out returned 503 until reconciliation. |

## Official scoring rubric and acceptance evidence

Point allocations are from the owner's updated problem statement. The mandatory maximum is **100**, with **up to 30 additional points** for bonus features working live. The entries below report evidence and open acceptance items. Awarded points belong to the evaluator.

| Evaluation area | Available points | Implementation and evidence | Outstanding acceptance evidence |
| --- | ---: | --- | --- |
| Discovery and scoping | 10 | The [discovery record](discovery.md) and [PRD](PRD.md) map the failed-attempt workflow to the customer, NDR desk, courier and operations lead. They trace the outreach, RTO and resolution targets to the brief and kickoff. | Client agreement on metric clocks, policy exceptions and pilot outcomes. |
| TMS integration | 15 | The [wire contract](API_CONTRACT.md) and [sandbox evidence](PROGRESS.md) cover paginated ingestion, scoped credentials, the shared request limit and verified serviceability. One prior bounded run read 50 identities. Fault fixtures exercise transient reads, cooldown and stop conditions. | Production carrier availability, paging under concurrent changes and idempotency retention. |
| Conversation agent | 20 | Reason-specific multilingual openings, typed intent proposals, deterministic policy and confirmation, one reminder and handoff. [Evaluation](EVALUATION.md) records 300/300 actions and 285/300 exact with evaluator inference disabled, 300/300 and 285/300 with the fixture classifier and 15/16 and 13/16 in the earlier bounded hybrid workflow. All used simulated writes. | The [43 opening-turn misses](EVALUATION.md#where-the-43-action-misses-occurred) were resolved offline. [Independent synthetic actions](CHALLENGE.md) were 12/60 initially and 58/60 on regression. Performance on future customers remains unknown. Silent STOP conflicts with 15 official exact targets. Language naturalness and end-to-end live provider failover still need verification. |
| Write-back | 15 | Source-scoped ledger, idempotency and read-back before verification. [Sandbox evidence](PROGRESS.md) includes opt-out and reattempt in a prior 19-request run, with duplicate confirmation suppressed. Lost acknowledgement and restart are fixture-tested. | Carrier production outcomes and final delivery rates. |
| Ops console | 15 | The [reviewer walkthrough](FRONTEND_HANDOFF.md) covers isolated persisted cases, record-derived metrics, filtering, investigation and audited resolution. Desktop and mobile browser tests confirmed both ten-row pages, four filters, median resolution time, takeover, a localized operator reply visible to the customer and a simulated prepaid resolution that raised the persisted rescue rate from 10% to 15%. | Human final acceptance. |
| Safety | 10 | Masked inputs, brand authorization, shipment-scoped access, local STOP, human takeover and controlled write-back. [Adversarial evaluation](EVALUATION.md) records 20/20 fixtures. PostgreSQL tests check isolation, denial, expiry, reply idempotency, STOP after takeover and cleanup. | Independent production security review and suppression through an outbound messaging channel. |
| Engineering | 15 | [Release runbook](DEPLOYMENT.md), migrations, backups, restart recovery, bounded provider admission, evaluation tooling and [AI usage](AI_USAGE.md). Complete regression and browser evidence appears in [progress](PROGRESS.md). | Human operator walkthrough. Verify hosted CI again if the submission SHA changes. |
| **Mandatory total** | **100** | | |

| Bonus features working live (+30 collectively) | Evidence | Remaining verification |
| --- | --- | --- |
| Outbound voice calls | A verified recipient heard English speech. The no-response scheduler was tested with controlled providers. | Live integrated dispatch, customer identity checks, interactive voice and staffed transfer remain unverified. |
| Pincode serviceability checks | Address confirmation and dispatch validate the matching pincode and carrier response. Prior sandbox address preflight and fixture denial/retry checks are recorded in the [contract](API_CONTRACT.md) and [progress](PROGRESS.md). | Hosted reviewer checks passed for supported, unsupported and temporarily unavailable fixtures. Final hosted carrier coverage remains untested. |
| Hindi or Tamil script responses | Native-script openings and replies were verified in the [official offline replay](EVALUATION.md). A fresh Phase 7D reviewer session returned assistant text in both scripts through the local case-detail API. | Hosted Hindi and Tamil turns passed. Independent language quality review remains open. |

For the organizer's broader Round 2 criteria, discovery supports problem understanding, the regression and evaluator results support build quality, and the agent boundary and recorded failures support AI judgment. The participant's walkthrough provides the explanation component. [AccioJob Round 2 rules](https://acciojob.com/aiopen/rules)

### Final audit scope

The two [evaluator POST contracts](API_CONTRACT.md#evaluator-endpoints) were retested with controlled HTTP transports and real PostgreSQL. The delivery tests cover tenant and policy separation, serviceability, synchronous verification and reopening after a lost acknowledgement. Conversation tests cover Sunday boundaries and date revalidation. The release smoke checks both database revisions, gated routes and restart readiness. [Acceptance evidence](PROGRESS.md) and [aggregate cost and accuracy](EVALUATION.md#final-official-replay-and-cost) cover the release defaults. The earlier seven fixture-verified recoveries cost an estimated ₹0.00328 each in inference at ₹85/USD. Full operating cost and live bonus awards remain unverified.
