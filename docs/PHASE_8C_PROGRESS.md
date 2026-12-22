# Phase 8C local acceptance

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
