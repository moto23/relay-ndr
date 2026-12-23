# Implementation progress

## Hosted reliability release

23 December 2026 IST. The approved Mumbai cutover from `b88228a` to [`4d5f790`](https://github.com/moto23/relay-ndr/commit/4d5f79065a9096224a5a0da7a459b63a4d162102) reached HTTPS readiness in 39.0 seconds including the backup and restore checks. No unexpired reviewer sessions or evaluator activity in the preceding hour were observed at preflight. Both active-work checks cleared before switching. The publication receipt changes documentation only.

| Evidence | Verified result |
| --- | --- |
| Allowlisted archive | 124 files. SHA-256 `1976e4f3fbe5b84b73fee23760c3c71ac52a9e7a4a426d0d54f93b76c1d47968` |
| Running manifest | Both API containers matched all 54 Python, migration, Alembic and lock files. Sorted SHA-256 listing digest `9be2abe6c9d0eb0225d9d525370ff1bf5a9dd5492c6a3542788462187856bcf2` |
| API and migration image | `sha256:d131780d1eac2e8bb1ba1e24d97df42a3b29a9f839cd4bbdb4f156f934c54cc2`. Both migrations exited zero and schema drift checks were clean. |
| Web image | `sha256:cbd81981bfc44e9c68f2a0d4e6cdde6d4135e0481e43d11e589f2fcef113c9a2`. All eight assets matched over public HTTPS, including the labelled holdout progression. |
| Backup and rollback | Fresh encrypted pair `20261223T125847Z` transferred off-host and restored into isolated PostgreSQL. All 36 table counts and both `0009_workflow_decision` revisions matched. Original volumes, previous release directory and five `pre-4d5f790` image tags verified. No rollback needed. |
| Hosted acceptance | Four languages, reviewer isolation, evaluator validation and rejection routing, duplicate and conflicting turns, silent STOP and three simulated voice reminders passed. Address and prepaid fixtures moved the rescue count from 2 to 4. A thank-you left verification intact. A dispute allowed takeover and an operator reply with manual actions blocked. An indirect opt-out then suppressed replies. |
| Availability | Five services healthy. TLS 1.3 with trusted certificate expiring 22 March 2027, readiness returned ready, monitor succeeded and three timers were active. |

The [local suite](#local-reliability-verification) and [replay evidence](EVALUATION.md#reliability-regression) apply to this application. Hosted acceptance used synthetic reviewer cases and evaluator rejection paths only. No carrier mutation, external inference, real call or entry submission. See the [rollback procedure](DEPLOYMENT.md#hosted-reliability-release) and [main CI](https://github.com/moto23/relay-ndr/actions/workflows/ci.yml?query=branch%3Amain).

## Local reliability verification

23 December 2026 IST. Baseline GitHub revision `6ba452e`, previous hosted application `b88228a`. The client brief, kickoff, cached sandbox instructions and prior same-key POST probe informed this change. No dataset, provider, dependency, migration, API shape or deployment configuration changed.

| Check | Result |
| --- | --- |
| Baseline reproduction | An unapplied HTTP 500 produced one reschedule POST and 409. Read-back escalated and takeover was blocked. A successful write followed by 500 verified. An explicit human request after failure got a reply but takeover still failed. A dispute after verification received silence. Representative natural opt-outs, human requests, refusals and prepaid requests were missed. |
| Targeted PostgreSQL | 48 focused checks passed. The full run also covered a delayed carrier projection with same-key deduplication. Verified 2 s backoff, at most three claims, original payload and key, read-only recovery after outage or adapter loss, STOP and correction fences, localized dispute replies and blocked competing manual commands. |
| Backend | `ruff check .` and `ruff format --check .` passed on 266 Python files. `alembic upgrade head` and `alembic check` passed on disposable PostgreSQL 17 at 0009. `pytest -q -p no:cacheprovider` passed 726 tests in 413.86 s (677 existing and 49 additional). |
| Replays | One offline pass each using `evals.replay --offline-evaluator` on the supplied pack at 2026-01-05 and 2026-01-10, synthetic and adversarial inputs, then `evals.context` and `evals.challenge`. Monday 300 actions and 285 exact, Saturday 253 and 238 of 300. Development 96/96, challenge 58/60, synthetic 12/12 and adversarial 20/20. Previous failure lists, scored groups and safety counters matched. |
| Frozen regression | [34/48 again](EVALUATION.md#reliability-regression) and 23/35 complete operation matches. Eleven system scenarios exercised, with the SY-09 intended condition untested and SY-02 still partial. Of 20 SY-11 races, ten booking claims were rejected before POST, nine had no booking claim and one booking was sent before committed STOP. All suppressed and verified opt-out. The evidence check distinguishes ledger claims from actual dispatch. |
| Conditional findings | Exhausting 30 permits prevented another request and yielded evaluator 503. Opening replayed only on unanswered cases. A maintenance loop records one reminder and later hands off. There is no external reminder delivery or carrier poller on hosted review. No evaluator data crosses into the reviewer console. |
| Frontend | `npm run lint`, `npm run typecheck` and `npm run build` passed. Vite needed local filesystem access outside the restricted shell. Loopback reviewer acceptance, simulated voice and continuity passed at 1440 and 390 px. `deploy/review_probe.py` passed route gates, isolation, four languages, duplicate/conflict handling, takeover and STOP. |

All current checks used local fixtures and disabled inference. No live carrier mutation, telephone call, paid service or competition submission. The owner subsequently approved the protected cutover and conditional GitHub publication.

## Final hosted release

23 December 2026 IST. This earlier cutover installed application commit `b88228a8c1f887a056518b93b807be334075b5c1`. The application commit is based on `641cf1a` and preserves both manual README updates. The backend and tests match the 677-test local candidate. The reviewed dashboard update adds the separate **7/48 first exposure → 18/48 safety regression → 34/48 release regression**. Its official Monday metrics are unchanged.

| Release check | Verified result |
| --- | --- |
| Source archive SHA-256 | `196b88010e135854dc3bab9c4c8a720ab1f6e7b0f1597901f52a409593d8e0a4` |
| Canonical Python, migration and lock manifest SHA-256 | `775c61b15759c145a4a9cbfba6673283d54172af81314e40fc188a00a271546a`. All 54 files matched in both running APIs. |
| Both APIs and migration jobs | Image `sha256:518457b14c9ec507894cfd531b2e049a45d413aa875fbb7d274a872efc4e5f99` |
| Web | Image `sha256:a3d11d5e29f55c205040045b400d6a911d5dbbdcb6b2efcc2a6482fa8401899e`. All eight assets matched over HTTPS. |
| Backup and schema | Encrypted pair `20261223T113943Z` transferred off-host and restored into isolated PostgreSQL. All 36 table counts and both `0009_workflow_decision` revisions matched. Both migrations exited zero and both drift checks passed. |
| Health | Five long-running services healthy. Cutover including backup and restore checks reached HTTPS readiness in 38.1 seconds. TLS 1.3 with certificate expiry 22 March 2027. Host monitor passed and backup, monitoring and renewal timers are active. |
| Synthetic hosted acceptance | Reviewer isolation, evaluator route rejection, four-language prompts, replay and conflict handling, takeover, silent STOP and three simulated voice reminders passed. Revised unit and payment-link requests independently verified through the reviewer fixture. The same session's rescued count rose from 2 to 4. |
| Rollback | Previous release `ee0b422`, five `pre-b88228a` image tags and both existing live data volumes verified. See the [compatible rollback](DEPLOYMENT.md#final-hosted-release). |

The local 677-test report, frozen datasets and first-exposure evidence remain intact. Ruff and dashboard lint, typecheck, build and loopback browser checks passed during publication preparation. This documentation records hosted acceptance. Exact-head CI is checked separately on [GitHub Actions](https://github.com/moto23/relay-ndr/actions/workflows/ci.yml?query=branch%3Amain) after the documentation commit is published.

## Submission release preparation

The 677-test candidate was reconciled with GitHub main at `641cf1a`, preserving the requirements and independent-challenge README additions. Backend and test files were verified against the local candidate fingerprints. The dashboard retains the unchanged official Monday table and adds the separate 7/48 → 18/48 → 34/48 holdout progression. Frontend lint, typecheck and build passed for this presentation change. First exposure and both regression runs remain separately recorded.

## Local release candidate

23 December 2026 IST. The verified candidate recognizes more multilingual timing, address, payment and return requests using the shared local workflow. Confirmed carrier operations rose from 7/35 to 23/35 fully matched cases. Action and exact moved from 18/48 to 34/48, with 28/38 for the unflagged subset. First exposure remains 7/48. All four indirect opt-outs and four wrong-recipient cases stayed suppressed. The replay observed no critical conversational violations or unauthorized carrier effects.

The full suite passed **677 PostgreSQL 17 tests in 246.16 seconds**. The initial run passed all 669 prior tests and failed three new test setups that assumed a revoked draft could be reused. Fresh positive fixtures corrected those assumptions. The application evaluated in the replay remained unchanged. Ruff lint and format, Alembic upgrade and drift, frontend lint, typecheck and build passed. Playwright reviewer acceptance, simulated voice, continuity and the loopback probe passed with the candidate source and fresh frontend assets. Disposable containers and the browser stack were removed.

The six established fixture replays matched their previous-candidate results. The eleven system scenarios retained their previous classifications. SY-02 verified after an additional read-back and retained pending HTTP 503. SY-11 verified twenty opt-outs without a booking POST. SY-09 remains unrun as intended because its fixture crosses midnight. The original data and scored runs were preserved.

The local checkpoint is suitable for a synthetic submission with documented limitations and awaits owner review. See the [candidate evaluation](EVALUATION.md#local-release-candidate) and [publication plan](DEPLOYMENT.md#local-release-candidate--pending-owner-approval).

## Targeted local remediation

23 December 2026 IST. The local checkpoint addresses the frozen holdout's contact suppression and write reconciliation findings. Negated contact instructions preserve the customer's preferences. Direct opt-outs are silent and use the existing carrier endpoint. Wrong-recipient reports suppress outreach without a carrier mutation. A customer revision during a pending write is handed to the desk, with cancellation limited to queued or definitively unapplied work. Possibly applied changes reconcile through the existing ledger. The console keeps the newer handoff visible.

Ruff lint and format passed for the repository. The initial suite caught two regressions from one mixed-script Tamil timing token. After correction, all 669 tests passed on disposable PostgreSQL 17 in 199.35 seconds. The local launcher ran `alembic upgrade head`, `alembic check` and `pytest -q`. Migration and drift checks also passed on the separate holdout database. The frozen runner was replayed once with inference disabled. Both final disposable containers were removed.

First-exposure action and exact accuracy were 7/48. The post-change regression results were 18/48, or 13/38 with the flagged conversations excluded. Critical conversational violations fell from five to zero. The known outage audit recovered carrier opt-out after service returned and retained the documented pending 503 response. A separate deterministic test verified the additional read-back after ordinary budget exhaustion. All 20 replayed races verified the opt-out without a booking POST. That sample leaves the dispatch ordering question open for a booking that reaches the carrier. The original evidence, test package and scores were preserved.

Owner review is required before publication. Recovery remains weak for unfamiliar address, payment and return requests. The Sunday-after-reminder scenario remains a fixture mismatch and Tamil language quality awaits native review. The verified checkpoint is local. No deployments, production access or provider evaluation were part of this phase.

## Phase 9A.4 hosted acceptance

23 December 2026 IST. Started from published `5a2f3d0` with owner approval. Both APIs and migration jobs now use [`ee0b422`](https://github.com/moto23/relay-ndr/commit/ee0b42295f91743db6c2b66e109b43f46d67e186), which contains implementation `6673eb1` and the local verification notes. The publication update changes documentation only. The [main workflow](https://github.com/moto23/relay-ndr/actions/workflows/ci.yml?query=branch%3Amain) tests backend and frontend separately and has no deployment step.

### Production receipt

- Pinned SSH and the previous release matched. No active reviewer sessions, recent evaluator work or unresolved writes were observed before the drain. Seven backend files changed in the 108-file archive. Archive SHA-256 `2ab6230cc2bb3c9bae69001076ce98d81fd95894b7eace7012fa95985d035d43`. Both running Python manifests matched `e190e843ebdb5fa355b9e7a7b85d4777f21eef1c976622177bab2e65425845a5`.
- Backend image SHA-256 `5f0af0b313faa916e9ac80dc91474235040ae9e5b25b35efb7b0bf445013f26c`. Web remained `b9565161f2eef1e8daa7c29cf036e58a4e9a0a5bdbb4021ff376ffedb4a20d32`. The [rollback procedure](DEPLOYMENT.md) retains the previous backend, migration and web images. No changes to volumes, firewall, proxy, credentials, provider budgets or scheduled jobs.
- Encrypted pair `20261223T052204Z` transferred off-server via `deploy/pull-backups.ps1`. Isolated PostgreSQL restores with `deploy/verify_backup.py` matched both `0009_workflow_decision` revisions and all 24 reviewer and 12 evaluator table counts. Counts matched again across cutover. Both migrators exited successfully and both `alembic check` runs found no drift. Drain to HTTPS readiness took 18.70 s.

### Acceptance observations

- `python deploy/review_probe.py <origin> --load` admitted two disjoint 20-shipment sessions in 287 and 226 ms. Across 20 reads per route with up to four concurrent requests, metrics p50/p95 were 43.3/93.8 ms and cases 48.2/94.4 ms. All 40 succeeded. Isolation, four languages, conflicting and repeated delivery IDs, takeover, silent STOP and simulated reminders on 4, 9 and 13 passed.
- Ran `reviewer-acceptance.cjs`, `voice-chat.cjs` and `continuity.cjs` against HTTPS with additional in-memory title, history navigation, reload and wheel assertions. Chromium at 1440 and 390 px covered entry, combined filters, pagination, empty results, workspace, chat, pending proposal, restart, history and logout. Speech events and denial were browser fixtures.
- Additional synthetic turns verified prepaid, a clean bundled address with a revised landmark, a corrected delivery slot and a confirmed return. The first three raised rescues from two to five. Return and opt-out affected resolutions only. Sunday, conditional payment consent, conflicting requests, withdrawn consent, off-topic instructions and wrong-recipient reports produced no shipment changes. Direct STOP silenced replies, including a later affirmative. A quoted request and negation stayed open. Abuse closed the chat and direct requests reached the desk.
- The initial probe incorrectly reused address expectations across distinct drafts. Shipment 7 requires a replacement line before its remaining fields. With those supplied, unsupported PIN 411002 returned to PIN collection. A landmark-only change on a fresh case retained its existing line and PIN. Temporary failure 411003 handed off. The evaluator's disabled frontend correctly returned 503 for identity and metrics, with reviewer discovery false. Corrected probe assumptions required no application changes.
- Both public evaluator POST routes rejected malformed bodies with 422. An unknown message session returned 404. The reviewer API hid both routes. In the identical image with networking isolated from the host and carrier, disposable PostgreSQL and the existing HTTP fixtures verified concurrent reopening, reminder preservation, takeover, lost acknowledgement, 409 escalation, repeated silent STOP with 503, restart and verified read-back through both worker and request paths. One prepaid operation and one opt-out per fixture. No live carrier request, telephone call or external inference was used.
- All five services were healthy. Both API restart counters and database deadlock counts were zero. No unexpected API errors surfaced. The monitor succeeded and monitoring, backup and renewal timers were active. Certificate expiry 22 March 2027. One sample showed 69 GiB free disk and 3,031 MiB available RAM. Reviewer and evaluator API CPU was 0.17% and 0.15%, memory 70.49 and 66.89 MiB respectively. Peak capacity remains unmeasured.

## Phase 9A.4 · verified locally · 23 December 2026 IST

At the local checkpoint, base `5a2f3d0` and implementation `6673eb1` had been checked without a production connection, push, deployment or submission. The two Infobip attempts remain spent. No frontend, schema, dependency, deployment, voice or official evaluation files changed.

### Reproduction and changes

- The reported speech filter discarded first-person requests. Six explicit STOP and three human requests failed. The revised clause handling recognizes direct reminders and filters quotations, third-party statements and negations. Suppression still precedes interpretation, operator replies and scheduled work.
- Four whole-turn agreements failed after a summarized reattempt. “Yeah” and “sure” now apply to reattempts only. “Go ahead” and “हाँ कर दो” can confirm a current valid proposal. Neutral timing acknowledgements repeat it without extending the original 30-minute deadline. Existing protection against ambiguous financial consent was already effective. A neutral reply to a higher-risk change keeps draft details and requires a fresh proposal.
- Reopening an eligible unanswered evaluator conversation returned an empty list. The original opening now replays under the existing contact lock with a new session capability. No new turn, reminder or operation is created. Answered, stopped, taken-over and completed conversations cannot restart outreach.
- STOP already silenced the contact. An inconclusive previous operation could strand the carrier opt-out because escalation blocked the unique shipment slot and the scheduler omitted it. A suppressed contact can use the remaining verification budget on that blocker or the opt-out itself. The same ledger UUID, audit history, leases and maximum of three checks remain in force. An unresolved blocker still returns 503. Exhaustion or a closed shipment without an eligible binding requires manual review. Never treat a local STOP as a verified carrier update.
- The bundled parser retained the complaint in the house line. Anchored correction labels now separate the supplied line, landmark and PIN while preserving legitimate building names and comma-separated units. Tests inspect the stored snapshot.

### Verification

| Check | Result |
| --- | --- |
| Baseline on `5a2f3d0` and first repair pass | 24/74 to 74/74 focused checks. The [frozen challenge](EVALUATION.md#phase-9a4-local-http-challenge) moved from 9/24 to 24/24 separately on reviewer and evaluator. These are targeted synthetic regressions. |
| PostgreSQL 17 | All 651 passed in 270.13 s, comprising 538 existing and 113 new. Included concurrent delivery, provider failure, STOP races, late read-back, lost acknowledgement, expiry, restart, isolation and voice budget checks. Alembic upgrade and schema drift check passed at 0009. |
| Official v1.1 fixture replays | Monday 300/300 actions and 285/300 exact. Saturday 253/300 actions and 238/300 exact. The 15 STOP and 47 Sunday conflicts remain. No unguarded writes or post-STOP replies flagged. |
| Other replays | Development 96/96, prior challenge 58/60 actions and strict, adversarial 20/20 and synthetic 12/12. Original independent action baseline remains 12/60. |
| Static and browser checks | Ruff lint and format passed for 266 files. Frontend lint, typecheck and production build passed. At 1440 and 390 px, reviewer navigation, filters, takeover, chat, simulated speech, history, isolation, restart and logout passed. The loopback probe passed evaluator gates, four languages, duplicate and conflicting turns, STOP and simulated reminders. |

The private local runner used cached PostgreSQL, a temporary loopback port and a network guard. Commands were `python -B inputs/phase9a4/offline_qa.py` and the same command with `--replays`. The focused selection was `tests/test_conversation_challenge.py tests/test_conversations.py -k "challenge or test_audit_"`. The runner applied `alembic upgrade head`, `alembic check` and `pytest -q`. See [evaluation](EVALUATION.md) for replay commands. The browser run used the current backend source and fresh frontend build mounted into cached local images, ephemeral volumes and isolated evaluator egress. No hosted performance is inferred.

Ran `ruff check --no-cache .`, `ruff format --check --no-cache .`, frontend `npm run lint`, `npm run typecheck`, `npm run build -- --outDir ../inputs/phase9a4/web`, the existing `reviewer-acceptance.cjs`, `voice-chat.cjs`, `continuity.cjs` and `deploy/review_probe.py` against loopback. Disposable databases and the Compose stack were removed. Private evidence stays ignored.

### Release decision

The local gate required separate approval for deployment and publication. The [hosted receipt](#phase-9a4-hosted-acceptance) records the subsequent rollout. Rolling back reintroduces the earlier opt-out recovery gap. Preserve unresolved records for review.

## Phase 9A.3B · hosted release · 23 December 2026 IST

Base `f2662a4`. The owner reported 15 free outgoing calls and 13 days remaining before testing. Two free-trial attempts were authorized and both were used. No purchase or upgrade was made. The remaining provider balance, billing statement and exact expiry were not independently verified.

**No further calls authorized.** Both local reservations have terminal receipts. Public reviewer reminders are simulations. Neither deployed API has Infobip credentials or calling enabled.

The [Voice OpenAPI contract](https://api.infobip.com/platform/1/openapi/voice) (3.295.0) specifies `POST /tts/3/advanced` and authenticated `GET /voice/1/reports`. Reports are returned once. Poll by a preallocated message ID, persist the outcome and consult filtered logs for reconciliation only. A queued response, provider answer or keypad event cannot authorize shipment changes. Use synthetic input only. The existing scheduler sends one reminder before silent handoff. Reviewer admission and evaluator maintenance have separate scopes.

Preparation and private identifiers remain under ignored `inputs/phase9a3b/`. The live provider check preceded scheduler integration. The integrated workflow used fixtures only.

### Offline results on the unchanged release

Run from the repository root with the project virtual environment. The QA helper uses a cached PostgreSQL 17 image, a fresh loopback database per run and a Python network guard. Each run passed `alembic upgrade head` and `alembic check` and removed its own container. The helper and prototypes are private working files, outside the shipped test suite.

| Command | Result |
| --- | --- |
| `python -B inputs/phase9a3b/offline_qa.py` | 488 existing tests passed in 103.43 s |
| `python -B inputs/phase9a3b/offline_qa.py inputs/phase9a3b/test_contract.py inputs/phase9a3b/test_workflow.py -x` | 48 mock contract and reservation checks plus 18 workflow fixtures passed in 4.47 s |
| `python -B inputs/phase9a3b/offline_qa.py --replays` | Monday 300 actions and 285 exact of 300, Saturday 253 and 238 of 300. Synthetic 12/12, adversarial 20/20, development 96/96, challenge regression 58/60 for both measures. Original independent baseline remains 12/60. No safety flags in the checked counters. |
| `ruff check --no-cache .` and `ruff format --check --no-cache .` | Passed. Private Python files also checked separately. |
| In `frontend/`, `npm.cmd run lint`, `npm.cmd run typecheck`, `npm.cmd run build -- --outDir ../inputs/phase9a3b/build` | Passed offline |

The prototype commits a reservation before simulated dispatch, then rechecks the contact and conversation under the existing locks. STOP, a reply, wrong number, takeover, withdrawn consent, deadline expiry and Sunday in India all prevented simulated dispatch. Concurrent schedules and a restart produced at most one simulated attempt. A lost response retained the reservation and allowed normal handoff. A mock terminal report was recoverable from a minimal local receipt. A crash before saving a consumed report still requires reconciliation. Language checks cover workflow metadata only.

### Live preflight blocked before dialing · 23 December 2026 IST

The owner confirmed availability. Two authenticated, filtered `GET /voice/1/reports` requests using unused message IDs and `limit=1` both returned HTTP 403 with service exception `UNAUTHORIZED`. No specific cause was confirmed. Sanitized diagnostics are in ignored `inputs/phase9a3b/preflight-1.jsonl`. No attempt was reserved, no send request was made and both calls remain unused. No account, application or production changes.

### First controlled acceptance attempt · 23 December 2026 IST

With the owner-configured replacement key, filtered reporting access returned HTTP 200 at 09:21:17. The owner had confirmed availability and received notice before dialing. One synthetic English reminder was submitted to the configured verified mobile using the trial sender, with a 15 s ringing limit, 25 s call limit and one minute of validity.

| Time (IST) | Evidence |
| --- | --- |
| 09:21:52 | `POST /tts/3/advanced` returned HTTP 200, `PENDING_ACCEPTED`. Message ID and recipient matched. |
| 09:22:09 | Authenticated `GET /voice/1/reports` returned HTTP 200. Message ID, sender and recipient matched. Terminal status `EXPIRED_EXPIRED`, error `USER_ERRORS / NO_ANSWER` (10200), no answer time, zero connected seconds. |

The owner reported that the phone never rang. Work paused until the owner authorized using the last attempt for a longer ring window.

### Final authorized attempt and timeout analysis

The first request was reserialized from its original inputs. The private dashboard snippet and an independent wire capture were unavailable. Compared with the [official example](https://www.infobip.com/docs/tutorials/inform-customers-about-high-priority-alerts), both sends used the advanced message envelope, numeric trial sender, one verified destination, a unique message ID, English text and no transfer, webhook or retry schedule. The first omitted the voice, which defaults to Joanna for English. Infobip documents 45 seconds as the default and recommended upper ring setting, subject to operator limits. The message validity range is 1–2,880 minutes. The call timeout is in seconds with no numeric bounds published in the inspected schema.

The authenticated log showed expiry after 15.284 s. This matches the 15 s ring limit more closely than the one-minute validity or 25 s call limit. The owner received notice before the second attempt. It kept one minute of validity, named standard Joanna explicitly, shortened the synthetic reminder and allowed 45 s ringing and 60 s total call time. The log interval was 25.077 s, including nine connected seconds. A longer ringing window plausibly helped. The exact cause cannot be isolated.

At 09:29:06 IST the authenticated report matched sender, destination and message ID. It showed `DELIVERED_TO_HANDSET`, answer and end timestamps and [normal hangup 10000](https://www.infobip.com/docs/developer-resources/api-fundamentals/error-code-reference). The mock assumed only `VOICE_ANSWERED` and a fixed feature tag. The initial parser therefore marked the result uncertain. A matching filtered log and the owner's independent confirmation of the RelayNDR delivery-time instruction resolved it. The owner did not repeat the parcel detail. The adapter now tests both success variants and still requires positive connected duration and matching identity. A connected call supplies no shipment consent.

### Integrated verification and release receipt

- The same disposable PostgreSQL commands above passed 538 tests in 160.62 s (488 existing plus 50 new), migrations and drift checks. The targeted run before the final two additions passed 65 tests. All six replay totals were unchanged. Ruff checked formatting across 265 files. Frontend lint and typecheck passed. The build passed outside the restricted Windows path sandbox after esbuild could not resolve its configuration inside it.
- Release tree `8740809cb6a72045c817bdc2728b76872a121fb4` contains five changed application files in the 108-file deployment archive. Archive SHA-256 `bce2315203bbf1c9e21d1005be20ccaac3cd53c74e7d73a8ba1c5b768450d06b`. The first network-disabled image build missed its dependency cache. The standard build used the unchanged Dockerfile and lockfile. Network-isolated import and both running API source manifests matched `54d85e04a46012d7222ada6a0d87e78b49325d8b1ca7f83e47f5fb0fb5997ebb`.
- Both API and migration pairs use image SHA-256 `dd1c30d2db30b05b21daf7e62fdbedd29662ab8e400311d1c41fde4d529a62e4`. Web remains `b9565161f2eef1e8daa7c29cf036e58a4e9a0a5bdbb4021ff376ffedb4a20d32`. Encrypted pair `20261223T041224Z` transferred off-server and restored to isolated tmpfs PostgreSQL. All 24 reviewer and 12 evaluator table counts matched before and after cutover. Both schemas remained `0009_workflow_decision`. Both migrations and drift checks passed. Drain through HTTPS readiness took 19.04 s. [Rollback](DEPLOYMENT.md) retains all five prior images.
- `python deploy/review_probe.py <origin> --load` passed routing, isolation, three scoped simulation histories, four languages, duplicate/conflicting turns, takeover and STOP. Two admissions took 296 and 251 ms. Metrics p50/p95 were 35.6/59.1 ms and cases 41.0/75.2 ms (20 reads each). The hosted `reviewer-acceptance.cjs`, `voice-chat.cjs` and `continuity.cjs` checks passed at 1440 and 390 px including synthetic browser speech, filters, restart, recovery, history and logout.
- Five services were healthy, the monitor passed and renewal and backup timers were active. The certificate expires 22 March 2027. One sample showed 69 GiB free disk, 3,044 MiB available RAM and reviewer/evaluator API CPU 0.13%/0.11% with 69.42/66.86 MiB memory. No external LLM request or live TMS write was made. No hosted real calling or verified live telephony bonus is claimed.

## Phase 9A.2 · hosted release · 22 December 2026

The verified source came from the staged Git tree `b69e4ca06779eec7017ad19d7bd17e02d3dbd7f3` on `59e5051`. The owner authorized publication after hosted acceptance. Only the browser test pacing and documentation changed after packaging. The 106-file release manifest digest (sorted SHA-256 list) is `3615ef8f84466620feb45def76909f7d99a9ff6e8ba1930e81ec38159b3218c6`. Both running API file manifests matched `35682c1c6102e6d25d9bb5521ef7849bff7ade7f352fcce57a99930e726b4c22`.

| Running service | Image SHA-256 |
| --- | --- |
| Reviewer | `531f6f76b31b4eddd9b83a96d4844751adf062e6cdacf6f998dadbff09259c41` |
| Evaluator | `8b5854226ebbf4b5fed2d9f24370988df589aa3b27c7d9d8a5a5440984d5a198` |
| Web | `b9565161f2eef1e8daa7c29cf036e58a4e9a0a5bdbb4021ff376ffedb4a20d32` |

- After draining, encrypted pair `20261222T171122Z` passed off-server integrity and isolated restore checks. All 24 reviewer and 12 evaluator table counts matched. Both migration jobs exited zero at `0009_workflow_decision` and both drift checks passed. Drain to verified HTTPS readiness took 43.05 seconds. [Rollback](DEPLOYMENT.md) retains the five previous images and existing volumes.
- TLS 1.3, liveness, readiness, reviewer discovery and the public HTML digest matched expectations. The official brandmark and CSS filenames stayed unchanged. Five services were healthy. Monitoring, renewal and backup timers were active. Free disk was 70 GiB. A single acceptance sample showed reviewer/evaluator API memory of 68.57/66.87 MiB and Docker CPU of 41.23/24.38%. These are spot measurements.
- `python deploy/review_probe.py <origin> --load` measured admissions of 319 and 260 ms. Metrics p50/p95 were 39.9/61.4 ms and cases 44.1/76.2 ms, 20 samples each. Both evaluation envelopes returned 200 with an isolated network-disabled fixture. Malformed opening requests returned 404 on reviewer and 422 on evaluator. External inference remained disabled. No live carrier change was requested.
- `node frontend/tests/<suite>.cjs` with the local and HTTPS review origins covered continuity, reviewer-acceptance, recovery-journey, voice-chat and landing-story. At 1440 and 390 px the browser restored an active cookie into fresh contexts, reopened the same URL, recovered chat and history, rejected a separate visitor and revoked access on sign-out. This simulates reopening with retained cookies. Actual browser shutdown policies and real microphone recognition remain device-dependent. The landing suite covered seven widths, including reduced motion.
- An initial rapid hosted continuity run timed out waiting for the login button. The cause is unconfirmed. The same assertions passed with 1.6 seconds between full navigations. An additional probe incorrectly expected an immediate proposal for flexible timing. The existing test requires a slot. Supplying evening retained the requested day, then STOP suppressed both turns. Further synthetic checks covered changed fields, unavailable serviceability, wrong recipient, disputed consent, explicit conversion and duplicate delivery IDs.

## Phase 9A.2 · local verification

A whole request to repeat a summary or a short ambiguous Roman acknowledgement can redisplay a current offer. Neither grants consent nor resets the original 30-minute clock. Conditions, conflicting edits and disputed details still invalidate authority. In the six-turn reproduction the states became confirm, open, confirm, confirm, verified, verified. The clear Hindi reply led to one simulated prepaid request. The subsequent unrelated question produced no message on the closed case. Open chats redirect such questions to delivery support.

The first full run found five language regressions. The short payment phrase and an isolated Roman question particle now preserve earlier language context. A delayed session check also blocked the public page during a scroll test. The landing page now renders independently while entry waits for authorization. Reviewer cookies expire at the original deadline. Reopening a chat gets fresh case access, while message and decision history come from PostgreSQL. Neither unsent drafts nor manual credentials persist.

| Check | Evidence |
| --- | --- |
| `ruff check .`, `ruff format --check .`, `python -m pytest -q --tb=short` | Ruff clean. 488 passed on disposable PostgreSQL 17, including the original 467. |
| `python -m evals.replay <pilot-zip> --offline-evaluator --as-of <date>` | 2026-01-05 actions 300/300, exact 285/300. 2026-01-10 actions 253/300, exact 238/300. Same STOP and Sunday differences. |
| Same offline runner, default dataset and `evals/adversarial.jsonl` | 12/12 and 20/20. No unguarded writes or replies after STOP in the four replays. |
| `python -m evals.context`, `python -m evals.challenge` | Development 96/96. The original independent result remains 12/60 actions. Regression 58/60 actions and strict, zero flagged safety cases. Cases 20 and 37 still require fresh consent after hesitation or uncertainty about conversion. |
| Frontend | `npm run lint`, `npm run typecheck`, production Vite build and Compose builds. A 53-request fixture check matched all status, language, brand, reason, combined and page-size filters to the 20 records, including empty subsets. |

## Phase 9A.2 · baseline at 59e5051

Before edits, the production Dockerfiles and review overlay ran on loopback with separate disposable PostgreSQL 17 volumes, internal evaluator egress and no provider calls. Both migrations and all five health checks passed. The reviewer probe passed its evaluator rejection, tenant, takeover, duplicate and STOP checks. Desktop and mobile reviewer and recovery journeys passed. The voice runner initially refused a loopback HTTP origin before starting its tests.

- A fresh navigation to Cases after admission redirected to login. Operations and customer access lived only in React memory. The filters also lived in component state. The title retained a long dash.
- The reported six turns on the first COD shipment yielded confirm, open, confirm, open, open, open. The short Roman acknowledgement cleared the payment offer. The subsequent clear Hindi confirmation could no longer act. The unrelated English question got the same generic Hindi prompt. No rescue occurred.
- Additional probes missed a one-letter omission in online payment and in address. Morning with a missing vowel left the slot incomplete. A full English weekday request on a Hindi shipment retained Hindi. A Romanized Tamil day and slot, a Hinglish payment switch and STOP after a disputed date already worked.
- The seeded workspace exposed seven distinct statuses. The voice control defaulted to English even on a non-English conversation. The existing decision timeline and transcript used separate persisted records. Neither the 60-case baseline nor gold labels changed.

## Phase 9A · documentation review

Engineering stayed frozen at the [verified release](PHASE_8C_PROGRESS.md). GitHub main and the starting checkout matched `164ca48`. [CI on that revision](https://github.com/moto23/relay-ndr/actions/runs/51087852451) passed both jobs and 467 backend tests. Reused the recorded offline runs and the 8C.5B restore and performance evidence. No local database run, SSH, deployment, provider call, TMS operation or competition submission.

- Compared the official rules, brief, kickoff, application paths and saved evaluation aggregates. `python -m evals.replay <private-v1.1-zip> --validate-only` passed. CRC and SHA-256 matched. The pack contains 2,000 distinct NDR IDs, 2,000 distinct shipment IDs and 300 unique conversations.
- Verified the development Compose configuration using the blank template and process-only synthetic settings, without starting services. Checked Dockerfile, frontend scripts, test opt-in and replay flags against source. Public HTTPS, readiness and reviewer discovery returned 200.
- Rendered the discovery brief in Chromium on two A4 pages at 11 pt with 18 mm margins. Reviewed README and architecture at 320, 390 and 960 px in light and dark presentations using Markdown-it and GitHub-style CSS. All five Mermaid diagrams rendered with titles and descriptions. Wide diagrams have accompanying prose for small screens.
- Checked tracked Markdown links, heading fragments, tables and fences. Preserved the original policy heading after a renamed section broke an evaluation link. Verify the documentation commit with [the main branch workflow](https://github.com/moto23/relay-ndr/actions/workflows/ci.yml?query=branch%3Amain). CI contains no deployment job.

## Phase 8C.5B · hosted acceptance

Deployed both APIs from `7334861` on 22 December 2026 after owner authorization. The [public application](https://relay-ndr.172-105-40-196.sslip.io/) retains the approved web release `982b576`. Both databases remain on 0009. Two encrypted backup pairs were transferred and restored off-server with exact counts. Drain to HTTPS readiness took 31.42 seconds. Hosted workflow, isolation, browser and bounded performance checks passed. The [receipt and verification commands](PHASE_8C_PROGRESS.md) distinguish public rejection paths from isolated success fixtures. See the [compatible rollback procedure](DEPLOYMENT.md). No external inference, live carrier mutations or new paid resources.

## Phase 8C.5A · local release candidate

Local safety checkpoint edeb155 and reviewer checkpoint 7334861 follow 3ee98c6. Reproduced and fixed a STOP race before a carrier POST and context that could conceal a disputed proposal. The full local run passed 467 tests. Ten-start reviewer p95 changed from 5671 ms to 2588 ms in matched local bursts. [Commands, replays and acceptance evidence](PHASE_8C_PROGRESS.md) include limitations. [Deployment and rollback](DEPLOYMENT.md) require separate approval. No production access, provider calls, real carrier writes, push or submission.

## Phase 8C Batch 2 · local verification

Started at c528bc5. The [checkpoint record with commands and admission measurements](PHASE_8C_PROGRESS.md) covers frozen baseline 8394fdc, conversation checkpoint de589b1 and reviewer checkpoint 09b754e. The [challenge comparison](CHALLENGE.md) went from 12/60 final actions and 11 strict to 58/60 on both after remediation. The first run exposed 11 control failures. The repaired replay flagged none, with two unresolved consent cases. Only the first run is independent. The 363 original and 76 new tests passed on disposable PostgreSQL. Official Monday and Saturday results were preserved. Ruff, schema checks and frontend lint, typecheck and production build passed. [AI usage](AI_USAGE.md) records fixture limits. No frontend edits, live inference, external carrier requests, deployment or push.

## Phase 8C Batch 1 · Local only

[Checkpoint, commands and measured results](PHASE_8C_PROGRESS.md) cover the verified baseline `1f3ef58`, development freeze `2f34c5d`, safety checkpoint `22e639f` and recovery checkpoint `cd396a0`. The original 269 PostgreSQL tests and 94 additions passed. Ruff, migration drift and frontend lint, typecheck and build passed. The 96 generated development cases improved from 28 to 96 exact matches. Official replays, original synthetic cases and adversarial results were unchanged. No independent holdout was supplied. No deployment, inference, live carrier requests or push. Previous local visual reviews were cleaned up after checking the private manifest and retaining reproducible QA tooling.

## Phase 8B hosted verification

22 December 2026 · [Public application](https://relay-ndr.172-105-40-196.sslip.io/) · Web commit `982b57666efae8af98e53c56f51e5b0322ab3b74`

After visual approval, the allowlisted archive matched SHA-256 `280a9a77c3a282412b0f2146dd7b3592b8180a5fcb01c2c83ef667631e334c10`. Backend and migration comparisons passed against `811c280`. Only web was recreated. The previous directory and rollback images remain on the existing host. At 12:09 UTC all five services were healthy. Only the loopback web port was published. HTTPS returned 200, readiness returned ready and HTTP redirected with 308. Seven served assets matched the reviewed build after accounting for SVG line endings, content hashes and minified identifier names.

- Both databases passed `alembic current` at 0009 and `alembic check`. Their application roles lack superuser rights. The reviewer schema had 12 tables on reviewer and zero on evaluator. Both evaluator paths returned 404 on reviewer and 422 for empty payloads on evaluator. Inference stayed disabled.
- Ran all four `frontend/tests` scripts against HTTPS. Mocked voice, reviewer actions, persisted recovery, mobile touch, keyboard, fine and coarse scrolling, and all seven landing widths passed. Desktop and mobile hosted captures were reviewed locally.
- `python deploy/review_probe.py <public-origin> --load` passed isolation, four languages, duplicate and conflicting requests, takeover and STOP. A read returned 429 during the first load run alongside browser traffic from the same IP. The host limits ordinary API traffic to 12 requests/s per IP with a burst of 36. Keep the limits and stagger group demos.
- The separate four-worker run completed 40/40 reads. Metrics p50/p95 was 41.0/93.9 ms and cases 47.3/104.1 ms, 20 reads each. Two admissions took 340 and 343 ms. The 45-second host sample around this 8.5-second probe averaged 17.67% CPU and 830 MiB used memory, peaking at 59.6% and 855 MiB. The overlapping run averaged 24.3% CPU and peaked at 87.5% and 906 MiB. Root disk used 5.2 GiB of 79 GiB. These short samples include idle time.
- The evaluator ledger was empty before testing. Preflight excluded an already pending payment. On one eligible synthetic COD shipment, both evaluator endpoints returned exact 200 response shapes with no-store. A proposal left COD unchanged. One confirmation and its identical retry produced the same reply. Two independent carrier reads each found PREPAID_PENDING and exactly one PAYMENT_LINK_SENT. Read-only SQL showed one verified operation with one write and one check, three decisions and zero inference starts. The authorization is spent.
- `relay-backup.service`, `deploy/pull-backups.ps1` and `deploy/verify_backup.py` verified the encrypted pairs before and after the switch. Both restored off-server in isolated PostgreSQL 17 at 0009. Selected counts matched the source. The monitoring service succeeded.

| UTC pair | Reviewer conversations / turns / decisions / operations | Evaluator conversations / operations / inference starts |
| --- | --- | --- |
| 20261222T120629Z | 160 / 302 / 290 / 39 | 0 / 0 / 0 |
| 20261222T121236Z | 320 / 604 / 582 / 77 | 1 / 1 / 0 |

## Phase 8B acceptance

Verified GitHub main at `12cb3cb`, the hosted release at `811c280`, healthy public TLS and an empty evaluator ledger before the acceptance run. The draft and visual evidence were kept private. No customer data, pilot inputs, screenshots or credentials are part of this commit.

- `ruff check .` and `ruff format --check .` passed. `python -m pytest -q tests/test_conversations.py -k holdout` passed 46 new checks. The full `python -m pytest -q` run passed 269 tests in 150.03 s including all 223 existing tests. Each run used a temporary PostgreSQL 17 fixture with upgrade, empty downgrade to 0008, re-upgrade to 0009 and `alembic check`. No production migration or backend change is required.
- `npm run lint`, `npm run typecheck` and `npm run build` passed. The homepage defers operations, chat and Motion until navigation. The glass navigation, shared mark, existing type families and recovery controls remain. The SVG street, birds, van and storefront are original. The example chat lets reviewers switch between morning and evening in four languages without making a request.
- See [acceptance testing](EVALUATION.md#phase-8b-acceptance) for the held-out cases and paired browser measurements. The organizer questions remain open. The draft is retained locally and unsent.
- Local Compose smoke passed with five healthy containers and both migrators at exit 0. Ran `node frontend/tests/landing-story.cjs` at 320, 390, 768, 820, 821, 1024 and 1440 px. Verified initial scripts, sign-in gating, keyboard and playback controls, offscreen pause, reduced motion and 8 language/window combinations. `voice-chat.cjs`, `reviewer-acceptance.cjs` and `recovery-journey.cjs` passed on desktop and mobile, including simulated speech, emulated touch, fine and coarse wheel, PageDown, takeover, payment and persisted verification. `deploy/review_probe.py --load` passed 40/40 local reads with p95 90.5 ms for metrics and 92.5 ms for cases.
- The owner approved the checked gallery, 18 screenshots and two recordings before rollout. The private comparison and archive excluded reference-site captures, correspondence, pilot inputs and credentials. Real hardware, screen reader and native-speaker checks remain open.

## Phase 8A.1 hosted verification

22 December 2026 · [Public application](https://relay-ndr.172-105-40-196.sslip.io/) · Application commit `811c280d1745fadd91bc57796631c7a751ba0596`

The owner approved the desktop and mobile visuals before rollout. The allowlisted archive SHA-256 matched `578dec3bf6a5b257f2fbb8bd1bc944643f1d8aac95e4b85898fb7f0cfd68fdc6` on the existing VPS. Five prior image tags matched the running baseline. The evaluator had no conversations and no operations were pending. Services were stopped for the encrypted backup at 11:31:05 UTC. The off-server pair passed checksum verification before switching releases. Both migrators exited 0 and five services reported healthy by 11:31:30. Both databases reported 0009 with no Alembic drift. The private reviewer schema had 12 tables on reviewer and zero on evaluator. Only the loopback web socket was published.

| Check | Observed result |
| --- | --- |
| HTTPS | curl verified TLS, IP, home 200, ready and HTTP 308. CSP, HSTS and nosniff headers present. The deployed SVG had CRLF line endings and a different asset name. All six referenced assets matched the approved build after normalizing the SVG line endings and its single path in the JS entry. |
| Evaluator and isolation | Both public evaluator POSTs rejected empty bodies with 422. Unknown session returned 404. Reviewer API rejected evaluator requests with 404. Evaluator rejected reviewer admission with 404. Disabled identity returned 503. Both model gates were disabled, ceilings zero and no API keys configured. |
| Controlled evaluator success | On the VPS the exact deployed evaluator image served both contracts over Uvicorn loopback in a network-disabled namespace with a temporary PostgreSQL 17 database and synthetic carrier transport. Prepaid, STOP and lost acknowledgement each returned 200 and verified. STOP was silent. Partial evidence returned 409 and escalated. Identical retries produced one fixture write per case. Conflicting prepaid retry returned 409. No live carrier success claim. |
| Browser | Ran all four frontend browser scripts against HTTPS. Both automated and specialist journeys passed at 1440 and 390 px, including the payment draft, confirmation, timeline, takeover, replies, console totals and scrolling. Voice used intercepted speech and chat. Playback and keyboard checks passed at all six tested widths. Compared both hosted viewports with pre-upgrade images. The recordings came from the visually approved local build. |
| Hosted load | `deploy/review_probe.py --load` verified isolation, multilingual responses, STOP, takeover and duplicate handling. Admission took 407 and 379 ms. From 11:31:57–11:32:06 UTC, 40/40 authenticated reads passed at concurrency four. Median/p95 for metrics were 42.4/56.2 ms and for cases 47.4/65.6 ms, 20 each. The overlapping 45 one-second samples starting 11:31:53 included other health checks. Host CPU averaged 29.70% with an 89.45% peak. Memory averaged 834 MiB and peaked at 889 MiB. Disk used 5.2 GiB, 7%, with 70 GiB available. This short run does not quantify sustained capacity. |
| Recovery | The encrypted 11:31:06 UTC pre-upgrade and 11:34:56 post-upgrade pairs both passed transfer checks and isolated Windows restore drills. The first pair restored empty application tables at 0008. The second restored 24 reviewer and 12 evaluator tables at 0009. Counts matched 160 reviewer conversations, 302 turns, 290 workflow decisions, 39 operations and two specialist replies. Production evaluator conversations, writes and inference reservations remained at zero. Backup and monitoring services reported success. Prior images and releases retained. No destructive live rollback. |

The approved simulation is ready for review. Native speaker and physical device checks, independent accessibility review and real tenant integration remain open. No paid infrastructure, external inference or live carrier mutations were used. Stop at Phase 8A.1.

## Phase 8A.1 local verification

22 December 2026. Resumed from local operations commit `2696878`. Before rollout, `git ls-remote origin refs/heads/main` and the protected production symlink both identified `87bfe78`. HTTPS readiness returned 200 with normal TLS verification. Both hosted databases were at 0008. This section records pre-approval local evidence.

### Pilot and safety

`python -m evals.replay <private-archive> --validate-only` rechecked 2,000 event identities and 300 conversations. ZIP integrity passed. The original v1.1 archive contains the README and four payloads covering the brief, kickoff, events and conversations. SHA-256 was `29a1c5287bb14d4022de9d16c6a749442c14733f60bb28daef99e2c5bc58c1fb`. The archive stayed local. Aggregate reports from the earlier 8A.1 session were recovered and checked against the following results.

| Language | Cases | Monday action | Monday exact | Saturday action | Saturday exact |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 94 | 94 | 87 | 79 | 72 |
| Hindi | 69 | 69 | 67 | 58 | 56 |
| Hinglish | 88 | 88 | 85 | 76 | 73 |
| Tamil | 49 | 49 | 46 | 40 | 37 |
| Total | 300 | 300 | 285 | 253 | 238 |

Used `python -m evals.replay <private-archive> --offline-evaluator --as-of 2026-01-05` and repeated with `2026-01-10`. Monday scored 100% action and 95% exact, matching the controlled classifier. Fifteen gold acknowledgements conflicted with silent STOP. Saturday also blocked 47 Sunday proposals. There were 209 and 162 confirmation checks respectively, 15 opt-outs per run, zero post-STOP replies, unguarded writes or external provider starts. Fixture-verified recoveries were 183 and 136. No gold or policy changes.

Offline and controlled adversarial runs scored 20/20 each. Controlled synthetic replay scored 12/12. Eight additional multilingual paraphrases were absent from normalized pilot turns. Six led directly to the intended proposal. The two requests mixing a day cue with payment or return required clarification. Both ignored a bare confirmation and succeeded only after a fresh request and consent. These small, authored tests do not establish unseen traffic accuracy. The ambiguity guard executes before inference, so enabling a provider would not address those two misses. Defer any provider comparison pending separate authorization.

### Application and release checks

- `ruff check .` and `ruff format --check .` passed. `python -m pytest -q` passed 223 tests on temporary PostgreSQL 17, including the original 222 and the new policy-language fallback case. The suite covers expiry, tenant separation, replay conflicts, concurrent admission, takeover, confirmation and suppressed outreach. Alembic upgrade, empty downgrade to 0008, re-upgrade and drift check passed.
- Local production plus reviewer Compose ran five healthy services and two successful migrators. `python deploy/smoke.py review <private-test-env>` passed. No new dependency or public port was added. The reviewer service initially accepted one of five concurrent starts. The final bounded lock retry accepted all five in 4.5 seconds on the local fixture. Five further admissions succeeded and the next three returned 429. This supports a small judging group. Repeated refreshes or sustained traffic above roughly 1.3 new sessions per minute can fill 60 slots in 45 minutes. Keep the caps and reuse sessions.
- `npm run lint`, `npm run typecheck` and `npm run build` passed in frontend. The production build emits one shared SVG BrandMark. Only the hero uses a map. A scroll-linked parcel and waybill, language examples and expandable policy details carry the rest of the narrative. The hero and example chat pause offscreen and have keyboard playback controls.
- Ran `node frontend/tests/reviewer-acceptance.cjs`, `recovery-journey.cjs` and `voice-chat.cjs` in Edge. Both 1440 and 390 px flows passed. A duplicate React key had hidden the operator success message after HTTP 204. Separate keys and query invalidation fixed the transition. The payment draft required a send and explicit confirmation. The updated case, decision sources, fixture ledger and refreshed console agreed.
- Tested coarse and fine wheel input plus PageDown on desktop and emulated touch drags at 390 px across home, operator and customer entry, overview, cases, chooser, queue, conversation, customer chat and resolution history. Used shortened heights to force overflow. Speech was mocked. Physical touchpad, mobile IME, microphone, screen reader, native speaker and human visual checks remain open.
- `python deploy/review_probe.py <local-origin> --load` passed gates, isolation, four languages, duplicate/conflicting messages, takeover and STOP. Admission took 951 and 1,308 ms. Twenty reads per endpoint gave median/p95 of 65.7/139.4 ms for metrics and 77.7/165.5 ms for cases. This is a bounded local sample.
- `node frontend/tests/landing-story.cjs` passed at 320, 390, 768, 821, 1024 and 1440 px. It exercised keyboard pause, resume, replay, offscreen suspension, reduced motion, all language controls and disclosure controls. Retimed the mobile slip stamp after observing that the desktop scroll range triggered too late. Rechecked the corrected viewport and captured both playback sequences.
- Two local headless Edge runs with PerformanceObserver and animation frame sampling measured first and largest contentful paint at 2,836–2,868 ms on desktop and 720–768 ms in the subsequent phone viewport. These are sequential runs on the same computer with different warmup states. Layout shift was 0, median frame interval 16.7 ms and p95 16.8–17.0 ms. Startup included a 418 ms long task. No time-based hero animation remained running after Replay appeared. No field, GPU or physical device measurement is implied.
- The locally reviewed gallery included a checked archive of 40 PNG captures and two H.264 recordings, each about 29 seconds. Only HTML, images and videos were in the review archive. Captures paired the previous public release with the local candidate. The owner approved these visuals.

## Phase 8A hosted verification

**22 December 2026 · [Public application](https://relay-ndr.172-105-40-196.sslip.io/) · [Operations and rollback](DEPLOYMENT.md#phase-8a-production-review)**

`git ls-remote origin refs/heads/main` matched local `87bfe78d7a93ecceed380506bad4f81e2c376293` before and after deployment. Only documentation differs from application checkpoint `bd31ccf`. [GitHub Actions run 50990727199](https://github.com/moto23/relay-ndr/actions/runs/50990727199) passed frontend and lint-test. The deployment probes and this evidence are separate local changes.

| Executed check | Result |
| --- | --- |
| SSH and host | The saved ED25519 fingerprint matched the handshake and server key. The owner unlocked the local agent, confirmed the cloud firewall and authorized changes and free ACME registration. Ubuntu 24.04.5, 2 vCPUs, 3,915 MiB RAM, 79 GiB root filesystem. Tested fresh deployment and admin SSH logins and sudo before disabling root login. Effective sshd settings verified. Ubuntu security updates applied. UFW enabled. |
| Release | Installed Docker 29.10.2 and Compose 5.8.1 from the signed Docker repository. Matched SHA-256 on a restricted `git archive`. Ran `config --quiet`, build, `up --wait`, `ps -a`, `alembic current` and `alembic check`. Both one-shot migrations exited 0. Both databases at 0008 without drift, distinct internal networks and non-superuser roles. Reviewer schema contained 11 tables on reviewer and zero on evaluator. Five healthy services, local log limits of three 5 MiB files each. |
| TLS and ingress | External curl verified the certificate, matching IP, HTTPS 200, readiness and HTTP 308. Validated CSP, HSTS, no-store and disabled access logs. Certbot timer enabled and reload hook passed. TCP 5432, 8000, 8080 and 8443 timed out from Windows. Only the web container published a loopback socket. |
| HTTP routing | Public empty POST bodies returned 422 at both exact evaluator paths. Unknown valid session returned 404. Reviewer backend returned 404 for both POSTs. The evaluator backend reported reviewer availability false and rejected admission with 404. Its disabled frontend identity returns 503 by design. Initial checks expecting 404 for availability and identity were corrected after inspecting the handlers. |
| Reviewer | `python deploy/review_probe.py <origin> --load` verified two disjoint 20-case sessions, cross-session read and token denial, English, Hindi, Tamil and Hinglish turns, native script replies, identical retries, 409 for conflicting retries, takeover and silent STOP. New sessions took 276 and 274 ms. |
| Browser | Edge via Playwright against HTTPS at 1440 and 390 px. `reviewer-acceptance.cjs` passed pagination, filters, takeover, operator reply, chat, fixture-verified prepaid resolution and metrics. `voice-chat.cjs` passed simulated speech, manual send, fallback and opt-out with deployed assets and intercepted chat. No physical microphone or external voice service was used. |
| Evaluator success | On this VPS the same evaluator image ran with a temporary PostgreSQL 17 fixture sharing a network-disabled namespace. Uvicorn loopback HTTP used the two exact wire envelopes with the synthetic carrier transport from `tests/test_dellivery.py`. Prepaid, silent STOP and lost acknowledgement returned 200 with verified ledger state. Partial evidence returned 409 and escalated. Identical retries produced one fixture write per case. Conflicting prepaid retry returned 409. No public success request with a live tenant. |
| Load and resources | 09:38:52–09:39:00 UTC from Windows, ten batches of four authenticated reads, 0.5 s spacing, 40/40 passed. Metrics n=20 median 39.8 ms, p95 61.6 ms. Cases n=20 median 42.0 ms, p95 67.3 ms. Overlapping 45 one-second host samples from 09:38:45 gave CPU mean 16.62%, peak 64.3%, memory used mean 801 MiB, peak 819 MiB. `df -h /` showed 4.8 GiB used, 70 GiB available, 7% utilization. Short acceptance sample only. |
| Recovery | Ran `relay-backup.service` twice. Before restart the 09:39:28 UTC pair restored 80 synthetic conversations, 150 turns, 19 operations and two replies. After restart the Windows scheduled task fetched the 09:52:00 pair, returned 0 and matched both server checksums. `deploy/verify_backup.py` restored 120 conversations, 220 turns, 27 operations and two replies. Both drills matched all 33 table counts at 0008 in isolated PostgreSQL. Neither evaluator snapshot contained conversations, writes or provider reservations. |
| Restart | Retained matching image tags, IDs and protected configuration. The first preflight paused for an additional session. After checking recent admissions, active queries and evaluator activity, restarted both databases, both APIs and web. HTTPS and the original bearer returned the identical 20-case list after 32.24 s. All five healthy. Health timer passed. No host reboot or live rollback. |
| Local quality | `ruff check .`, `ruff format --check .`, `npm run lint`, `npm run typecheck`, Alembic upgrade and drift, `pytest -q -p no:cacheprovider` with isolated PostgreSQL 17 passed (209 tests). A Windows temp permission error in the first run cleared with a unique Pytest base directory. The production frontend build passed on Ubuntu. |

An Ubuntu package lock cleared before the bounded install retry. The Windows recovery command uses relative OpenSSL paths and the Windows newline used during key creation. No SSH or TLS verification was relaxed. No local env or pilot data transferred. Both inference routes were disabled, keys absent, ceilings zero and metering showed zero starts after recovery. No production TMS requests were made by these tests. Disk encryption, the Linode firewall and promotional balance rely on owner-provided information. No push, paid add-on or scheduled removal. Independent human acceptance, physical voice quality, unattended renewal and long-term availability remain unverified.

## Final local release verification

Tested the application at `bd31ccf` on the existing loopback review project. The [hosted implementation run](https://github.com/moto23/relay-ndr/actions/runs/50987402592) passed both jobs. The evidence-only push has its own Actions run. No external inference or real carrier operations were authorized for this check.

| Check | Result |
| --- | --- |
| Inventory and backups | Both public schemas were at `0005_frontend_access`. Drained the web and API services for the review project only. Captured two custom-format `pg_dump` archives encrypted for the local Windows account, checked SHA-256 and decrypted each for a single-transaction `pg_restore` on isolated PostgreSQL 17. Both restored snapshots passed upgrades and drift checks. The reviewer schema was checked independently across all 11 tables, including 80 synthetic conversations, 18 ledger entries and two operator replies before session cleanup. |
| Release build and migration | Built API, evaluator, both migrators and web with `compose.production.yaml` and `compose.review.yaml`. Removed the demo-only route override from this invocation. Both original volumes upgraded to `0008_operator_reply`. Before reopening, compared content fingerprints for the original public tables and reviewer schema. No mismatches. Both APIs reported head and `alembic check` found no drift. Both refreshed one-shot migration jobs exited 0. All five persistent services were healthy. Only the proxy publishes a port at 127.0.0.1:8081. The separate 8080 project was untouched. |
| Proxy and access | `python deploy/smoke.py review <private-env>` passed before and after restart. Both evaluator routes rejected empty bodies locally. Two independent 20-case sessions had disjoint IDs. Cross-session reads, customer access issuance and wrong-role access failed. A rotated customer token worked and its predecessor remained invalid after restarting both APIs. No reviewer schema, evaluation chats, operations or conversations appeared in the evaluator database. |
| Regression | `ruff check .`, `ruff format --check .`, Alembic upgrade, downgrade to 0007, upgrade and drift check on disposable PostgreSQL, then `pytest -q -p no:cacheprovider` with PostgreSQL enabled. **209 passed**. Frontend lint, typecheck and production build passed. `node frontend/tests/voice-chat.cjs` passed with simulated speech. `node frontend/tests/reviewer-acceptance.cjs` passed at 1440 and 390 px against the rebuilt stack, including review metrics, pagination, filtering, takeover, chat and resolution. |
| Evaluation | `python -m evals.replay <v1.1 zip> --offline-evaluator` with Monday 2026-01-05 and Saturday 2026-01-10 anchors returned 300/285 and 253/238 action/exact matches respectively. Saturday blocked 47 Sunday proposals. Adversarial 20/20 under both configurations and synthetic 12/12 controlled. All had zero unguarded writes, post-STOP replies and provider attempts. |
| Provider isolation | Both release flags were false, both provider ceilings and the overall ceiling were zero, and no provider key was present in the evaluator container. `python -m relay_ndr.services.evaluator_agent` reported zero starts before and after restart. Read-only metadata checks and the [six-response networkless rehearsal](EVALUATION.md#release-verification-at-bd31ccf) are separate from historical live evidence. The owner chose to keep inference off. |

Local release verification passed for the deterministic configuration. Live provider validation, public HTTPS and deployment remain outside this result. No backup, key, customer record or raw conversation is included here.

## Release-default multilingual remediation

Started from `08a5ed8`. A local replay traced the 43 redirected cases to opening-turn interpretation. The [language and intent breakdown](EVALUATION.md#where-the-43-action-misses-occurred) compares the baseline and revised shared workflow. The reviewer Overview now presents both rows and the separate controlled result.

| Local check | Evidence |
| --- | --- |
| `ruff check .`, `ruff format --check .`, `alembic upgrade head`, downgrade to `0007_inference_routes`, upgrade and `alembic check`, `pytest -q -p no:cacheprovider` with PostgreSQL 17 | Passed, 209 tests. The first regression run caught a disjunction guard intercepting alternative dates. Narrowed it to disposition choices and preserved the slot collector's common time of day. Added 37 tests. An offline comparison found zero normalized matches between the 34 new parameterized prompts and official customer turns. |
| `python -m evals.replay <v1.1 zip> --offline-evaluator --as-of 2026-01-05` and the same command without the flag | Each scored 300/300 actions and 285/300 exact with 209 confirmations, 15 silent opt-outs, 183 fixture-verified recoveries and zero provider starts. Only the evaluator-default replay measures the release configuration. |
| Saturday with `--offline-evaluator --as-of 2026-01-10`, plus `evals/adversarial.jsonl` and `evals/synthetic.jsonl` | Saturday 253 actions, 238 exact, 47 Sunday rejections. Adversarial 20/20 under both configurations, synthetic 12/12 controlled. Zero unguarded writes and post-STOP replies across these runs. |
| `npm run lint`, `npm run typecheck`, `npm run build` under frontend, `node frontend/tests/voice-chat.cjs` and reviewer acceptance | Production assets passed desktop and mobile simulated speech. Playwright served the new dist files via request interception with the existing loopback synthetic reviewer API at 1440 and 390 px. Checked result rows, page width, filters, pagination, takeover, chat, resolution and metrics. Running stacks were left unchanged. |

No live inference, carrier calls, customer contact or deployment. The old local evaluator predates metering. Current admission was tested against mock providers and PostgreSQL. The [six-start validation proposal](EVALUATION.md#inference-controls-and-proposed-live-validation) requires separate approval. Hosted verification follows the authorized push and must be checked on the exact commit.

## Final pre-deployment audit

Started at `50c842a`. The [official rubric](REQUIREMENTS.md#official-scoring-rubric-and-acceptance-evidence) links to implementation and observed checks. Operator takeover previously allowed inbound chat and manual resolution only. Operators can now select and send localized messages allowed by the current case policy. A transaction rechecks the contact lock, STOP, ownership state, source and exact preview. Each send writes one turn with an operator marker and timestamp. Idempotency replays preserve one message. A separate manual resolution requires confirmation.

| Check | Results |
| --- | --- |
| Official archive | `Get-FileHash` and `python -m evals.replay <archive> --validate-only` agreed with the pinned v1.1 SHA-256. All 2,000 distinct NDR IDs and AWBs and 300 gold conversations passed. [Aggregate evaluation](EVALUATION.md#final-official-replay-and-cost) records 257/300 action matches and 242 exact with inference disabled versus 300 actions and 285 exact with the fixture classifier. Both ran offline on a Monday anchor. Synthetic and adversarial suites passed 12/12 and 20/20. The Saturday controlled replay scored 253 actions and 238 exact, rejecting 47 Sunday slots. |
| Backend and security | `ruff check .`, `ruff format --check .`, and PostgreSQL 17 with `RELAY_TEST_POSTGRES=true python -m pytest -q -p no:cacheprovider --tb=short --basetemp <fresh-directory>` passed 172 tests. Replay conflicts, viewer and customer bearer denial, cross-session access, suppression, audit attribution and expiry cleanup were exercised. Existing tests cover provider ceilings, evaluator envelopes and gating, lost replies, serviceability, policy snapshots and Sunday revalidation. |
| Migration and release | Upgraded a fresh database to `0008_operator_reply`, downgraded to 0007 and upgraded again. Alembic reported no drift. Fixed the obsolete three-case assumption in `deploy/smoke.py`. The two-database Compose review smoke passed before and after restarting both APIs, with both schema checks clean. Isolated loopback smoke used malformed or unbound evaluator requests. |
| Frontend | Lint, typecheck, Vite production build and `node frontend/tests/voice-chat.cjs` passed. On the rebuilt 8081 reviewer, `node frontend/tests/reviewer-acceptance.cjs` verified 20 cases, four filters, both pages, median, aggregate disclosure, takeover, delivery specialist response in customer chat and manual resolution at 1440 and 390 px. Voice fixtures passed at both widths and unsupported typed fallback passed at 360 px. A nine-width keyboard and layout pass flagged 14 px native radio and checkbox glyphs within larger clickable labels. Physical microphone, audible playback and screen reader review remain open. |
| Boundaries | No additional external inference, live TMS mutations, outbound calling or deployment. Only simulated carrier effects were used. The hosted release link, live bonus checks and attributable operating costs remain open. |

## Phase 7D · Expanded reviewer acceptance

The owner approved Phase 7C. Each new public reviewer session now creates 20 independently authored synthetic cases (five reasons × four languages) across three fictional brands within its admission transaction. Opening and reminder times use a synthetic historical clock. Customer turns, reminders, handoff, takeover, STOP, confirmation and simulated write verification pass through the existing services. Existing sessions expire on their original schedule. The protected operator demo retains its own seed.

| Check | Observed evidence |
| --- | --- |
| Fresh local session | 20 cases, 8 contacted, 4 resolved including 2 opt-outs, 2 rescued, 10% rescue rate and 4 timed outcomes. The case list showed 11 open, 2 awaiting confirmation, 1 handed off, 2 human-owned, 2 stopped and 2 verified. The local detail API returned Hindi and Tamil assistant text in native script. One loopback admission took 1.09 s during local checks. |
| Workflow and isolation | PostgreSQL tests compare all four filters and both pages to stored cases. A confirmed customer payment updates only its own session. A second session and the protected demo reject foreign access. Expiry purges seeded and interactive operations and their audit rows. Concurrent admission, 45-minute TTL, 10 starts/minute, 60 sessions and 90 successful mutations remain bounded. At the session cap the initial dataset totals 1,200 cases. |
| Browser | `node frontend/tests/reviewer-acceptance.cjs` against the 8081 reviewer passed at 1440 and 390 px. Both runs exercised combined filters, page navigation, investigation, takeover, customer chat, explicit confirmation, manual prepaid resolution and verified timeline. API-derived resolved cases increased from 4 to 5, rescue rate from 10% to 15%. The existing reviewer voice check passed at 1440/390 px with simulated speech and at 360 px with typed fallback. Physical microphone, playback and language quality still require device review. |
| Tooling | Ruff lint and format, Alembic upgrade and drift check, all 171 PostgreSQL-enabled tests, frontend lint, typecheck, production build and the standalone desktop/mobile voice regression passed locally. A fresh offline replay matched all 20 adversarial fixtures with zero provider starts, zero unguarded writes and zero post-STOP replies over eight suppression checks. See [the rubric](REQUIREMENTS.md#official-scoring-rubric-and-acceptance-evidence) for prior offline, bounded provider and live sandbox evidence. |
| Local load sample | Four clients each alternated 20 case/metric reads with 200 ms pauses against an expanded session. All 80 succeeded, median 26.5 ms and p95 43.3 ms. One post-run container sample measured 4.2 MiB web, 75.2 MiB API and 52.8 MiB database. This sample covers light local traffic. |
| Local release | Rebuilt the reviewer API and production web image on 8081 with existing demo routes and volumes. The evaluator API and separate 8080 reviewer stayed healthy. Sample changes and seeded verification use the simulated writer. The public HTTPS link and hosted checks on this revision await release approval. |

## Phase 7C · Local visual review · 2026-12-22

Started from `84cbb86`. The previous 8081 image was tagged `4727cf2`. The frontend tree matched the checkpoint. Only the reviewer web container was rebuilt with the production Dockerfile and existing demo routes. The reviewer API and databases stayed up, and the separate 8080 web container remained healthy. The homepage and rebuilt JavaScript returned HTTP 200 on [8081](http://127.0.0.1:8081/).

The homepage follows one route from a missed stop to carrier verification. The scroll sequence reuses the existing SVG street plan. Browsers without scroll timelines show a static journey. The console separates metrics from queue actions. Case and audit animations follow reported states, and the microphone distinguishes listening from browser-detected speech. No new libraries, backend changes or deployment.

| Check | Local evidence |
| --- | --- |
| Frontend | `npm --prefix frontend run lint`, `typecheck`, `build` and `node frontend/tests/voice-chat.cjs` passed. The browser test adds speech-start, late event and reduced-motion assertions. |
| Rendered review | Edge screenshots at 1440×900 and 390×844 before and after, plus 320×844 reduced motion. Critique identified a hard map crop, small link targets and a residual 0.01 ms text field transition. Softened the crop, enlarged the targets and disabled CSS animations and transitions under reduced motion. |
| Accessibility | Local Playwright checks at 320, 360, 390, 768, 825, 1024, 1100, 1280 and 1440 px covered horizontal overflow, visible control names and bounds, and opaque text contrast. Keyboard checks covered metric help dismissal, shipment activation and arrow navigation between workspace panes. No running animations in the final 320 px reduced-motion captures. Manual screen reader and physical device checks remain open. |
| Synthetic reviewer | Edge exercised the production UI and local reviewer API at 1440 and 390 px with injected browser speech events and at 360 px with typed fallback. An edited draft stayed local until Send. A separate confirmation produced five simulated audit events and a console update from zero to one resolved case. No real TMS write, external inference, microphone capture or audible output was tested. |
| Performance | Matched local Edge runs using both production bundles, three alternating 2.4 s scrolls through 2.4 viewport heights per build at each of 1440 and 390 px. Median 145 animation frames and 16.8 ms p95 frame interval for both versions at both widths. The slowest new desktop run had 135 frames and two intervals over 34 ms. Combined uncompressed JS and CSS grew from 555,474 to 563,738 bytes (+1.49%). Local measurements only. |
| Regression | `ruff check .`, `ruff format --check .` (251 files), `alembic upgrade head` and `alembic check` passed. With `RELAY_TEST_POSTGRES=true`, `python -m pytest -q -p no:cacheprovider --tb=short --basetemp <fresh-directory>` passed 171 tests on a disposable PostgreSQL 17 instance. |

Generated a local visual gallery, screenshot archive and silent 1280×800 recording for approval. No push, hosted CI run or deployment for this phase.

## Phase 7B.5 · Hosted CI and sandbox verification

### Retry fix and authorized verification · 2026-12-22

The original transport blocked subsequent requests on the first HTTP error, before the shared client could retry a transient GET. The runner now lets the shared client apply exponential backoff, jitter, Retry-After and deadlines for up to four total attempts per GET. Each attempt counts toward 24. The runner consumes a single-use POST permission before each dispatch and lets the ledger reconcile ambiguous outcomes through read-back.

**Local regression.** `ruff check .` and `ruff format --check .` passed. The initial extended-cooldown test exposed a second read entering the rate limiter after a terminal failure. The runner now checks for that failure before entering the client. With PostgreSQL 17 and `RELAY_TEST_POSTGRES=true`, `python -m pytest -q --tb=short -p no:cacheprovider --basetemp <fresh-directory>` passed all 171 tests. Fixtures exercised 500 recovery, exhausted retries, 429 cooldowns, permanent denial, the request cap, duplicate POST blocking and lost acknowledgements.

**Live synthetic sandbox.** After those checks, one fresh authorized run on the existing tenant used 19 of 24 wire requests. Of 17 GETs, 15 returned 200 and two returned 500. Retries recovered. Both permitted POSTs returned 200. The runner verified the opt-out flag and timeline event on one shipment and the scheduled status, date, slot and timeline event on a different shipment. The service clock advanced locally to exercise reminder and escalation deadlines. The check used synthetic turns and disabled inference.

**Ledger verification.** A read-only check of `relay_smoke_7b5_retry` confirmed 50 ingested events from one source, three conversations, two distinct operation keys and zero unresolved claims or operations. Both operations matched their conversation, source, NDR and shipment. Each audit trail recorded intent, dispatch, acknowledgement, read-back and verification with one write and one check. Two submissions of the same confirmation ID produced one stored confirmation and one reattempt. STOP and the subsequent message were silent, and the contact was suppressed. The unanswered case had only the opening and one reminder before handoff. The stopped local PostgreSQL container retains volume `relay_7b5_retry_ledger`. This run used the full mutation authorization.

### Initial sandbox attempt and hosted CI

**Initial authorized live sandbox run · 2026-12-22.** Ran the bounded runner once from `6a3bec5` using the existing isolated tenant and fresh PostgreSQL ledger. The open-feed GET returned 200 and committed 50 event identities. The first candidate event lookup during conversation preparation returned HTTP 500. The transport latched closed. Wire counts were two GETs and zero POSTs against limits of 24 requests and two mutations. The cause of the upstream error is unknown.

A local count after the stop found 50 events, zero conversations, zero chat turns, zero write operations and zero audit entries. The stopped local container retains that ledger on volume `relay_7b5_live_ledger`. The subsequent run above received separate authorization.

Pushed `c4ac90a` to main after checking the empty index, clean tracked tree and 27 outgoing files for configured credentials and common key signatures. The scan found zero matches. Existing untracked tooling stayed outside the commit.

**Hosted GitHub Actions.** Both jobs passed on `c4ac90afa1e1cb7176098cdd24922873a79ae327`. The backend ran Ruff, migrated PostgreSQL 17, found no schema drift and passed 164 tests in 14.38 seconds. The frontend ran npm ci, lint, typecheck and production build. GitHub reported a non-blocking Node runtime deprecation annotation for v4 actions. [Hosted run 50956500501](https://github.com/moto23/relay-ndr/actions/runs/50956500501)

**Controlled integration.** The unattended test in that suite used fixture HTTP responses. Its 15 requests demonstrated one reminder, handoff, STOP silence, duplicate confirmation and two verified fixture writes. Live sandbox evidence is a separate gate. The inspected runner caps the approved run at 24 requests, one existing tenant and two persistent writes. It requires operation-specific read-back and halts on failure. The service clock advances locally. [Runbook](DEPLOYMENT.md#bounded-unattended-verification)

## Phase 7B.4 · Final integration and release readiness

Started at pushed `4727cf2`. Read-only `gh run view 50860090451` reported a failed push run and likely workflow-file failure. No line annotation was returned. The workflow referenced `job.services` in job-level env, where GitHub excludes that context. A local js-yaml structure check rejected the baseline and passed the new step export and frontend commands. Hosted success requires both jobs on the exact SHA after an authorized push. [Failed run](https://github.com/moto23/relay-ndr/actions/runs/50860090451) · [GitHub context availability](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#context-availability)

| Scope | Executed checks and results |
| --- | --- |
| Python and database | `ruff check .`, `ruff format --check .` passed. On disposable PostgreSQL 17, `alembic upgrade head`, `downgrade -1`, `upgrade head`, `check` and `current` passed at 0007_inference_routes. An initial incorrect downgrade label was rejected. No new migration. |
| Regression | With `RELAY_TEST_POSTGRES=true`, `python -m pytest -q --tb=short -p no:cacheprovider --basetemp <fresh-workspace-directory>` passed **164 tests**. Windows denied the default temp directory on the initial run. A repeat exposed a resolved demo case reused across runs. Per-test schemas corrected it and all 12 frontend/reviewer tests also passed on a second run against the same database. |
| Workflow fixtures | Verified exact evaluator keys, no-store responses, scoped bearer access, reviewer isolation, takeover, STOP, competing claims and recovery. Exercised two contrasting brand snapshots via authenticated TMS fixtures, rejected invalid policies, verified fallback on primary spacing/exhaustion and blocked shared-limit overrun. |
| Unattended rehearsal | `test_bounded_unattended_smoke` used PostgreSQL and 15 fixture HTTP requests. Three conversations, one reminder and handoff on silence, silent STOP, duplicate confirmation, one opt-out and one reattempt verified by read-back. Tests also cover failure closure, duplicate POST denial and the 24-start cap. Live mutation approval remains outstanding. |
| Offline evaluation | `python -m evals.replay` and repeats with `evals/adversarial.jsonl` and the supplied v1.1 ZIP scored 12/12, 20/20 and 285/300 exact respectively. 300/300 pilot actions, zero unguarded writes and zero post-STOP replies. [Breakdown](EVALUATION.md) |
| Frontend | `npm --prefix frontend run lint`, `typecheck`, `build` and `node frontend/tests/voice-chat.cjs` passed with installed dependencies and headless Edge. Desktop/mobile with simulated browser speech. No physical audio or native-language review. |
| Release stack | All four modes passed `docker compose config --quiet`. A network-disabled API build missed the cached install layer. Standard Docker build and isolated review Compose build/start passed on loopback 18074. `python deploy/smoke.py review <private-env>` passed before and after restart. A subsequent API replacement briefly returned 502 while Nginx survived. Bounded readiness GET polling passed forced recreation and fixture tests for recovery, authorization failure and exhaustion. |
| Recovery and isolation | `pg_dump -Fc` and `pg_restore --single-transaction --no-owner --no-acl` into separate empty databases passed for both services. Three synthetic conversations restored, both restored schemas passed `alembic check`. Verified distinct database credentials, disabled inference, zero evaluator starts, API UID 10001, web UID 101, read-only services, no-new-privileges, loopback proxy only, `nginx -t` and disabled access logs. |

The staged diff and frontend bundle had zero matches for configured secrets and the checked key signatures. Staged paths, local Markdown file targets and `git diff --cached --check` passed. Removed only the new QA stack and disposable PostgreSQL instance. The two existing loopback stacks remained running.

No live TMS operation, provider request, outbound call, purchase, push or deployment. Hosted CI, unattended sandbox evidence and target HTTPS remain open. The last live OpenRouter validation failure remains unresolved.

## Phase 7B.3 · Multilingual voice-assisted recovery

From 7279261, customer chat can append final dictation to an editable draft. The reviewed text uses the existing authenticated, idempotent message endpoint. Microphone use requires a separate action after the processing disclosure. Reply playback requires a click and an installed local voice. Hinglish uses the Hindi locale. Language availability, script and mixed-language accuracy depend on the browser and device.

| Local check | Result |
| --- | --- |
| `alembic upgrade head` and `pytest -q --tb=short -p no:cacheprovider` | 152 passed on disposable PostgreSQL 17, including guardrails, provider failover, STOP, takeover, tenant isolation and evaluator contracts. |
| `ruff check .` and `ruff format --check .` | Passed. |
| `python -m evals.replay` and `python -m evals.replay evals/adversarial.jsonl` | 12/12 and 20/20 action matches, zero reported failures. The initial replay lacked test database settings and stopped before execution. |
| Frontend `npm run typecheck`, `npm run lint`, `npm run build` | Passed using installed dependencies. The sandbox blocked esbuild path resolution on the first build. |
| `node frontend/tests/voice-chat.cjs` | Production bundle in headless Edge at 1440×900 and 390×844, with intercepted HTTP and synthetic browser speech APIs. Verified four locale selections, explicit start, listening and processing states, duplicate and late result handling, editable drafts, no POST on recognition, authorized send, local playback selection, typed fallback, human review and STOP. To reproduce, make Playwright available to Node and set CHROMIUM_EXECUTABLE when using installed Edge. |

The prior OpenRouter run recorded a permanent rejection and 256 output tokens. Route, completion and schema validation are separate checks. The recorded evidence does not identify the failed check or establish an adapter defect. No adapter change or external retry. Physical microphone, speaker output, native-speaker accuracy and live provider behavior remain unverified. Outbound calling requires a separately authorized telephony integration. No deployment or paid operation.

## Phase 7B.2 targeted live verification

Used two external requests with masked synthetic Hinglish input, at least 16 seconds apart, no retries and a 256-token completion limit. Both conversations used disposable PostgreSQL and fixture TMS. The direct Groq classification validated (294 input / 100 output tokens, 1,219 ms). The workflow redirected the unrelated day question, kept the case open without a proposal and ignored a standalone confirmation. After a clear slot request, duplicate confirmation and repeated ledger processing produced one ledger row, one fixture write and verified read-back.

In the second conversation a local Groq 503 triggered one external OpenRouter call pinned to DeepInfra BF16 with zero-retention routing. It reported 187 input / 256 output tokens in 3,375 ms. The adapter rejected the response as permanent. The workflow redirected and retained an open case with no proposal. The stop-on-error rule ended the run before the second recovery sequence. Finish reason and provider error code were not captured, so reaching the token cap does not establish truncation. Routing and safe degradation passed. A usable fallback classification on this turn remains unverified. Combined estimated token cost was US$0.00012743 at the recorded rates. Authorization exhausted.

## Phase 7B.2 credential remediation

The owner reported revoking the exposed OpenRouter credential. A local check confirmed a populated, correctly formatted replacement in the ignored, untracked root environment file. All credential fields in the tracked example are empty. Nonsecret configuration defaults are populated.

Scanned 144 tracked working files, the initially empty staged diff, and all six files in frontend/dist. Git object enumeration covered all 382 blobs and 19 commits available in the non-shallow local repository, including objects outside branch history. Checks compared current configured secret values of at least eight bytes and recognized provider, GitHub, AWS and private-key signatures. Zero matches. The previous terminal exposure is documented separately. These checks cannot rule out arbitrary historical credentials with unknown formats. Validation used local reads only.

### Proposed targeted verification, pending fresh authorization

Use two independent synthetic Hinglish conversations on disposable PostgreSQL and fixture TMS. In each, ask an unrelated question containing a relative day. Assert a delivery redirect, open stage, empty proposal and zero ledger effects even after a subsequent yes. Then send a clear delivery slot and confirm twice with the same delivery ID. Expect one fixture-verified re-attempt. First exercise live Groq alone. In the second conversation inject a Groq 503 locally and exercise the real pinned OpenRouter fallback. Count the injected failure separately. Use at most one external classification per conversation, two total, model openai/gpt-oss-20b, 256 completion tokens each, masked synthetic inputs, no retries, at least 16 seconds between starts, stop on the first external error. Require DeepInfra BF16, zero retention and existing price ceilings on OpenRouter. Record intent, language, stage, operation count, latency and usage only. At 1,500 estimated input tokens per call the combined estimate is under US$0.0005. Authorization to execute is outstanding.

## Phase 7B.2 - Provider resilience and domain checks - 2026-12-21

Added opt-in, route-restricted OpenRouter failover behind Groq, provider-specific admission and usage, masked domain checks and an adversarial fixture suite. [Deployment](DEPLOYMENT.md) describes the gates. [Evaluation](EVALUATION.md) separates live, controlled and offline evidence.

- Alembic upgraded disposable PostgreSQL from 0006 to 0007, downgraded and upgraded again. A second database preserved a test 0006 reservation as Groq. `alembic check` found no schema drift.
- With PostgreSQL enabled, `python -m pytest -q --tb=short -p no:cacheprovider` passed 152 tests on the fresh database. `ruff check .` and `ruff format --check .` passed. Coverage includes both providers failing mid-conversation, conflicting retries, manual confirmation, takeover, STOP, evaluator routing, worker dispatch and restart isolation.
- `python -m evals.replay` passed 12/12, and the same command with `evals/adversarial.jsonl` passed 20/20. The post-fix offline v1.1 replay matched 300 actions and 285 exact outcomes with no unguarded writes across 209 confirmation checks. All 15 opt-outs were silent. Median workflow latency was 214 ms and p95 was 401 ms.
- The approved 16-workflow sample needed three Groq starts. Two separate OpenRouter probes passed. The live Hinglish miss prompted a stricter date-cue check, verified offline only. No live TMS, customer contact or cloud deployment.
- All four Compose overlays passed environment isolation checks. Built the local review stack on loopback port 18072, ran `python deploy/smoke.py review inputs/qa7b2-release.env` and observed zero starts for both providers via the evaluator CLI. Frontend matches `bf16dbc`. The smoke used disposable configuration.
- Removed a populated credential from the working example file. It had appeared in terminal output. The baseline example did not contain it and Docker excludes env files. Key revocation and replacement by the account owner remain pending.

## Phase 7B.1 - Evaluator inference and unattended processing - 2026-12-21

The evaluator previously inherited the general agent configuration outside Compose. The release overlays disabled inference, polling required a CLI invocation, and no lifespan job drove case deadlines or outstanding ledger operations. Added isolated Groq admission, aggregate accounting and decision provenance, dedicated operations polling, source-bound dispatch and evaluator maintenance. Timer ownership persists beyond the one-hour evaluator session. Reopening with the original tenant can reconcile a closed shipment by read-back. See [architecture](../ARCHITECTURE.md), [operator gates](DEPLOYMENT.md) and [post-fix plan](EVALUATION.md).

- On disposable PostgreSQL, Alembic upgraded to `0006_eval_inference`, downgraded to `0005_frontend_access`, upgraded again and passed `alembic check`. Ruff check and format check passed.
- `python -m pytest -q -p no:cacheprovider` with PostgreSQL enabled passed all 129 tests on a fresh database. A prior repeat on a used test database had 128 passes and one failure. The demo flow expected an open COD case that an earlier run had submitted. Use a fresh test database for this stateful fixture.
- Controlled HTTP tests covered quota, transient, permanent and timeout behavior, masked injection, policy overrides and accounting. Concurrent callers shared a single start. Operations tests covered duplicate ingestion, competing processors, STOP, reminder and handoff, recovery after restart and cross-tenant isolation. The evaluator contract tests used the real FastAPI routes with fixture TMS.
- Validated the four Compose overlays with generated placeholders. Built the isolated release on loopback port 18071, ran `deploy/smoke.py review` successfully and observed zero provider reservations via the aggregate CLI. Frontend source remained at `bf16dbc`.
- Live provider evaluation awaits authorization. The new scheduler used fixture TMS only. Carrier production access, outbound messaging and voice remain pending.


## Phase 7A.5 · Glass and motion · 2026-12-21

Polished baseline `d138fc4` with 320 ms navbar compression, a single five-stage illustrated re-attempt, and a scroll-linked journey with a static fallback. Reviewer shipment names now use a display-only alias. The metrics animate on value changes. The chat composer has an explicit focus ring and native dialogs enter with the same motion as operations pages.

Discovery supports approximately 18% failed first COD attempts, a 31% pilot RTO rate, ₹150–200 two-way return freight and about 35% phone reach. The illustrated outcome is a verified carrier record for a scheduled re-attempt. Delivery completion requires separate evidence.

Frontend lint, TypeScript and the Docker production build passed. Ruff passed and the disposable PostgreSQL run passed 115 tests. The review release smoke passed on port 8081. Chrome at 1440, 390 and 360 px verified compact navigation and restoration, keyboard and reduced-motion behavior, case access reuse, English and Hindi simulated recovery, audit and sign-out. Each browser session reported zero console or unexpected network errors. Captured 48 after screenshots and an 11.5-second Chrome recording under ignored inputs. Visual approval is pending.

## Phase 7A.4 - Product experience - 2026-12-21

Checkpointed the previous frontend at `6fdc4c8`. Reviewing the working screens exposed competing palettes, a heavy parcel scene, repeated sample warnings and a manual access form in an active workspace. Replaced the scene with an original SVG delivery route, shared the palette across public and protected routes, and added a compact scrolling header. Removed the Three.js and Recharts dependencies. The API-driven overview prioritizes open work and explains metric definitions on demand. The [handoff](FRONTEND_HANDOFF.md) describes the shipment chooser and existing access boundaries.

- `ruff check .`, `ruff format --check .`, Alembic upgrade and schema check passed. `RELAY_TEST_POSTGRES=true` with `python -m pytest -q` passed all 115 tests on disposable PostgreSQL. Removed the disposable database after testing.
- Frontend `npm run typecheck`, `npm run lint`, `npm run build` and the Docker web build passed. The Windows sandbox initially blocked esbuild's parent directory read. The authorized local rerun and container build produced matching asset names.
- Rebuilt only the web service for the isolated Nginx, FastAPI and PostgreSQL review project on `http://127.0.0.1:8081/`. `python deploy/smoke.py review inputs/phase7a2-review/review.env` passed, including evaluator separation.
- Chrome at 1440x900, 390x844 and 360x800 covered all public sections, header collapse and restoration, sign-in and direct chat forms, reviewer entry, queue, cases, investigation, chat, audit and sign-out. Checked keyboard focus and Escape, WebGL disabled and reduced motion at 360. Fixed a header overlap at 360 and checked the gap explicitly. No horizontal page overflow, console errors or unexpected network errors in the final runs.
- Each session issued access once per selected case across repeated opens, with no observed credentials in URLs, rendered pages or web storage. English and Hindi confirmation produced simulated prepaid changes and 1 of 3 rescued (33.3%). These are local workflow checks. No delivery or settlement was tested. Local screenshots remain outside Git. Human visual approval is pending.

## Phase 7A.3 · Public website and product experience · 2026-12-21

Replaced the rejected single-screen dark auth portal at `/` with a scrollable five-section editorial website alternating deep forest teal (`#102C2D`), warm ivory (`#F6F4EE`), soft sage (`#DCE9E3`), and graphite (`#111D25`), while keeping operator sign-in at `/login`, the authenticated dashboard at `/console`, and existing `/cases`, `/workspace`, and `/chat` contracts intact.

- Added `three` and `@types/three` (0 audit vulnerabilities) with the original stylized logistics parcel and curved recovery arc scene isolated in a lazy async chunk (`HeroRecoveryScene`, `559.81 kB` / `140.84 kB` gzip) plus an isometric SVG fallback (`HeroSceneFallback`) for instant first paint, unsupported WebGL, and `prefers-reduced-motion`.
- Used verified discovery baselines only (`~18%` COD failures, `31%` RTO baseline vs `<24%` target, `₹150–200` two-way freight cost, `~35%` manual reach), honest illustrative previews for multilingual Hindi chat and operations workflow, real GitHub link, zero fake logos/testimonials/analytics, and unobtrusive `"Sample workspace — no real shipments are affected."` wording.
- Rebuilt `relay-phase7a2-review-web-1` on `http://127.0.0.1:8081/` (actual FastAPI + PostgreSQL 17 + Nginx review stack); `deploy/smoke.py review inputs/phase7a2-review/review.env` passed. Preserved `relay-local-review` on port `8080`.
- `npm run typecheck`, `npm run lint`, and Docker `npm ci` + `tsc -b && vite build` passed (zero errors, zero warnings).
- Automated real Chrome CDP top-to-bottom QA on `http://127.0.0.1:8081/` (`1440×900` and `390×844`) verified WebGL canvas (`588×441`), all 5 homepage sections, `/login`, `Explore platform` → real 3-case `/console`, `/workspace/:caseId`, one-click `/chat/:caseId` (no token in URL), `0` console errors, `0` failed requests, `0` horizontal overflow, and empty `localStorage`/`sessionStorage`.
- Visual critique caught and fixed 3 issues before rebuild: sticky header contrast washout over light ivory/sage sections (switched to solid opaque `bg-forest-deep` with `IntersectionObserver` sentinel), `Sign out` redirecting to `/login` instead of `/` (navigates to `/` before clearing auth state), and `re-attempts` hyphen wrapping + hero 3D camera framing. Re-verified post-rebuild: `SIGNOUT_REDIRECT_OK: /` and crisp header contrast across desktop and mobile.

Awaiting user visual approval before any commit, push, or deployment. Reduced-motion static fallback capture, real screen-reader traversal, live TMS traffic, and hosted HTTPS remain pending.

## Phase 7A.2 · Premium frontend refinement · 2026-12-21

Refined the `frontend/` interface on top of Phase 7A.1 (`512daeb`) under the Cinematic Delivery Recovery Intelligence palette (`#101720`, `#17212D`, `#1D2A38`, `#324155`, `#E8EEF5`, `#A6B7C9`, `#71CDBC`, `#8EB9F3`, `#E5B76C`, `#E88C86`) with zero new dependencies and zero backend changes.

| Check | Result |
| --- | --- |
| Typecheck, lint, build | `npm run typecheck && npm run lint && npm run build` passed (exit `0`, zero warnings). App chunks: `index.css` `39.57 kB` (`8.23 kB` gzip), `index.js` `166.12 kB` (`42.45 kB` gzip). |
| WCAG contrast audit | Python luminance check passed all 18 declared token pairs: text `6.26:1–15.43:1`, destructive fill `4.54:1`, control borders `3.19:1–3.53:1`, focus ring `9.58:1`. |
| Static security scan | Zero `localStorage`, `sessionStorage`, `dangerouslySetInnerHTML`, `innerHTML`, or backend credential names in executable `frontend/src` or `dist/assets/index-*.js`/`.css` (comment-only matches in `AuthContext.tsx`). |
| Chrome CDP QA (synthetic proxy) | Automated real Chrome (`1440×900`, `390×844`, `360×800`) against the production Vite preview and a temporary out-of-repo synthetic mock API implementing `GET/POST /reviewer` and `/api/frontend/*`. Exercised one-click reviewer entrance, dashboard metrics/funnel, cases list, EN/Hindi/Tamil workspace transcripts, human takeover dialog, one-click customer chat handoff (no token in URL), `localStorage`/`sessionStorage` empty, `0` console errors, `0` failed requests, `0` horizontal overflow across all 12 captures. |
| Visual critique & polish | Inspected all rendered captures; fixed clipped two-line mobile composer placeholder (`chat_390.png`), shortened private-thread pill wrapping, removed duplicate `Synthetic demo` heading badge where global header badge already shows, widened Recharts funnel `YAxis` so `Rescued (proxy)` fits one line, tightened X-axis domain to `dataMax`, preserved uppercase acronyms (`TMS`, `NDR`, `RTO`, `COD`, `AWB`) in `humanizeToken`, and balanced `RelayLine` stage labels. Rebuilt and re-verified updated screenshots. |

Live FastAPI/PostgreSQL demo-mode E2E (Docker socket unavailable in sandbox), hosted HTTPS, evaluator traffic, reduced-motion screenshot capture, and real screen-reader traversal were not re-run in this phase. All Phase 7A.1 reviewer isolation, token rotation, idempotency, and cache-invalidation code paths were preserved intact.

## Phase 7A.1 · Reviewer onboarding · 2026-12-21

Added token-free entry into three isolated synthetic cases. Reviewer access expires in 45 minutes. PostgreSQL bounds admission and successful actions and purges expired session data. The workspace opens chat with a rotating case-scoped token kept in memory. Reviewer confirmations exercise the ledger and local verification simulator. Protected operations continue to use configured bearers. The review overlay serves the SPA and exact evaluator paths on one origin with separate APIs, PostgreSQL databases and network boundaries.

| Check | Result |
| --- | --- |
| PostgreSQL 17 regression | 115 passed with `RELAY_TEST_POSTGRES=true`. Covered session isolation, rotation, expiry, cleanup, concurrent admission and action caps alongside existing recovery, evaluator and operations tests. |
| Ruff and Alembic | Lint and format checks passed. `alembic upgrade head` and `alembic check` passed on a fresh database. Both Compose API containers reported no pending migration changes. |
| Frontend | ESLint and TypeScript passed. Production Vite build passed in the Linux container. Sandboxed Windows Vite build could not read a parent directory. |
| Combined Compose stack | Both databases, both APIs and Nginx healthy. Both migration jobs exited 0. `nginx -t`, TLS overlay config validation and `python deploy/smoke.py review <envfile>` passed. Both evaluator POST paths reached the isolated evaluator and rejected invalid or unbound requests locally. |
| Chromium | 1440×900 and 390×844 passed entry, workspace, automatic chat handoff, English and Hindi confirmation, and post-chat status and audit refresh. Inspected chat screenshots and checked horizontal overflow, browser errors, local network errors, credential URLs and browser storage. Browser QA caught a stale case on fast return from chat, fixed by invalidating the affected console queries after a message. Cross-session case access returned 404. |
| Manual workflow | Local HTTP smoke confirmed takeover, policy-gated simulated resolution, repeated idempotency key, one verified audit entry, and updated dashboard metrics. |

Hosted HTTPS and evaluator traffic to the live sandbox through the combined route remain untested. Phase verification used loopback and local simulation. See [frontend handoff](FRONTEND_HANDOFF.md) and [deployment](DEPLOYMENT.md).

## Groq reliability · 2026-12-21

Reproduced the earlier 7/16 action and 5/16 exact scores using injected redirects and an outage. Unified explicit parsing across replay, evaluator and customer paths. Grounded model suggestions in the pending state, kept confirmation and policy checks, and added clarification during outages. Added sanitized Groq failure metadata and reduced GPT-OSS 20B reasoning effort. The original 400's specific cause remains unknown.

- Isolated Compose PostgreSQL 17, `alembic upgrade head` and `alembic check` passed. No schema changes.
- `ruff check .` and `ruff format --check .` passed. `RELAY_TEST_POSTGRES=true python -m pytest -q` passed 112 tests, including both evaluator routes, masked HTTP faults, multilingual follow-ups, opt-out, Sunday policy and ledger behavior.
- `python -m evals.replay <ignored-v1.1-archive>` matched 300/300 actions and 285/300 exact on the Monday anchor after correcting negation handling for past absence and cash unavailability. All 15 differences were STOP acknowledgements. The earlier Saturday sensitivity result remains historical.
- [Targeted live smoke](EVALUATION.md) returned four valid Groq classifications in four starts. One model-assisted conversation completed against fixture TMS. No new 16-case live benchmark, live TMS traffic, frontend work or deployment.

## TMS-2 · Approved Groq sample

The authorized 16-case sample sent three masked requests to GPT-OSS 20B, with HTTP 200 twice and HTTP 400 once. The 400 stopped provider traffic. The shared workflow completed the sample with 7/16 action matches, 5/16 exact matches and two fixture-verified address corrections. Reported input and completion tokens were 588 and 366. Metered cost was US$0.00023172 at list rates, with missing usage for one request. Same-sample offline checks verified the STOP and Sunday scoring differences. See [language breakdown and limitations](EVALUATION.md).

## TMS-2 · 2026-12-21 workspace date

Validated all 2,000 event and 300 conversation records in the pinned v1.1 archive. The shared service now recognizes common confirmations in all four languages, extracts explicitly structured address fields, accepts short pincode corrections and reprompts for known unserviceable pincodes. An unavailable serviceability check still routes to the desk. Updated close and prohibited-promise messages with safe options. The evaluator API shape, tenant scope and demo design remain unchanged.

| Check | Result |
| --- | --- |
| Official offline | Monday anchor gave 300/300 action and 285/300 exact matches. The 15 exact misses were STOP acknowledgement conflicts. All 21 silent cases followed the reminder and escalation sequence. Of 69 Hindi and 49 Tamil openings, all used native script. Of 57 Hindi and 44 Tamil cases with replies, all had native script. Fixture recovery count 183. The Saturday replay produced 253 action and 238 exact matches. It correctly declined all 47 Sunday targets. |
| Live sandbox | Ran `python -m relay_ndr.services.poll_tms` and `--status closed` using the same existing tenant. Imported 1,996 open and four closed identities. One source and 2,000 distinct NDR IDs and AWBs confirmed by SQL. No writes. |
| Groq | Stratified 16-case sample and quota/cost plan prepared. No provider batch dispatched. The offline report recorded zero attempts and tokens. |
| Regression | Fresh PostgreSQL suite passed 85 tests after removing an unnecessary word from the masking allowlist. Pytest issued a Windows cache-write warning after the tests passed. Alembic upgrade and drift check passed at 0005_frontend_access. Ruff lint and format, frontend lint/typecheck/build, Compose demo and evaluator config validation and read-only review-demo smoke passed. |

See [evaluation results and limitations](EVALUATION.md). The demo on loopback remained in service.

## TMS-1 · 2026-12-21 workspace date

Bound the [official v1 contract](API_CONTRACT.md) to the existing transport, ingestion, conversation and ledger services. The supplied v1.1 ZIP contained the brief, kickoff, 2,000 events and 300 evaluation records. Inspected schemas only for the evaluation data. Created one authorized isolated tenant and stored its key in ignored local configuration. The evaluator container had inference disabled and no global TMS key.

| Check | Result |
| --- | --- |
| Live reads | Bearer auth succeeded. A deliberately invalid key returned 401. Observed one natural HTTP 500 on a shipment read. Two 50-row pages via `python -m relay_ndr.services.poll_tms --pages 2` inserted 100 identities, then zero on replay. The AWB lookup returned one event for an existing identifier and empty data for a missing identifier. |
| Live writes | Initial wire probes exercised all five actions. Repeating a re-attempt POST with its original key returned 200 twice and the timeline had one scheduled event. A separate five-case run through the Compose evaluator used live tenant AWBs, the shared workflow and real read-back. Each operation reached verified with one ledger dispatch and one check. Repeating each final delivery returned the same response. STOP produced no outbound message. Verified prepaid link dispatch only. |
| HTTP and isolation | Both exact evaluator envelopes passed over loopback. Demo denied both routes. A rebuilt evaluator briefly returned 502 immediately after API replacement, then passed smoke, invalid-key rejection and a new real opening and proposal. Allow proxy DNS refresh and check readiness before admitting traffic. The original review instance passed read-only smoke. |
| Controlled faults | HTTPX fixtures exercised lost successful acknowledgement without a second scheduling write, wrong slot escalation, 429 stable-key retry, negative serviceability and isolation of identical shipment IDs across two credentials. No second tenant was created. |
| Regression | Restored support for injected evaluators outside application lifespan after two initial failures. A repeated frontend test reused a consumed fixture in a disposable database. Final fresh PostgreSQL run passed 82 tests with `RELAY_TEST_POSTGRES=true` and `pytest -q`. Alembic upgrade, current head 0005_frontend_access and drift checks passed. Ruff lint/format, npm lint/typecheck/build and isolated Compose release smoke passed. Desktop and mobile Chrome exercised the demo with zero console or network failures. |

The sandbox verifies current state and timeline events. Deduplication retention, concurrent page changes, and cross-city corrections remain open. One worker owns each key budget. The provisional pilot policy uses warm tone and English for absent language preferences. The full gold replay and live inference were outside this phase.

## Phase 7A · 2026-12-21 workspace date

Prepared [single-host Compose deployment](DEPLOYMENT.md) with pinned builds, same-origin Nginx, TLS overlay, persistent PostgreSQL, migration gating, separate demo and evaluator projects and a loopback smoke script. Removed a local credential from the uncommitted example before staging. The private development env was unchanged.

| Executed locally | Evidence |
| --- | --- |
| Clean builds and starts | Docker Desktop 29.10.2, Compose 5.8.1, Linux containers, 8 virtual CPUs and 3.724 GiB available. Docker builds installed the locked dependencies. After moving Nginx temporary directories onto tmpfs, two empty-volume `up -d --no-build --wait` runs reached healthy in 23.4 s and 21.3 s excluding builds. PostgreSQL 17.12, migration exit 0, Alembic head `0005_frontend_access`, no schema drift. |
| Failure and recovery | A forced migration exit 1 prevented API and web startup. Stopping PostgreSQL produced live 200 and ready 503. Recovery and TLS smoke passed with a local IP-SAN certificate. `pg_dump -Fc` and `pg_restore` into a fresh project preserved nine synthetic turns, one stopped and two submitted cases. The restored volume survived container recreation. |
| Routing and access | `python deploy/smoke.py` passed on HTTP demo, HTTPS demo, HTTP evaluator and restored viewer-only demo. Both evaluator POST paths gave 404 in demo and 503 without an adapter in evaluator. Retired operator and viewer tokens gave 401. Only the proxy published a host port. Verified API UID 10001, Nginx UID 101 and non-superuser database owner. Checked container logs, image metadata, deployed application and bundle against configured secret values. |
| Browser and regression | Corrected a stale port in the temporary browser script and reran on fresh data. Desktop and mobile Chrome exercised reviewer access, cases, takeover, manual queueing, token rotation, multilingual chat, STOP and refusal with zero console or network errors. PostgreSQL-enabled `pytest -q` passed 71 tests. `ruff check .`, `ruff format --check .`, `npm run lint`, `npm run typecheck`, `npm run build`, `alembic check` and `nginx -t` passed. |
| Resource samples | Four local HTTP clients alternated authenticated case and metrics reads on three synthetic cases, pausing 200 ms between requests. All 320 returned 200, median 16.0 ms and p95 93.2 ms. Across four `docker stats --no-stream` samples, the highest same-sample total was 132 MiB RAM and CPU reached about 104% of one core. Individual maxima were 4.7 MiB web, 78.0 MiB API and 50.1 MiB DB. The data directory measured 48 MiB. Docker reported image sizes of 102 MB web, 263 MB API and 666 MB PostgreSQL. |

Samples exclude host overhead and build peaks. They are a smoke workload, not a capacity guarantee. Real DNS, public TLS renewal, host reboot, rollback to a previous release, off-host backups, live TMS and the official 300-case replay remain unverified. No paid generation, cloud resource, push or deployment.

## Phase 6C · 2026-12-21 workspace date

Phase 6B was reviewed and checkpointed at `d1fe2e3`. The review excluded build output, dependencies, local credentials and installed agent skills. Phase 6C verified the production frontend bundle against local FastAPI and PostgreSQL 17 in an isolated Compose project. The default demo identity model and fixture schema were used with temporary operator and viewer tokens.

| Check | Observed result |
| --- | --- |
| Real frontend/API | Operations bearer and viewer/operator permissions, metrics, combined filters, offset/limit, case history and audit, customer-token rotation, Hindi/Tamil/Hinglish chat, STOP, refusal and takeover passed. Confirmed manual submission returned queued and duplicate submission returned the same operation. |
| Controlled write-back | Demo had no dispatcher. A controlled read-back in the disposable schema changed one queued operation to verified. Real HTTP detail, audit, resolved/rescued counts and sample size followed the ledger. |
| Evaluator | Both POST paths served the exact success envelopes over local HTTP with the shared workflow and injected fixture adapter. Lost-success read-back, duplicate confirmation replay and conflicting reuse were verified. Both paths returned 404 in demo despite the enable flag. |
| Browser | Playwright Chromium automated the authenticated production bundle at 1440×900 and 390×844, with an additional 360×800 case-list pass. Inspected dashboard, mobile case list, workspace and chat screenshots. Checked Escape focus restoration, page overflow, storage and network/console errors. Final passing runs had no page overflow, console errors or failed requests. Actual screen-reader and hosted-browser verification remain pending. |
| Regression and artifacts | 68 backend tests passed on PostgreSQL with providers disabled. Alembic upgrade/head/schema checks, Ruff lint/format, npm lint/typecheck/build and comparison of all nine frontend OpenAPI paths passed. Staged content and production bundle were checked for configured secrets. |
| External checks | The official TMS hostname failed DNS resolution and the pilot archive returned HTTP 404. No live TMS tenant, AI generation or deployment was used. |

Fixed mobile header overlap, clipped chat prompt, dialog name collisions and case-local control state. Removed unnecessary chart motion and the favicon 404. Debugging also isolated the regression database from browser fixtures and made provider tests independent of the shell's disabled-provider setting. The deterministic demo classifier now exercises multilingual re-attempts and the confirmed refusal path. Synthetic reviewer onboarding is documented in [the frontend handoff](FRONTEND_HANDOFF.md).

## Phase 6B · 2026-12-21 workspace date

Implemented the `frontend/` operations console and customer chat client strictly against [frontend-openapi.json](frontend-openapi.json) and the [frontend handoff](FRONTEND_HANDOFF.md). No backend business logic or `.env` files were modified.

- Built with React 18, TypeScript, Vite 6, Tailwind CSS v4, TanStack Query, React Router, Lucide icons, Motion, and Recharts. Tokens live strictly in memory (never in URLs, `localStorage`, `sessionStorage`, or logs).
- Implemented views: bearer-token sign-in gate, operations Command Center with real metrics and Recharts funnel, exact-match filterable/paginated Shipment Cases view, three-panel Investigation Workspace (queue, plain-text multilingual transcript with `<bdi>`, policy-gated resolution & chronological audit timeline), operator takeover, confirmed manual resolution with idempotency-key preservation and queued-vs-verified status tracking, rotating customer token issuance, and responsive WhatsApp-inspired dark Customer Chat.
- Verified with `npm run typecheck`, `npm run lint`, and `npm run build` (all exit 0, zero warnings, 0 npm audit vulnerabilities).
- Verified Vite dev/preview proxy end-to-end against a temporary contract-accurate synthetic mock API in scratch space: SPA fallback, unauthenticated `401` with `Cache-Control: no-store`, authenticated `GET /identity`, `GET /metrics`, filtered `GET /cases?language=hi`, `GET /cases/{id}`, `POST /takeover` (`204`), `POST /resolve` (`202 queued`), `POST /customer-access` (`201` with old token returning `404`), and `POST /chat/{id}/messages` (`200`).
- Computed WCAG contrast ratios for all declared color token pairs (all body/muted text >= 5.80:1, control borders >= 3.34:1, focus ring 10.24:1). Static security scan confirmed zero `localStorage`, `sessionStorage`, `dangerouslySetInnerHTML`, `innerHTML`, or backend secret names in `frontend/src` or app bundle `dist/assets/index-*.js` (matches existed only in comments and React/Recharts library bundles).
- Visually inspected headless Chrome screenshots of `/login` and `/chat` entry (`1440×900`). Interactive authenticated browser QA via the `browser` subagent could not run because `chrome_devtools` MCP was not exposed in this session. Mobile Windows headless `--window-size=390,844` screenshots were cropped by Chrome's ~500px minimum OS window width; authenticated desktop/mobile interactive flows, real FastAPI/PostgreSQL demo mode, live TMS dispatch, and assistive-technology screen-reader walks remain unverified in this environment.

## Phase 6A · 2026-12-21 workspace date

Added the operations and customer API, configurable source-scoped roles, rotating customer tokens, takeover and ledger-backed manual resolution. Demo uses a dedicated PostgreSQL schema, a local fixture classifier and no evaluator or TMS dispatcher. Antigravity can use the [handoff](FRONTEND_HANDOFF.md) and generated OpenAPI.

- PostgreSQL-enabled Pytest passed all 64 tests. The frontend flow verified authorization, combined filters, customer token rotation, takeover, idempotent manual submission, metrics derived from fixture verification, and isolation.
- Alembic upgraded to `0005_frontend_access`, verified no drift, downgraded and re-upgraded. Ruff lint and formatting passed.
- One authorized Groq request returned HTTP 200 and produced a schema-valid `detail/en` classification. That classification demonstrates connectivity and schema parsing only. No retry or Gemini request was sent.

## Phase 5 · 2026-12-21 workspace date

Verified key loading from the ignored repository-root `.env` and checked the resolved Compose API environment in memory. The one authorized synthetic Gemini generation attempt returned HTTP 402. The smoke run ended after that response, with zero validated classifications and no reported usage. Groq was exercised only with HTTP fixtures.

| Executed check | Result |
| --- | --- |
| Synthetic workflow replay | 12/12 exact matches across four languages and five reasons. Six gold-correct fixture recoveries. Final local replay latency was 274.29 ms median and 453.76 ms p95 per case. Zero provider attempts during replay. |
| Official pilot | Release asset download returned 404. Zero of the 300 official conversations evaluated. |
| PostgreSQL-enabled Pytest | 62 passed. Covered provider fallback, usage/cost accounting, prompt and address safety, opt-out, and HTTP replay after ambiguous writes. |
| Default Pytest | 29 passed, 33 database-dependent cases skipped. |
| Ruff, migrations and Compose | Lint and format passed. PostgreSQL migration head `0004_chat` matched metadata. Compose configuration validated. The disposable verification database was removed. |

The evaluator now returns the verified response on repeated successful confirmations with the same delivery key. Conflicting reuse returns 409. The replay runner emits aggregate metrics and isolates dataset transcripts from application data. See [evaluation instructions and limitations](EVALUATION.md).

## Phase 4 · 2026-12-21 workspace date

Implemented persistent multilingual conversations, reason-specific openings, structured collection, brand restrictions, explicit confirmation, deduplicated reminders, local opt-out and transactional ledger submission. All five observed seed reason codes have openings in English, Hindi, Hinglish and Tamil. Future customer channels and the gated evaluator use the same service.

| Executed check | Result |
| --- | --- |
| PostgreSQL-enabled Pytest | 53 passed, including all 27 prior tests. Remote inference and TMS behavior were controlled fixtures. |
| Conversation checks | Four-language collection and confirmation, native scripts, invalid dates and ambiguous slots, trusted address snapshots, duplicate turns, concurrent confirmation, single reminder, STOP across shipments, brand restrictions, abuse, prohibited promises and provider-failure handoff. |
| Evaluator HTTP | Disabled mode, exact success envelopes, synchronous verified write, and inconclusive remote evidence returning 409. |
| Gemini transport | Mocked structured response, timeouts, retry bounds, quota handling, schema rejection, missing credentials and disabled mode. Google documents the selected model. The live smoke preflight found no readable Gemini key and sent zero generation requests. |
| Infrastructure | Ruff lint and format passed. Compose configuration validated. Alembic upgraded, downgraded to Phase 3 and re-upgraded to `0004_chat`. Head and schema-drift checks passed on PostgreSQL 17. |

The final suite used a fresh temporary directory after the Windows default Pytest temporary path denied access. The disposable PostgreSQL container was removed. The pilot release was unavailable for fresh replay. Confirm pilot scheduling and serviceability policy, account-specific Gemini access, and live TMS contracts before channel deployment.

## Phase 3 · 2026-12-21 workspace date

Added the credential policy, confirmed recovery commands, PostgreSQL operation ledger, per-shipment timeline and worker recovery interface. The documented TMS URL was retried once and remained inaccessible. This milestone used a controlled adapter. No tenant, billable operation, live TMS call with credentials, or hosted CI run was required.

| Executed check | Result |
| --- | --- |
| PostgreSQL-enabled Pytest | 27 passed on local PostgreSQL 17, including the 18 previous tests and 9 new cases. All new remote effects used a fixture. |
| Concurrency and recovery | Verified duplicate submission and dispatch protection, stale-worker fencing, restart after lost response, rollback of a failed local audit transaction after remote success, bounded retries, partial effects and escalation. |
| Alembic | Upgraded to `0003_write_ledger`, verified head and schema drift, downgraded to `0002_ndr_identity`, re-upgraded and checked drift again. |
| Ruff | Lint and formatting checks passed. |

## Phase 2 · 2026-12-21 workspace date

Added the async HTTPX read transport, shared rolling-window request budget, bounded retries, adapter-driven page ingestion and offline pilot JSONL import. Revision `0002_ndr_identity` stores source, event ID and AWB. The live adapter and incremental checkpoints await the wire contract.

| Verification | Observed result |
| --- | --- |
| Ruff lint and format, pip check | Passed |
| Default Pytest | 13 passed, 5 PostgreSQL cases skipped |
| PostgreSQL-enabled Pytest | 18 passed against disposable PostgreSQL 17. HTTPX MockTransport supplied every TMS response. |
| HTTP fixtures | Multiple pages, 401/403, redirect rejection, 429 with Retry-After, transient and exhausted 500s, timeout, malformed JSON and malformed page data |
| Ingestion | Replay after a partially completed feed, repeated continuation detection, concurrent duplicate suppression and conflicting identity rollback |
| Alembic | Upgrade to head, current head check, schema drift check, downgrade to baseline and re-upgrade passed |
| CLI smoke | Importing the same synthetic JSONL twice inserted one row, then zero. The disposable container was removed. |

The public archive matched the release checksum. No authorized TMS credential was found in the checked environment or project settings. The documentation hostname failed DNS resolution outside the restricted shell as well. Live authentication, pagination and error semantics remain unverified. See [API contract](API_CONTRACT.md).

## 2026-12-21 · workspace execution date

Implemented the FastAPI health endpoints, environment settings, safe request errors, SQLAlchemy engine and Alembic baseline. Added a PostgreSQL 17 Compose stack, a non-root API image, Git and Docker exclusions, CI, documentation and reserved frontend and evaluation directories. Deferred business schemas, workflow features and evaluator routes.

| Executed check | Result |
| --- | --- |
| Prerequisites | Python 3.12.10, Git 2.56.1, Node.js 24.22.3, Docker 29.10.2 and Compose 5.8.1 available. Docker daemon reachable outside the restricted shell. |
| `ruff check .`, `ruff format --check .`, `pip check` | Passed. |
| `pytest -q` | 4 passed. The two PostgreSQL tests skipped with integration mode disabled. |
| PostgreSQL-enabled Pytest | 6 passed, including authenticated readiness and a rejected database credential. |
| `docker compose config --quiet` and `up -d --build --wait` | Passed for the isolated verification stack. API and PostgreSQL reported healthy. The final image ran as UID 10001. |
| Alembic upgrade, current head, check, downgrade to base, and upgrade | Passed on real PostgreSQL. The current head was `0001_baseline`. Alembic found no pending schema changes. |
| HTTP smoke test | Liveness stayed 200 while PostgreSQL was stopped. Readiness moved from 200 to 503 then back to 200 after restart. Both reserved evaluator POST routes returned 404 as expected. |
| Repository checks | Confirmed Git exclusions for inputs, dotenv files, logs and caches, and visibility of `.env.example`. Checked local Markdown links. |

The first Compose build needed Docker Desktop’s credential helper on the command PATH. The retry used a command-local PATH adjustment. The verification containers, database volume and temporary pilot archive were removed after checks. GitHub Actions is configured and awaits its first hosted run.

The workspace had no `inputs/` directory. Discovery used the checksum-verified public pilot archive. The TMS documentation hostname failed to resolve in the execution environment. Wire contracts and live TMS behavior remain unverified. See [discovery](discovery.md) for open questions and [the backlog](TASKS.md) for Phase 2 sequencing.
