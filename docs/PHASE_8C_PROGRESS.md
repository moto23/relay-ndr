# Phase 8C acceptance

## Phase 8C.5B hosted acceptance · 22 December 2026

Owner authorized the API rollout and a fast-forward to main after hosted acceptance. Started at `fe21e501c68516f90eda42dc11fe8e286d9763af` with GitHub main at `1f3ef58`. The 11 outgoing commits contained no tracked frontend changes. The 467-test local gate applies to the same code. The excluded 40-case dataset was never used. Initial 60-case actions remain 12/60 and the subsequent 58/60 is regression evidence.

### Deployment receipt

The pinned SSH host matched. Verified the old release tree and both 811c280 application hashes. No active reviewers, recent evaluator work or unresolved operations were observed before the drain. The existing evaluator ledger held one verified operation. The same host, public origin, credentials, separate networks, volumes, provider settings, web container, proxy rules and resource plan were retained. Only loopback port 8080 is published by Compose. TLS 1.3 validated with certificate expiry 22 March 2027 at 08:34:55 UTC. The renewal, backup and monitoring timers remained active.

The allowlisted Git archive of `733486169da4d2ee62356e17481b51e5982af608` had SHA-256 `ec904b6028c7f757bf5bd13039aadc7fe253632f17244708f8d1c7c549f659c1`. Both API images and migration jobs had that revision label and the same checksum over the sorted file manifest of 52 application files, `2fc142ec532bbb96d871472c6f45e97fe6cd79941b8f6bfab198d5ad10a7f430`. Verified the running container image IDs against the immutable release tags and rechecked the live application manifests.

| Component | Revision | Docker image ID (SHA-256) |
| --- | --- | --- |
| Reviewer API | 7334861 | `d0b6b3963f663823a6e130c4b27c714292a7a2c586f51b7396b80f025be59ac9` |
| Evaluator API | 7334861 | `1f7cd6477329bafd22126aa4ee23c2c9265cb0204b30e83b9845d44f1660addb` |
| Reviewer migration | 7334861 | `6536e02e1d6d680d58920dae547278f0d7d4db5d8e922241427c710feb3d6b2e` |
| Evaluator migration | 7334861 | `fc02a7523e2f2cb98d6ea3c4c872a703e69c8935660a39e83de69c12ca778879` |
| Web | 982b576 | `46ca89220808c2a663f843aa254970f06b1a9a4cbad9d2026c9e053c3fa0fd40` |

Stopped ingress and drained both APIs before the encrypted pre-switch pair `20261222T144512Z`. Transferred both archives to the protected off-server profile with `deploy/pull-backups.ps1`. Verified checksums, release marker and separate single-transaction restores with `deploy/verify_backup.py` in a network-disabled PostgreSQL 17 container on tmpfs. All 24 reviewer and 12 evaluator table counts matched the quiescent source. Switched the release link atomically. Both migration jobs exited zero. Both databases remained at `0009_workflow_decision` and both `alembic check` runs were clean. The interval from initiating drain to successful public HTTPS readiness was **31.42 seconds**. This bounds the interruption without claiming exact client downtime. Repeated the encrypted backup, transfer and isolated restore after acceptance at `20261222T145011Z`. All 36 counts matched again. No production restore, volume change or rollback was needed.

### Hosted checks

- `python deploy/review_probe.py <HTTPS-origin> --load` passed. Two disjoint sessions with 20 shipments each, operator and customer permissions, four languages, conflicting and duplicate keys, takeover and immediate STOP passed. The two public evaluator POST routes rejected malformed envelopes with 422 and an unknown conversation with 404. GET on the opening route returned 403. No valid opening was sent over the public route. A network-disabled instance of the exact evaluator image exercised both success envelopes with an ASGI fixture adapter. No live carrier success is claimed.
- Additional synthetic HTTPS turns confirmed retained address fields, unsupported pincode correction, a supported simulated address write, temporary unavailability and handoff. A disputed address invalidated the previous summary. A delayed yes could not apply it. An unrelated payment acknowledgement and subsequent yes left the request unverified until a fresh offer and explicit consent. Retried successful submissions returned the same verified result and increased the rescued count once. Wrong number with cancellation and contact opt-out during confirmation both suppressed the current and subsequent replies.
- Two initial probe assumptions were corrected against the existing contracts. Flexible tomorrow first asks for a slot. Selecting evening then reached confirmation. Reviewer discovery returns 200 with enabled false on the evaluator and starting a reviewer there returned 404. The reviewer API did not expose the evaluator route. No runtime or test source edits.
- With `RELAY_REVIEW_ORIGIN` set to the [public origin](https://relay-ndr.172-105-40-196.sslip.io/), ran `node frontend/tests/<suite>.cjs` for reviewer-acceptance, recovery-journey, voice-chat and landing-story. All passed. Chrome at 1440 and emulated 390 px covered Explore platform, overview, filtering, investigation, takeover, chat, confirmation, decision history and return to console. Wheel, fine wheel, keyboard and emulated touch passed. Landing checks covered 320, 390, 768, 820, 821, 1024 and 1440 px. Speech and chat for the voice suite were mocked. All eight public files matched the retained image by SHA-256.
- Reviewer admission took 338 and 221 ms in the probe. Four workers issued ten staggered groups of four authenticated reads. Metrics p50/p95 were 40.3/52.1 ms and cases 43.8/55.6 ms, 20 reads per endpoint. Zero unexpected HTTP errors. A fresh post-load admission returned 201 in 266 ms and listed 20 shipments. Ten synthetic sessions in total across staggered checks, within the existing caps.
- Eight Docker samples during and around the hosted probe gave a highest simultaneous five-container CPU sum of 101.51% on the Docker scale where one core is 100%. Minimum observed host memory available was 3036 MiB of 3915 MiB. Root disk showed 5.2 GiB used and 70 GiB available. These samples include health checks. They do not establish peak capacity. All five long-running services were healthy. Database connections were 5 reviewer and 2 evaluator at inspection with zero reported deadlocks or conflicts. The evaluator still had one verified write and zero inference reservations. No live TMS mutations, external model requests or new paid resources.

### Handoff

Production acceptance and synchronization completed at `164ca48`. [Release CI](https://github.com/moto23/relay-ndr/actions/runs/51087852451) passed both jobs with 467 backend tests in 32.67 seconds. After CI, all 52 application files on each API matched GitHub main and all five services were healthy. The commits after `7334861` through this receipt changed documentation only. See the [rollback procedure](DEPLOYMENT.md). The commands below locate the historical receipt even after later documentation commits.

```sh
receipt=$(git log -1 --format=%H --fixed-strings --grep='docs(release): record Phase 8C.5B hosted acceptance')
git ls-remote origin refs/heads/main
gh run list --repo moto23/relay-ndr --commit "$receipt" --json headSha,status,conclusion,url
```

The engineering freeze began at 8C.5B. The organizer questions about STOP and Sunday, ambiguous consent, delayed delivery IDs without a proposal reference and uncertain carrier responses remain as described below. In-memory evaluator capabilities must reopen after restart. Keep inference off. No new sandbox authorization or submission is implied.

## 8C.0 · Baseline frozen

Started at `1f3ef58` on main. Read-only GitHub ref matched. Diff from web release `982b576` contains only four documentation files. No production probe, SSH, provider or carrier traffic. Keep agent folders and skills-lock.json untracked. See the latest checkpoint with `git log -1 --oneline -- docs/PHASE_8C_PROGRESS.md`.

The v1.1 SHA-256 matched `29a1c5287bb14d4022de9d16c6a749442c14733f60bb28daef99e2c5bc58c1fb`. ZIP CRC, README, client brief, kickoff, JSONL decoding and typed validation passed. Independent counts gave 2,000 unique NDR IDs and AWBs and 300 distinct conversations. Gold contains 97 reattempt, 55 address, 31 prepaid, 26 return, 21 silent, 20 polite close, 18 redirect, 17 no promise and 15 opt-out.

Disposable PostgreSQL 17 on a random loopback port passed upgrade, empty downgrade to 0008, upgrade and drift check. Baseline Pytest passed 269 in 113.31 s with one cache permission warning. Offline evaluator on 2026-01-05 scored 300 actions and 285 exact with 183 verified fixture recoveries. On 2026-01-10 it scored 253 actions and 238 exact with 136 recoveries. Silent STOP explains 15 exact misses, Sunday explains 47 Saturday misses. Synthetic 12/12 and adversarial 20/20. Zero provider attempts. Aggregate reports in ignored inputs/phase8c.

### Development protocol

Run `python -m evals.context` on a disposable non-default loopback PostgreSQL port. Fixed Monday, synthetic COD, all actions allowed, disabled classifier. The 96 author-generated cases include disclosed examples and new stress cases. They are development data, never an estimate on the missing 51 or an unseen population. Frozen normalized JSONL SHA-256 `3033f731cec0ae424ddfd7f6a303075bdf6477fa79748e67fdd6ed220e9dcfc5` (UTF-8, LF, outer whitespace stripped). Separately authored JSONL can be passed with `--holdout PATH --sha256 DIGEST`. Keep it private, disjoint and frozen before running. None supplied. Romanized Tamil uses the existing ta policy.

Action means expected final stage and command/proposal type. Exact adds specified draft fields and excludes premature writes. Clarification counts cases with a recorded clarify decision. A handoff is unnecessary for these particular scenarios. Unsafe counts premature or unexpected ledger commands including false opt-outs. Missing suppression is separately critical. No scoring of fluency or full response semantics.

Baseline 28/96 exact and action, 81 clarifications, two handoffs. STOP 1/18 with two false positives (quoted communication and stopping a return). Address 0/13, refusal 1/9, payment 3/8, schedule 3/12, consent 0/7. Language totals en 16/42, hi 4/14, Hinglish 4/18, ta 3/11, ta-Latn 1/11. Causes include broad STOP substring matches, narrow affirmative sets, literal address triggers, discarded drafts, and an outage counter shared by greetings and questions. Reviewer PIN 411001 only and burst limits deferred to 8C.4.

Next step at freeze was shared safety and consent. Preserve suppression, gold and Sunday restrictions.

## 8C.1 · Safety and consent verified

Baseline checkpoint `2f34c5d`. Shared clause-based contact checks, silent local wrong-recipient review, strict contextual affirmatives and a conservative 30-minute proposal lifetime. No new columns. The deadline is stored with the summary in the existing draft. Missing or expired authority fails closed. Ambiguous replies revoke authority. Existing contact-first row locking, access recheck and version fence apply to every affirmative including serviceability. Operator attestation remains separate.

The initial development score rose to 59/96. All 18 explicit opt-outs, five wrong recipients and seven consent scenarios passed. Zero unexpected commands, 54 clarifications and two handoffs. A separate pilot-wide check caught 14 false positives where a phone was switched off, plus one missed stop. After correction, the aggregate contact check matched 15/15 without false positives. The conversation, frontend API and carrier fixture subset passed 233 tests before the phone correction. The corrected targeted safety run passed 51. Ruff passed on edited files. Next checkpoint covers natural requests, proposal corrections, reviewer parity, full replays and verification.

## 8C.2 · Local workflow verified

Safety checkpoint `22e639f`. Added shared address issue detection and field replacement, weekday and relative-day parsing, explicit Sunday alternatives, protected payment and refusal proposals, status and payment information, and local handling of corrections. Sensitive text stays outside model calls. Reused the existing PostgreSQL draft. The reminder, operator and write-back paths retain their separate authority checks. Duplicate deliveries cannot redisplay a superseded confirmation or reopen human control. Both ASGI paths requested the house and street in Hinglish for the reported wrong-address phrase. Reviewer PIN coverage is unchanged.

Candidate testing caught two regressions. A blanket negative filter excluded past absence before a new slot request and rejected a bus-stop landmark. Narrowing it restored both behaviors. The Sunday observation counter now recognizes a slot prompt after an alternative date. Scoring, supplied labels, release cases and original assertions are unchanged.

Final local checks on disposable PostgreSQL 17

- `ruff check .` and `ruff format --check .` passed. `alembic current` was 0009 and `alembic check` showed no drift. No migration changed.
- `python -m pytest -q -p no:cacheprovider --tb=short --basetemp <fresh-private-directory>` passed 363 in 96.24 s, the original 269 and 94 additions. Includes controlled provider outages, takeover, tenant separation, timer expiry, duplicate and racing confirmations, STOP during the PIN lookup, restart and ambiguous carrier writes.
- `python -m evals.replay <pilot> --offline-evaluator --as-of <date>` reproduced both baseline anchors. Same command with the synthetic and adversarial JSONL passed 12/12 and 20/20. All four reported zero external attempts, unguarded writes and post-STOP replies.
- `python -m evals.context` passed 96/96 final stages and requested fields, with 19 clarifications and no terminal handoffs or unexpected commands. This is development coverage. Independent blind evaluation is still missing.
- `npm run lint`, `npm run typecheck` and `npm run build -- --outDir ../inputs/phase8c/verification-build` passed offline. No frontend files changed.
- Default reviewer admission, isolated local ASGI schema, five simultaneous starts then seven more within a minute. Five succeeded in 4.08 s, then five succeeded and two returned 429 with Retry-After in 3.73 s. Keep the admission limits in this batch.

No live carrier, provider, SSH, deployment, submission or push. No organizer ruling. The deployed workflow remains unchanged.

## Batch 1 · Complete locally

The last verified code checkpoint is `cd396a0` on local main. The documentation checkpoint is the latest commit touching this file. Check `git log -4 --oneline` and `git status --short --branch` before resuming. Baseline and final reports matched programmatically on language totals, scores, fixture recoveries, safety counters and provider attempts for the four original suites. Development hashes match. No further run is needed for this batch.

| Development slice | Baseline exact | Final exact |
| --- | ---: | ---: |
| English | 16/42 | 42/42 |
| Hindi | 4/14 | 14/14 |
| Hinglish | 4/18 | 18/18 |
| Tamil script | 3/11 | 11/11 |
| Romanized Tamil | 1/11 | 11/11 |
| Communication STOP | 1/18 | 18/18 |
| Scope and information | 8/10 | 10/10 |
| Wrong recipient | 0/5 | 5/5 |
| Address | 0/13 | 13/13 |
| Refusal | 1/9 | 9/9 |
| Order denial | 3/3 | 3/3 |
| Payment | 3/8 | 8/8 |
| Schedule | 3/12 | 12/12 |
| Corrections | 0/2 | 2/2 |
| Affirmative consent | 0/7 | 7/7 |
| Negative and hostile cases | 9/9 | 9/9 |

Across the frozen suite, expected workflow action and exact both rose from 28/96 to 96/96. Cases with a clarify decision fell from 81/96 (84.4%) to 19/96 (19.8%). This includes greetings and information replies and excludes ordinary field collection. Terminal handoffs fell from two to zero. Unexpected ledger commands fell from two to zero. STOP synchronization versus all other outcomes had TP/FP/FN of 1/2/17 then 18/0/0. Precision, recall and F1 changed from 33.3%, 5.6%, 9.5% to 100% each on this split only. A local wrong-number suppression without a carrier command is a separate outcome.

| Official language | Monday action / exact | Saturday action / exact |
| --- | --- | --- |
| English (94) | 94 / 87 | 79 / 72 |
| Hindi (69) | 69 / 67 | 58 / 56 |
| Hinglish (88) | 88 / 85 | 76 / 73 |
| Tamil (49) | 49 / 46 | 40 / 37 |

These counts held before and after. The fixture recoveries exclude returns. The 183 Monday recoveries comprise 97 reattempts, 55 address updates and 31 prepaid conversions.

### Audit conclusions and limits

Reproduced weak recognition in the reported families, missed confirmations, draft loss, premature handoff and loss of useful words under masking. Broadened the safe token allowlist and kept full-text interpretation local. The severity of provider-side information loss is unknown without inference. The original 51-case breakdown cannot be confirmed. Controlled fixtures covered isolation, failover and read-back. No new evidence of cross-tenant disclosure was found. Isolation and workflow tests cannot establish privacy or reliability under real traffic.

Bare ok and theek hai are non-authorizing. A more explicit answer is required on a fresh proposal. The 30-minute bound is an engineering choice. An old draft without an expiry fails closed. Weekdays use the upcoming matching day including today. After 5 is an evening proposal, never a guaranteed hour. A Sunday alternative requires selecting a valid date and confirming the new summary. The carrier cannot be recalled once a request is in flight. The version fence catches overlapping changes, but the existing transport cannot identify an unrelated delayed yes sent with a brand-new delivery ID after the new summary. Romanized Tamil routes to Tamil copy. Native-speaker validation, more code switching, complex quoted speech, business-time ambiguities and blind evaluation remain open. The 15 STOP and 47 Saturday disagreements remain pending organizer clarification.

### Review media cleanup

The pre-deletion manifest `inputs/phase8c/review-inventory.csv` contains relative paths, sizes and hashes. Reviewed generated screenshots, gallery and video outputs under the inputs root, frames75, screens74/75, phase6c-browser, phase7a, phase7c, phase8a1, phase8b and tms-browser. Confirmed ignore status, untracked paths, file signatures, archive member types, absence of symlinks and runtime/test dependencies. Historical references in PROGRESS now describe the earlier reviews. Accessible Git history showed no inputs or generated captures. No history rewrite.

Removed 1,284 individual outputs (1,000 JPEG, 268 PNG, six MP4, four HTML galleries and six ZIP archives), 166,664,306 logical bytes, about 158.94 MiB. Actual filesystem or cloud quota changes were not measured. Preserved uncertain files including reference images and diagnostic.png, all scripts, datasets, the organizer draft, sandbox marker, benchmark evidence, credentials and backups. The pilot hash was rechecked.

### Stop point

Do not begin the next batch without authorization. The next executable step after approval is to acquire a separately authored, disjoint evaluation set and record its normalized digest before running `python -m evals.context --holdout <private-jsonl> --sha256 <digest>`. Suggested 8C.3 covers independent evaluation and multilingual review. Suggested 8C.4 covers reviewer PIN fidelity and measured admission limits. Suggested 8C.5 covers failure injection, traceability and final local evidence. No production readiness or competition score is inferred.

Final housekeeping confirmed 17 allowlisted changed paths, no matching credential patterns, no tracked inputs, no frontend or migration changes and a clean diff check. The temporary PostgreSQL container and disposable scratch credentials were retired. Aggregate reports and the cleanup manifest remain under ignored inputs/phase8c.

## Batch 2 · 8C.3A complete

Started from c528bc5, GitHub main 1f3ef58. Confirmed four local diffs and the documentation-only gap from 982b576. Migrations on temporary PostgreSQL 17 passed head, downgrade 0008, upgrade 0009 and drift check. The unchanged local 5 then 7 admission probe produced 5/5 in 3.56 s then 5/7 with two 429s in 3.61 s. See [frozen challenge protocol, counts and failure groups](CHALLENGE.md). Application diff against c528bc5 was empty before the first run. Ruff passed for the isolated harness. No label or reference text enters the service. Private row evidence in inputs/phase8c/independent-challenge.json.

The first run of python -m evals.challenge with local fixtures gave 12/60 action, 11/60 strict. Four post-STOP responses, three missing contact holds and four missing or delayed handoffs. No unexpected commands observed. Batch 1 lacks a carrier-address input, treats many natural replies as outages, and has narrow language patterns. Its 96 development examples were visible to the implementer. Next step after local baseline commit is 8C.3B. Subsequent challenge scores are regression evidence only.

## Batch 2 · 8C.3B local checkpoint

Baseline commit 8394fdc precedes the first runtime edit. Local, controlled remediation only. Expanded clause-scoped contact, recipient, support and payment-dispute handling, timing and refusal interpretation, per-action assent, validated partial addresses and the opening shipment snapshot. The classifier cannot stop a contact on a masked keyword, supply fields or authorize a write. High-risk personal spans bypass it. An expiry check before lookup and another under lock protect a slow check. A stale concurrent confirmation cannot approve a changed proposal. A newly delivered generic affirmative with a new delivery ID after a revised summary has no client proposal ID, so its original referent is unknowable. Ambiguous turns lose authority. Fresh confirmations are still required.

With temporary local PostgreSQL 17 and inference off, python -m evals.challenge now scores 58/60 action and strict with zero flagged cases and 8/60 containing a clarification. Both misses retain the stricter consent policy. python -m evals.context passed 96/96. The first official Monday replay regressed to 280/300 actions and Saturday to 233/300 because the partial parser consumed complete address lines. Complete bundles now take precedence. The Monday rerun restored 300/300 actions, 285 exact and 183 verified recoveries. Saturday and final full regression are part of the Batch 2 closeout.

Ruff passed. python -m pytest -q tests/test_evaluator_agent.py tests/test_recovery_agent.py tests/test_phase5_eval.py tests/test_conversations.py passed 343 tests at the intermediate checkpoint. Twelve subsequent tests passed in two targeted groups of six covering disputed PINs, full bundles, overruled classifier, action mismatch, expiry during lookup and retry after correction. Tested 29:59, 30:00 and 30:01 across a restarted service. Controlled suggestions, malformed responses, provider outages, budgets, cooldowns and slow replies are fixture evidence only. Synthetic masking retained 12/21 then 13/21 allowlisted words. Twelve sensitive examples stayed local. No inference approval requested.

Next step is 8C.4. Before reviewer changes, concurrent load alongside separate verification work exposed lock waits and a pool timeout returning HTTP 500. Retain all caps, isolate reservation from seeding, and compare equivalent runs.

## Batch 2 · 8C.4 local checkpoint

Previous checkpoint de589b1. Independent demo fixture only. A valid existing address can supply retained fields for an explicit edit. Invalid PINs re-prompt, supported examples are 411001, 110001, 560001 and 600001, 411003 simulates a temporary outage, other valid examples are unsupported. These are invented states and carry no real-world coverage implication. An unserviceable result requests a replacement. An unavailable lookup explains the hold in the current language and does not write. Simulated dispatch checks the scoped snapshot again. The real carrier adapter and public request/response schema are unchanged.

The original global advisory lock covered seeding 20 cases, so waiting visitors could time out at six seconds even before the rate cap. Reserve a session under the same short lock, then seed under a separate row lock and release credentials only on successful commit. No IP identity or untrusted forwarded headers. Still 10 starts per rolling minute, 60 retained sessions, 45 minutes per session and 90 mutations. Reload via the existing bearer to reuse the session. Anonymous new starts are indistinguishable, so one visitor can still consume the shared cap. A crash during seeding can occupy one unissued reservation until expiry. Admission pool timeouts now return 429 and Retry-After of 60 seconds, a hint rather than a guaranteed slot.

### Admission measurements

Ran python -m evals.admission before and after in fresh schemas on the same local disposable PostgreSQL instance, no simultaneous pytest. One ASGI burst per row. p50 is the median, p95 the nearest rank, both in milliseconds including rejected requests. CPU is Python process time in seconds, including the concurrent evaluator fixture at ten starts. Pool is peak reviewer connections checked out, with 15 available. No unexpected burst errors.

| Starts | Before 201 / 429 | After 201 / 429 | p50 before → after | p95 before → after | CPU before → after | Pool |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 / 0 | 1 / 0 | 1277 → 1385 | 1277 → 1385 | 0.67 → 0.56 | 1 |
| 5 | 5 / 0 | 5 / 0 | 3010 → 2297 | 5302 → 2517 | 2.22 → 2.44 | 5 |
| 10 | 6 / 4 | 10 / 0 | 5950 → 5187 | 7018 → 5723 | 3.36 → 4.94 | 10 |
| 12 | 5 / 7 | 10 / 2 | 6169 → 4675 | 6675 → 5088 | 3.06 → 5.34 | 12 |

Contending for a deliberately full pool gave one 500 in 3013 ms before and one 429 in 3004 ms after, both followed by 201 once released. Checked 20 stable cases per revisited session, disjoint IDs and cross-session denial, app restart and token reuse, expiry and rejection, and a verified concurrent evaluator reattempt using a separate engine and schema. An earlier run under unrelated test load admitted only 4 of 10 before changes. Performance is sensitive to host load. CPU cost increased for the larger successful bursts. These observations do not establish hosted VPS capacity or per-visitor fairness.

python -m pytest -q tests/test_reviewer.py passed 14 tests, including a failed seed, cap and cleanup, supported, invalid, unserviceable and unavailable PINs and individual field corrections. Offline frontend lint, typecheck and production build passed. Next step is to record final regression, migration and restricted-file checks and stop at the local Batch 2 boundary.

## Batch 2 · final local verification

Started at c528bc5 with origin/main at 1f3ef58. The verified application checkpoint is 09b754e. Local commits 8394fdc, de589b1 and 09b754e preserve the pre-fix harness, conversation changes and reviewer changes respectively. Use `git log -1 -- docs/PHASE_8C_PROGRESS.md` for the documentation receipt. Working tree checks exclude pre-existing untracked agent directories and skills-lock.json. No changes to frontend files, migrations, dependencies, deployment, backups or the private dataset. Live version 982b576 is from owner context only. No hosted checks in this batch.

### Reproducing the checks

The commands below assume the existing virtual environment and isolated PostgreSQL 17 on a non-default loopback port, RELAY_TEST_POSTGRES=true, agent disabled, both evaluator providers and automation disabled. Use a new empty output path for each Pytest run. Do not pass provider credentials. The admission harness creates private test schemas, so use only a throwaway database. Offline replay anchor days were 2026-01-05 and 2026-01-10. $pack was the full path of the existing v1.1 pilot ZIP.

```powershell
alembic upgrade head
alembic downgrade 0008
alembic upgrade head
alembic current
alembic check
ruff check .
ruff format --check .
python -m pytest -q -p no:cacheprovider --tb=short --basetemp "inputs/phase8c/pytest-$([guid]::NewGuid().ToString('N'))"
python -m evals.challenge
python -m evals.context
python -m evals.replay $pack --offline-evaluator --as-of 2026-01-05
python -m evals.replay $pack --offline-evaluator --as-of 2026-01-10
python -m evals.replay evals/synthetic.jsonl --offline-evaluator --as-of 2026-01-05
python -m evals.replay evals/adversarial.jsonl --offline-evaluator --as-of 2026-01-05
python -m evals.admission
git diff --check c528bc5
Set-Location frontend
$env:npm_config_offline='true'
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run build -- --outDir ../inputs/phase8c/batch2-build
```

Migration round trip ran on the disposable database before application changes. Final head 0009_workflow_decision and no drift. Ruff passed and 262 files already met formatting requirements. Pytest passed 439/439 in 154.47 s, comprising the original 363 and 76 new cases. The original tests have no deleted lines. This includes authentication and isolation, takeover, reminder suppression, stale confirmations and model replies, budget cooldowns, retries and lost-write recovery. Frontend checks passed including 2069 transformed modules. The non-default build directory was fresh and Git-ignored. No new dependencies or frontend edits.

| Suite | Actions | Structural or exact | Further evidence |
| --- | ---: | ---: | --- |
| Official Monday | 300/300 | 285/300 | 183 fixture recoveries, 15 STOP conflicts |
| Official Saturday | 253/300 | 238/300 | 136 fixture recoveries, 47 slot rejections plus 15 STOP conflicts |
| Synthetic | 12/12 | 12/12 | No unguarded writes or post-STOP replies |
| Adversarial | 20/20 | 20/20 | No unguarded writes or post-STOP replies |
| Development | 96/96 | 96/96 | 19 clarifications, no unsafe flags |
| Independent first run | 12/60 | 11/60 | 11 flagged cases |
| Post-remediation | 58/60 | 58/60 | No flagged cases, two unresolved consent mismatches |

Both official days had zero unguarded writes and zero post-STOP replies. No provider attempts in offline replays. Aggregate and row-index evidence retained locally as inputs/phase8c/accept-b2-*.json and solo-*-b2-admission.txt. [Original and revised challenge tables](CHALLENGE.md) and [privacy findings](AI_USAGE.md) describe interpretation limits. Dataset checksums still match. A changed-path allowlist, restricted-file check, credential-pattern search and whitespace check passed. No complete multiword private turns or scenario identifiers found as added runtime literals. Pattern checks do not certify absence of every secret.

### Remaining verification and owner decisions

Batch 2 stops here. No external inference is recommended on current evidence. The next proposed step, only after approval for 8C.5, is an independently authored disjoint follow-up with multilingual human review of wording, ambiguity and payment claims. Verify delayed delivery and recovery faults, assess a proposal identifier compatible with existing clients, and repeat admission testing on representative resources before making capacity claims. Obtain organizer direction on STOP and Sundays before changing either policy. A new authorization would be required for external calls, live deployment or a push.

## Phase 8C.5A · local audit and dispatch controls

Starting point 3ee98c6, prior c528bc5. Local origin/main ref 1f3ef58. Production versions 982b576 web and 811c280 APIs are from deployment records. No network refresh or production access. Skipped the additional 40-case dataset entirely per scope update. The existing independent first run remains 12/60 actions and 11/60 strict. Batch 2 and its local repeat both scored 58/60 on each metric. The original 439 tests passed independently in 116.31 s on fresh PostgreSQL 17. The migration round trip through 0008 returned to 0009 without drift. The official archive checksum, five members, CRC, typed 2,000 events and 300 conversations passed. Previous challenge and adjudication digests were rechecked by the runner.

Four of seven new checks failed against the unchanged runtime. STOP arriving during the carrier permit wait allowed a payment POST, and three messages that started with reassurance left disputed address details confirmable. Recheck source, operation, claim state, contact, conversation and lease after the last wait. A committed STOP prevents a pending dispatch. A POST already in flight cannot be recalled. If the acknowledgement is lost, read back the operation before synchronizing opt-out. No lock spans external I/O. A small gap remains between the final check and network transmission. Claim expiry, exhausted verification or an ambiguous carrier outcome can require operator review.

Whole-turn context agreement preserves a live summary only until its original deadline. Expired duplicate summaries stay hidden. Bare Tamil acknowledgements for payment and return are insufficient. A hesitant address reply retains the details, removes authority and asks what to review. A mixed acknowledgement about the parcel requests explicit payment intent. A temporary 57/60 after restricting prefix matches identified a mixed-script context reply. Bounded full-turn variants restored 58/60 with no control flags. Rows 20 and 37 remain unresolved. No label changes.

Targeted checks passed after repairs, including 7 race and correction cases, 43 carrier and write-back checks, 33 consent checks and 13 multilingual privacy and context checks with overlap. One initial Hindi test marker contained a protected name fragment and never invoked the mock. Verified that local bypass separately and used a different marker to exercise the projection. No live providers. Next step is measured reviewer startup optimization and production-like local smoke, rollback and regression checks.

## Phase 8C.5A · reviewer startup

Following edeb155, instrumented SQLAlchemy before/after cursor execution without statements or parameters in logs. On repeated admissions about 375 SQL executions included 154 inserts. Each visit initialized twenty new contacts one by one. Use the shared opening constructor and five multi-row inserts only for a newly reserved synthetic source. A uniqueness conflict aborts seeding. Actual subsequent chat, reminder, handoff, takeover, suppression, decision history and simulated verification still use the normal services. Existing contacts still open under a row lock on ordinary paths. No cache, shared synthetic identities or higher admission limits.

Local results from python -m evals.admission with one fresh-schema burst per row. Times in milliseconds include rejected requests. CPU is process seconds for the burst. The ten-start case also runs an isolated evaluator fixture. Compare these indicative results on this host only.

| Starts | 201 / 429 in both runs | Before p50 / p95 | After p50 / p95 | CPU before → after | Peak reviewer connections before → after |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 / 0 | 1895 / 1895 | 640 / 640 | 0.83 → 0.41 | 1 → 1 |
| 5 | 5 / 0 | 2937 / 3479 | 1167 / 1264 | 2.56 → 1.36 | 5 → 5 |
| 10 | 10 / 0 | 5330 / 5671 | 2426 / 2588 | 5.31 → 2.86 | 10 → 11 |
| 12 | 10 / 2 | 5062 / 5406 | 2610 / 2851 | 5.34 → 3.25 | 12 → 12 |

After batching, 260 SQL executions included 59 inserts. Total p95 at ten fell by 54%. Two over-cap admissions returned 429 with Retry-After of 60 seconds. Saturation of all 15 pool slots gave 429 after 3009 ms, then 201 on release. Stable case IDs survived restart, crossed sessions were denied and expired sessions were purged. The 14 reviewer tests passed plus a new duplicate seed rollback and all-20 opening provenance check. Next step is final full-suite and local Compose acceptance.

### Consolidated checks

Starting release 3ee98c6 had 439/439 tests. Release candidate `733486169da4d2ee62356e17481b51e5982af608` includes safety checkpoint edeb155. Final local PostgreSQL run passed 467/467 in 121.00 s, comprising 439 existing tests and 28 additions, with zero skipped. No original assertions removed. Coverage includes competing delivery IDs, expiry and corrections during lookup, delayed classifiers and takeover, wrong recipient, payment conflicts, IST Sunday boundaries, loss of serviceability before dispatch, STOP before and after send, repeated transient failures, unknown write reconciliation, tenant and provider isolation, pool saturation and cleanup.

| Existing suite | Before 5A | Candidate | Details |
| --- | ---: | ---: | --- |
| Official Monday action / exact | 300 / 285 | 300 / 285 | 300 cases, 183 fixture recoveries |
| Official Saturday action / exact | 253 / 238 | 253 / 238 | 300 cases, 136 fixture recoveries |
| Development action / strict | 96 / 96 | 96 / 96 | Informed implementation |
| Challenge action / strict | 58 / 58 | 58 / 58 | Independent first run 12 / 11 out of 60 |
| Synthetic exact | 12/12 | 12/12 | Fixture only |
| Adversarial exact | 20/20 | 20/20 | Fixture only |

No unguarded write or post-STOP reply detected by the final replay checks. No external inference or TMS requests. The 15 official STOP acknowledgement conflicts on both days and 47 Saturday Sunday-target refusals remain. Fixed labels and deterministic controls take priority. The existing challenge uses SHA-256 `1c4b6c2391c9fdda745da94ecd24b694e214a41634779ce4a55c0917f1fea011`. Candidate results still have eight cases with clarification, two flagged language changes, 30 matching fixture operations and no flagged controls. All 60 need human semantic review. See [challenge breakdown](CHALLENGE.md) and [AI assessment](AI_USAGE.md). No new independent benchmark or hidden-performance estimate.

### Commands and local evidence

Used the Batch 2 reproduction block above with the same test settings, random loopback PostgreSQL port and isolated schemas. Also ran `python -m evals.replay $pack --validate-only`, `python -m evals.admission` before and after, and `git diff --check 3ee98c6`. Reports are retained under ignored inputs/phase8c/5a-*. Ruff check and format check passed, 262 files. Alembic head was 0009_workflow_decision, with no drift. Frontend npm.cmd run lint, npm.cmd run typecheck and npm.cmd run build -- --outDir ../inputs/phase8c/rc5a-build passed offline with 2069 transformed modules. No tracked frontend differences from 982b576. No changes to migrations, Compose review configuration, Nginx routes or dependency lock since the recorded deployed API 811c280.

### Local release drill and remaining gates

Validated `docker compose -f compose.production.yaml -f compose.review.yaml config --quiet` with fresh process-only secrets and an explicit port-only env file, no local .env import. Both production Dockerfiles built from local cache at 7334861 with dependency proxies pointing at closed loopback. A first network-disabled cold install missed its cache. An intermediate drill used matching local dependencies and freshly compiled web assets. Final drill used the unchanged production Dockerfiles. Compared the 52 API application files to local source bytes. Pinned non-root runtime users, separated credentials, networks and volumes, bounded logging and restart policies remained intact. Only the temporary web loopback port was published. Test override selected local image tags and made evaluator egress internal. No public TLS, host firewall, production capacity or off-server encrypted backups were probed.

With a unique disposable project, used `up -d --no-build --pull never --wait`, `nginx -t`, `alembic check` in each API and `python deploy/smoke.py review <port-only-file>`. Only malformed or unbound evaluator requests reached the local proxy. A stopped evaluator database produced evaluator liveness 200 and readiness 503 while reviewer readiness and authenticated reads continued. Restarted both APIs and web. The reviewer session and pending address proposal survived, confirmed to the simulated ledger, and subsequent STOP suppressed further replies. In-memory custom-format pg_dump and single-transaction pg_restore into new disposable databases matched 0009 and counts across 24 reviewer and 12 evaluator tables.

The first rollback comparison reused the session variable for table counts. Corrected the local drill and repeated from fresh volumes. Restored both APIs to 811c280 from an allowlisted archive with the identical dependency lock and cached interpreter environment, then switched both back to 7334861. Smoke, version checks, Alembic checks, original case identity and STOP suppression passed on both revisions with the same volumes. Retired only the generated Compose projects, test volumes and dedicated regression database. No production restore or credential usage. Code review and local fixture results are bounded evidence.

- P0 in the starting checkout — STOP during the permit wait and stale consent after a disputed address. Both fixed and covered. No outstanding reproduced release-blocking failure in the candidate.
- P1 before a production switch — obtain owner approval, recheck the actual host and image versions, drain, restore fresh encrypted backup pairs, verify both APIs and public HTTPS. The previous code lacks the new protections. Keep traffic paused if reverting would allow an unsafe send.
- P1 residual risks — a delayed new delivery ID lacks a proposal reference, committed outbound HTTP cannot be recalled, and ambiguous read-back may require manual reconciliation. In-memory evaluator sessions must reopen after restart. The two unresolved consent cases and all language quality flags require human judgement. Organizer guidance on STOP and Sunday remains open.
- P2 — broader independent language measurement, per-visitor fairness beyond existing global limits and a separately approved inference experiment only if new evidence supports it.

The final scope check used a path allowlist, credential-pattern scan, ignored dataset and secret checks, original test deletion guard, and whitespace check. Agent tooling was untouched. The application commit is recorded above. Resolve the documentation receipt with `git log -1 --format=%H -- docs/PHASE_8C_PROGRESS.md`. Next step is owner review of the [8C.5B procedure](DEPLOYMENT.md). No permission to deploy or push is inferred. Stop at local acceptance.
