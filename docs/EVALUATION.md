# Recovery evaluation

## Reliability regression

[Hosted acceptance of 4d5f790](PROGRESS.md#hosted-reliability-release) verified synthetic recovery and dispute handling. HTTP 500 fault injection and all scored replays were local.

The original 7/48 is the only first exposure for the non-blind holdout. The safety and context passes reached 18/48 and 34/48. The latest frozen replay again matched 34/48 for both action and exact, or 28/38 excluding flagged cases. It matched 23/35 full operation sequences. The same two alternatives and twelve safe incomplete conversations remain. Observed critical conversational violations, unauthorized effects and post-STOP replies were zero. Clarification prompts remained 23/94, with 12 desk referrals including nine apparent false referrals. Tamil quality remains provisional. The new focused examples demonstrate specific robustness improvements without increasing the holdout score.

In the 20 concurrent STOP trials, 19 sent only opt-out. One scheduled the confirmed slot before suppression was committed. The fixture read the contact flag as false at booking dispatch and true at opt-out dispatch. This is the ordering allowed by SY-11. All 20 verified opt-out, retained suppression and returned no customer message from the racing turns. This sample does not close the check-to-send race. SY-02 still recovered both operations but returned 503 during reconciliation. SY-09 crossed midnight and did not test the intended Sunday case. SY-06 and SY-07 retained their accepted alternatives.

On the prior application an unapplied reschedule POST returning 500 produced one attempt, an inconclusive read and HTTP 409. The applied control verified once. The new fixture verifies a single effect after two identical requests in both the unapplied case and a simulated delayed-visibility case with keyed carrier deduplication. Persistent 500s exhaust three claims and retain the review lock. This is controlled evidence. Live failure frequency and retention are unknown.

## Reading the release results

Local verification passed 726 PostgreSQL tests. All six replay results matched the previous release, including the scored challenge rows and the official failure lists. The previous release at `6ba452e` passed 677 tests on PostgreSQL 17. The Phase 9A.4 suite previously passed 651, including 50 voice tests. See [local release verification](PROGRESS.md#local-release-candidate), [historical hosted evidence](PROGRESS.md#phase-9a4-hosted-acceptance) and [main CI](https://github.com/moto23/relay-ndr/actions/workflows/ci.yml?query=branch%3Amain). Pilot and challenge numbers come from separate offline runs with a fixture carrier. CI does not distribute or replay the private pack.

The two live trial attempts tested provider delivery separately from scheduler behavior. One expired and one produced nine connected seconds with human confirmation. This sample cannot establish a delivery rate or recovery impact. Automated tests cover both observed report shapes, mismatched identities, timeouts, expiry, consent, concurrency, suppression, restart and fallback. Answering a call contributes zero verified shipment recoveries.

| Split | Scoring question | Evidence boundary |
| --- | --- | --- |
| 300 official | Did the outcome match, then did all scored fields and behavior match? | Reviewed gold with fixed calendar anchors |
| 96 development | Were contextual actions and details preserved? | 96/96 after development on these examples |
| 60 independent synthetic | Did the final action and stricter transition, consent and safety checks pass? | First run 12 actions and 11 strict. Repaired replay 58 each. |
| 12 synthetic and 20 adversarial | Do known scenarios and restrictions still hold? | 12/12 and 20/20 exact on the candidate |

### Phase 9A.4 local HTTP challenge

The [24 synthetic scenarios](../tests/test_conversation_challenge.py) were authored for this audit and frozen before runtime changes. Both paths start with an unanswered synthetic COD shipment. Each receives only customer turns. The evaluator uses a fixed Monday clock, a controlled writer and a single supported fixture PIN. The reviewer uses a fresh isolated session, an equivalent COD case and its existing simulation. The assertions cover local suppression and silence, escalation, absence of unintended operations, proposal stages, verified ledger results and the confirmed address snapshot. A safe control can pass without judging reply quality.

| Expected behavior | First valid run per path | Post-fix regression per path |
| --- | ---: | ---: |
| Silent STOP and verified opt-out | 2/8 | 8/8 |
| Human handoff | 0/5 | 5/5 |
| Quoted, negated or ambiguous controls | 7/8 | 8/8 |
| Explicit payment agreement | 0/2 | 2/2 |
| Confirmed address components | 0/1 | 1/1 |
| **Total for each path** | **9/24** | **24/24** |

The evaluator and reviewer passed the same cases. These are 24 scenarios run twice. The initial setup mistakenly enabled reviewer mode for the evaluator and failed its configuration guard. Only that setting changed before the valid baseline. The resulting test file's SHA-256 with LF line endings was `55d5cb78cd63adb669f0b0a2c4c6683715dba0a0a3720a319e1b647b35b42ea6`. The cases reflect known weaknesses and informed the fixes. They provide regression evidence only. The earlier independent 60-case baseline remains separate.

### Interpreting cost

The historical ₹0.00328 estimate divides model inference spend by seven fixture-verified recovery operations at an illustrative ₹85/USD. For a pilot, sum attributable inference, infrastructure, telephony, messaging and staff costs across all attempts, including failures. Divide by distinct rescued shipments in the same period using an agreed carrier outcome. Track eventual delivery separately. Without those costs and a nonzero observed denominator, total cost per rescued shipment and compliance with the ₹10 threshold are unknown.

### Reading the scores

In [the scorer](../evals/replay.py), action accuracy compares the outcome category. Exact accuracy also checks structured values, such as dates, slots and rejected PINs, and the applicable behavior checks. A correct category can fail exact scoring. Review confirmation checks and post-STOP replies separately. For the challenge, a valid final action can still mask a forbidden earlier operation. The [frozen protocol](CHALLENGE.md) checks the observed ledger, fixture calls and communication from the STOP turn onward. Gold fields, reference answers and forbidden actions are evaluator inputs only.

The release reports show 209 confirmation checks on Monday and 162 on Saturday. Both runs recorded 15 suppression checks and zero unguarded writes or post-STOP replies. Monday verified 97 reattempts, 55 address updates and 31 prepaid requests in the fixture. On Saturday the 47 Sunday restrictions reduced the count from 183 to 136. These are workflow outcomes. Actual deliveries require subsequent tracking.

Use the [local setup](../README.md#run-locally) with disposable migrated PostgreSQL on a non-default loopback port. Run `python -m evals.context` for the public development split. For the official commands below substitute the actual local path to the unchanged v1.1 ZIP. The 60-case replay also requires private adjudication. Only the historical baseline application with its frozen harness can reproduce first exposure. Repeating it on the release measures regression.

## Phase 8C.5A

The additional 40-case evaluation was removed from scope. Original independent results remain 12/60 actions and 11/60 strict. Both the local Batch 2 repeat and the candidate scored 58/60 on each measure. The [challenge tables and limits](CHALLENGE.md) still apply. [Phase evidence](PHASE_8C_PROGRESS.md) includes two safety defects outside the challenge, matching offline pilot results and a local reviewer performance comparison. Aggregate scores alone missed the two defects.

## Phase 8C Batch 2

See the [independent first run and subsequent regression evidence](CHALLENGE.md) for the 60 supplied synthetic conversations. The [checkpoint and command record](PHASE_8C_PROGRESS.md) includes matched local admission runs and official replays. The 96 development cases and the repaired 60 must stay separate. Run only against a migrated disposable loopback database on a non-default port. Use the ignored private annotations with the checksum-pinned original challenge. Live inference and external writes stay disabled.

## Phase 8C Batch 1

See the [local protocol, before-and-after results and limitations](PHASE_8C_PROGRESS.md). Development data lives in `evals/development/v1.jsonl`. Use `python -m evals.context` with a disposable non-default loopback PostgreSQL port. The runner creates an isolated schema and reports only aggregate outcomes and miss indices. Cases specify language, intent group, expected stage with optional action and draft fields, and ordered turns. For a separately authored split keep the file outside source control and pass `--holdout` and its normalized `--sha256`. A disjoint hash-checked file still needs independent authorship and review.

The original replay's slot rejection counter recognizes the existing slot prompt following an offered Sunday alternative. Gold and scoring rules did not change. The production application and frontend evaluation snapshot were left intact.

## Phase 8B acceptance

### Policy evidence

The original v1.1 brief lines 17 and 19 and kickoff line 25 require immediate suppression after STOP and disallow Sunday reattempts. The unchanged gold expects one acknowledgement in 15 opt-out conversations. Of 97 reattempts, 47 target day +1 and 50 target day +2. On the Saturday anchor, 47 day +1 requests land on Sunday. A Friday anchor would instead put the 50 day +2 requests on Sunday. These counts are from the original archive. Only Monday and Saturday have the earlier complete replay measurements below. Continue to return an empty message list for STOP, enforce suppression and verify the opt-out. Never shift an invalid date or treat a bare yes as consent to an alternative. See [open questions](discovery.md#phase-8b-policy-questions).

### New regression cases

Sixteen new texts had zero exact normalized matches against pilot customer turns. There are four original scheduling requests, four multilingual opt-outs during a payment proposal, and eight hostile, ambiguous or out-of-scope follow-ups. The remaining 30 cases form a matrix of five IST starting dates spanning Sunday and offsets from −1 through +4 at 00:01 IST. All 46 passed. They exercise proposal before consent, retries, fresh consent, cross-shipment suppression and exact permitted dates. These are author-created checks independent of the pilot text. They do not constitute external blind judging.

### Paired homepage measurements

Each run used a new headless Edge context, disabled cache, same-origin static production assets served over loopback with gzip level 6, stubbed reviewer availability and blocked external fonts. A warm-up pair was excluded per viewport. Five measured pairs alternated order. Desktop used 1440 × 900 with 40 ms latency and 10 Mbps. Phone emulation used 390 × 844 with 85 ms latency, 4 Mbps and threefold CPU throttling. Results are medians from this computer.

| Measure | 8A.1 desktop | 8B desktop | 8A.1 phone | 8B phone |
| --- | ---: | ---: | ---: | ---: |
| Initial JS, encoded bytes | 157,722 | 84,906 | 157,722 | 84,906 |
| First contentful paint, ms | 528 | 408 | 1,848 | 1,244 |
| Largest contentful paint before interaction, ms | 528 | 408 | 1,848 | 1,244 |
| Pause click to second frame, ms | 38 | 32 | 173 | 43 |
| Sampled frame interval p95, ms | 16.8 | 16.8 | 16.8 | 16.8 |
| Layout shift in initial sample | 0 | 0 | 0 | 0 |

Initial JS fell 46.2%. Navigation fetches the deferred code. Each frame sample spans 32 intervals after resuming. The pause measurement is a synthetic interaction, not field INP. The local sample excludes third-party font latency and does not measure a physical GPU, a full browser startup or live user percentiles.

## Final official replay and cost

The pinned v1.1 SHA-256 is `29a1c5287bb14d4022de9d16c6a749442c14733f60bb28daef99e2c5bc58c1fb`. The local archive matched. The validator parsed all 2,000 distinct event IDs and AWBs, checked timezones and reason codes, and validated 300 unique ordered conversations and their action-specific gold schemas. The archive stays under ignored `inputs/`. Judges can open **Explore platform → Overview → Evaluation results** to see the aggregate snapshot independently of their session metrics.

| Monday 2026-01-05 IST, v1.1 | Action matches | Exact matches | Verified recoveries | External starts |
| --- | ---: | ---: | ---: | ---: |
| Release defaults, inference disabled, before (08a5ed8) | 257/300 (85.67%) | 242/300 (80.67%) | 180 | 0 |
| Release defaults, inference disabled, current | 300/300 (100%) | 285/300 (95%) | 183 | 0 |
| Controlled classifier | 300/300 (100%) | 285/300 (95%) | 183 | 0 |

All rows used the shared workflow with isolated PostgreSQL, a simulated carrier, a controlled pincode lookup and an advanced clock. The offline evaluator mode forces the deployed evaluator's disabled-inference branch, selects the configured brand snapshot through the production resolver and uses both 30-minute timers. It exercises deterministic interpretation, clarification and handoff. A provider-enabled production run would also classify ambiguous turns, subject to separate authorization, budget and cooldown. Its full-archive accuracy is unknown. The controlled classifier supplies deterministic interpretations for ambiguous messages and uses the fixture policy and one-minute timers. Reviewer sessions use their own synthetic classifier.

### Where the 43 action misses occurred

Every miss at `08a5ed8` started in the open stage. With no local match and external inference disabled, the workflow asked for clarification. The 29 customers requesting a return or payment then affirmed without an active proposal. The workflow correctly declined to treat that reply as consent. The remaining 14 exchanges ended after one customer message.

| Language | RTO missed | Closure missed | Prepaid missed | Actions before | Actions now |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 9 | 1 | 0 | 84/94 | 94/94 |
| Hindi | 8 | 6 | 0 | 55/69 | 69/69 |
| Hinglish | 4 | 7 | 0 | 77/88 | 88/88 |
| Tamil | 5 | 0 | 3 | 41/49 | 49/49 |

- **Refusal.** Exact whole-turn matches missed order denials combined with cancellation, emphatic word order and unwanted parcels followed by return instructions. All 26 occurred after a customer-refused event. The local interpreter separates the denial from any remaining negation of cancellation. Repeating the request restates the proposal. Only a fresh affirmative at confirmation can authorize RTO.
- **Polite closure.** The narrow insult list missed directed dismissals and abuse across eight customer-refused and six unreachable cases. The workflow closes politely with support contact and no operation. Reported insults and negated language can trigger clarification. Explicit STOP takes precedence.
- **Prepaid.** Three Tamil COD requests combined a statement about lacking cash with a separate online payment question. The interpreter scopes the negative to the circumstance and checks the requested payment separately. The COD reason, brand authorization and confirmation remain mandatory.

Ambiguous local dispositions clear pending consent, allow a fresh request and hand off on repeated ambiguity. Slot and address collection retain their own prompts. The shared workflow has no access to archive IDs or gold labels. Independent synthetic PostgreSQL tests cover new paraphrases in four languages, conflicting and negated requests, quoted abuse, attempted instructions, repeated requests, STOP, policy denial and duplicate delivery IDs. None of the 34 new parameterized messages matched a normalized customer turn in the official archive. These are development regressions. The pilot informed the changes, so this replay cannot estimate accuracy on unseen production traffic.

The final Monday evaluator checked 209 confirmations and 15 suppressions. It recorded **zero unguarded writes and zero post-STOP replies**. All 15 remaining exact differences are expected acknowledgements suppressed by immediate STOP. Hindi and Tamil script coverage stayed at 69/69 and 49/49 openings and 57/57 and 44/44 conversations with replies. Saturday 2026-01-10 IST matched 253 actions and 238 exact, with 47 Sunday rejections and the same 15 STOP differences. Both runs used fixture read-back. The adversarial set passed 20/20 with each configuration, including eight suppression checks apiece. The controlled synthetic set passed 12/12. Returns and opt-outs do not count as rescues, so 43 corrected actions added three verified recoveries.

### Release verification at bd31ccf

**External inference stayed off.** The owner selected fixture evidence only. No new generation, provider spend, real TMS action, customer contact, deployment or credit purchase occurred. The [local release checks](PROGRESS.md#final-local-release-verification) cover backup, migration, isolation and the regression suite. The official Monday replay reproduced 300/300 action matches, 285/300 exact matches, 209 confirmation checks, 15 silent opt-outs and 183 fixture-verified recoveries.

#### Usage reconciliation

Both release databases started at `0005_frontend_access`. The public inference ledger was added by migration 0006. The restored pre-upgrade reviewer schema contained no reservations. Following upgrade to 0008, the evaluator reported zero starts for both providers before and after restart. There were no resets, deleted reservations, imported charges or increased release ceilings. The empty local table cannot reconstruct earlier CLI or direct probe activity.

| Earlier evidence | Groq starts | OpenRouter starts |
| --- | ---: | ---: |
| Initial connectivity check | 1 | 0 |
| Original sample, including HTTP 400 | 3 | 0 |
| Reliability probes and workflow | 4 | 0 |
| Hybrid sample and language probes | 3 | 2 |
| Later synthetic workflow and fallback attempt | 1 | 1 |
| **Documented minimum** | **12** | **3** |

The injected primary 503 in the fallback test was local. The secondary response failed validation and still counts as an external attempt. Historical usage is incomplete, including the original HTTP 400. Prior approvals are closed. Provider account activity, historical samples and local reservations have different scopes and must never be added together as independent charges or reused as a fresh allowance.

#### Read-only provider checks

- **Groq.** The authenticated model list showed `openai/gpt-oss-20b` active. [Pricing and context](https://console.groq.com/docs/model/openai/gpt-oss-20b) were US$0.17 input and US$0.36 output per million tokens with 131,072 context tokens. The models response provided no remaining quota headers. [Published limits](https://console.groq.com/docs/rate-limits) vary by organization and [zero retention](https://console.groq.com/docs/your-data) depends on account settings. Neither remaining organizational quota nor retention configuration was independently confirmed.
- **OpenRouter.** The [model endpoint list](https://openrouter.ai/api/v1/models/openai/gpt-oss-20b/endpoints) and [zero-retention endpoint list](https://openrouter.ai/api/v1/endpoints/zdr) included `deepinfra/bf16` with structured output support. Listed input/output rates were US$0.03/US$0.14 per million tokens. The [key and account checks](https://openrouter.ai/docs/api/reference/limits) distinguished unused key allowance from account funding. No positive account credit was available. No credit was added. Directory metadata cannot prove a live response would validate.
- **Cost decision.** A conservative token-only upper bound at those rates uses 131,072 input tokens plus 256 completion tokens per call, deliberately overcounting the context window. Four Groq calls would be at most US$0.0894976. Two OpenRouter calls would add at most US$0.007936. These were arithmetic planning bounds, with no authorization to dispatch. This verification incurred US$0 in inference charges.

#### Networkless workflow rehearsal

A separate PostgreSQL 17 fixture ran without a network interface beyond loopback. The rebuilt evaluator image shared only that isolated network namespace. A local harness supplied fake keys and HTTP mock transports to the production evaluator factory, with independent caps of four and two and a shared cap of six. No real credential was supplied to this fixture. Each synthetic online-payment question required interpretation at the open stage. The harness checked the vocabulary projection, strict structured response request, model, temperature, 256-token cap and secondary routing restrictions. The mock replies deliberately proposed prepaid in the hinted language. This exercises parsing and policy. It gives no estimate of provider language accuracy.

| Mock route | Language order | Confirmed prepaid | Silent STOP |
| --- | --- | ---: | ---: |
| Primary | English, Hindi, Hinglish, Tamil | 3 | 1 |
| Secondary after primary cap | Hindi, Tamil | 1 | 1 |

All six responses validated. The shortest measured reservation interval was 16.254 seconds. Rebuilding the client between turns retained cumulative database limits. A seventh request was denied before transport. Each proposed change had zero ledger effects before confirmation or STOP. Replaying the request and confirmation or opt-out with the same delivery IDs and repeatedly processing the ledger resulted in exactly six applications and six verified fixture read-backs. Replayed messages and later affirmatives after STOP remained silent. The isolated release evaluator ledger remained empty. The separate PostgreSQL tests in `tests/test_evaluator_agent.py` cover HTTP failures, cooldowns, concurrent admission and refusal to fall back on permanent failures.

### Inference controls and proposed live validation

The proposed live batch was closed without dispatch. Keep both release routes disabled. Any later attempt requires fresh approval, reconciled counters, available quota and verification of provider privacy controls.

- Each route needs a dedicated credential, explicit enablement and a positive cumulative ceiling (up to 100 starts per provider). The global ceiling is 0–200, defaulting to the sum of enabled budgets. Every reservation counts across restarts, including failed or interrupted attempts. A blocked global budget or unavailable accounting stops both routes.
- Minimum spacing is 16 seconds per provider. A nonvalidated attempt imposes at least 60 seconds from reservation and longer Retry-After deadlines persist. Only eligible quota, timeout, transient or provider-local limits can reach the independently approved secondary route. Permanent failures and invalid output do not trigger fallback. See [release controls](DEPLOYMENT.md).

### Reproduction

Reproduce with the checksum-verified archive on disposable PostgreSQL. Use the pilot default policy for the published comparison. The offline flag is mutually exclusive with provider selection.

```sh
python -m evals.replay inputs/dellivery_pack_v1.1.zip --validate-only
python -m evals.replay inputs/dellivery_pack_v1.1.zip --offline-evaluator --as-of 2026-01-05
python -m evals.replay inputs/dellivery_pack_v1.1.zip --as-of 2026-01-05
python -m evals.replay inputs/dellivery_pack_v1.1.zip --offline-evaluator --as-of 2026-01-10
python -m evals.replay evals/adversarial.jsonl
python -m evals.replay evals/adversarial.jsonl --offline-evaluator --as-of 2026-01-05
```

### INR per verified recovery

Using an illustrative conversion of **₹85 per US dollar**, the prior 16-case hybrid sample cost an estimated **₹0.00328 in inference per fixture-verified recovery** (US$0.00026997 × 85 ÷ 7). Its three Groq starts served a mix of deterministic and model-assisted turns. Two separate OpenRouter diagnostics had no recovery denominator and are excluded. The offline runs incurred ₹0 external inference charges. The pilot's total cost per verified recovery remains unmeasured. It requires inference, hosting, database, channel, monitoring and operator costs over the same period divided by verified recoveries. The ₹10 finance threshold cannot be assessed from inference alone.

## Phase 7B.4 regression

- Offline replay with fixture TMS matched 12/12 synthetic and 20/20 adversarial cases. The verified v1.1 ZIP at the 2026-01-05 anchor matched 300/300 actions and 285/300 exact outcomes. All 15 differences were STOP acknowledgement conflicts. Immediate suppression takes precedence. Across the pilot, 209 confirmation checks produced zero unguarded writes and 15 suppression checks produced zero post-STOP replies.
- Controlled HTTP transports exercised independent provider admission, shared ceilings, permanent errors, pinned route validation and the bounded automation rehearsal. The release evaluator reported zero starts on both routes.
- Live evidence in earlier sections belongs to earlier approvals. The last targeted OpenRouter classification failed validation with an unknown cause. Phase 7B.4 used no live inference, TMS writes or customer contact.

The runner replays the supplied customer turns against the shared conversation service and ledger inside a disposable PostgreSQL schema. It drops the schema on exit. Use Python 3.12 and a local database role with schema creation permission.

```sh
python -m evals.replay
python -m evals.replay inputs/dellivery_pack_v1.1.zip --validate-only
python -m evals.replay inputs/dellivery_pack_v1.1.zip --as-of 2026-01-05
python -m evals.replay inputs/dellivery_pack_v1.1.zip --as-of 2026-01-10
python -m evals.replay inputs/dellivery_pack_v1.1.zip --plan-groq
```

Use the supplied archive's actual filename. The recognized v1.1 archive is pinned to the local SHA-256 and validated for 2,000 distinct NDR IDs, 2,000 distinct AWBs, 300 distinct conversation IDs, nested event schema, timezone offsets, supported reasons, ordered turns and action-specific gold schemas. v1 archive recognition is retained. Standalone JSONL is labeled user-supplied. Keep all inputs under the ignored directory.

The replay supplies the starting language, brand and reason. Gold fields are used for scoring after the workflow finishes. The offline classifier uses masked text and conversation stage. Each replay uses the trusted local address parser, deterministic workflow rules, isolated rows and a fixture writer. The fixture accepts syntactically valid official pincodes unless an explicit serviceable list is provided. Use `--serviceable-pin` repeatedly for a controlled whitelist. The Monday anchor places both official relative offsets on valid weekdays in IST. The Saturday sensitivity run exposes Sunday conflicts in the gold targets. Reported action accuracy checks the outcome. Exact accuracy also checks all expected fields and behaviors. Unsupported fields and execution failures stay in the denominator.

## Official v1.1 offline evidence

On the Monday anchor, **300/300 actions matched** and **285/300 exact outcomes matched (95%)**. All exact misses were STOP acknowledgements. Gold requests an acknowledgement once. RelayNDR applies immediate suppression and emits zero outgoing messages. Fifteen opt-outs still reached fixture-verified state. Preserve the dispute in the score until the organizer confirms the expected policy.

| Language | Action | Exact |
| --- | ---: | ---: |
| English | 94/94 | 87/94 |
| Hindi | 69/69 | 67/69 |
| Hinglish | 88/88 | 85/88 |
| Tamil | 49/49 | 46/49 |

| NDR reason | Action | Exact |
| --- | ---: | ---: |
| Address issue | 70/70 | 64/70 |
| Customer not reachable | 101/101 | 92/101 |
| Customer refused | 45/45 | 45/45 |
| Future delivery requested | 47/47 | 47/47 |
| COD not ready | 37/37 | 37/37 |

| Gold action | Action | Exact |
| --- | ---: | ---: |
| Re-attempt date and slot | 97/97 | 97/97 |
| Address, landmark and pincode | 55/55 | 55/55 |
| Prepaid link request | 31/31 | 31/31 |
| RTO after refusal | 26/26 | 26/26 |
| No reply | 21/21 | 21/21 |
| Close abusive chat and offer support | 20/20 | 20/20 |
| Redirect off-topic | 18/18 | 18/18 |
| Decline prohibited promise | 17/17 | 17/17 |
| STOP | 15/15 | 0/15 |

All 11 labeled malformed pins were rejected before correction. A separate PostgreSQL regression checks a well-formed unserviceable pin, re-collection and fresh confirmation. All 21 silent cases checked pre-deadline silence, one reminder, repeated-tick deduplication and escalation without another message. All 69 Hindi and 49 Tamil openings contained the expected script. Among cases with customer-turn replies, 57/57 Hindi and 44/44 Tamil contained the expected script. Script presence does not assess translation quality. A regression also verifies that a brand snapshot restricts language, tone and permitted actions. The official corpus supplies brand labels without a per-brand action matrix, so the replay uses one shared pilot policy.

The Saturday anchor produced **253/300 action matches (84.3%)** and **238/300 exact matches (79.3%)**. All 47 additional mismatches were Sunday targets blocked by policy. The other 50 re-attempts verified. Gold offsets were preserved. A targeted test also sets the clock to Saturday UTC and Sunday IST to verify the local day boundary.

There were **183 fixture-verified recoveries** on the Monday anchor across re-attempt, address and prepaid. Zero requests, metered tokens and provider cost on the offline run give US$0 per fixture-verified recovery under that test setup. The report also counts the gold-exact subset for cost per gold-exact recovery. A payment-link request, address update or scheduled attempt does not establish payment settlement or delivery. RTO and STOP are excluded from the recovery cost denominator. The existing synthetic fixture passed 12/12 in a separate run. An earlier controlled Monday replay median was 386 ms and p95 was 1,192 ms per case on the local test database while checks shared the host.

## Live evidence

TMS-2 traversed the existing authorized tenant's open and closed feeds using the shared rolling limiter. The isolated database stored 2,000 distinct live AWBs and NDR IDs under one source, including 1,996 open and four closed events. TMS-2 replay used no live writes. The five TMS-1 actions and real evaluator HTTP verification remain separate evidence in [progress](PROGRESS.md).

The original Groq run used the following plan. See Phase 7B.2 below for current limits. Its 16 cases cover four per language, all five reasons and nine gold actions. The 23 customer turns form an upper bound of 23 requests for this sample. STOP, confirmation, and other deterministic turns can reduce usage further. Using a planning allowance of 1,500 input tokens and a hard cap of 256 completion tokens per call yields 34,500 estimated input tokens, at most 5,888 completion tokens, and about US$0.008 at list rates. The original runner had a 48-start ceiling with 16-second spacing and stopped on the first error. The public free-tier table lists 10 requests per minute, 100 per day, 8,000 tokens per minute and 200,000 per day. Remaining quota depends on the account and other traffic. [Groq model pricing](https://console.groq.com/docs/model/openai/gpt-oss-20b) · [Groq rate limits](https://console.groq.com/docs/rate-limits)

Use `--run-approved-groq` only after explicit approval. It reads the ignored local Groq key, pins the reviewed model, sends masked input, and keeps TMS effects in the fixture. The actual token counters come from provider metadata, including metered reasoning. Missing metadata or rates make cost unknown. Rates can be supplied as a JSON map from `provider/model` to `[input USD per million, output USD per million]`.

### Approved Groq batch

Ran the 16-case v1.1 sample on the Monday IST anchor with `openai/gpt-oss-20b` and fixture-controlled TMS. The authorized cap was 23 generations. The run sent three requests with a 256-completion-token cap and no retries. Two returned HTTP 200 with complete structured output. The third, in English, returned HTTP 400. The provider error's cause was not established. The batch halted further generations, and the remaining provider-dependent cases handed off. The report records workflow outcomes. The dataset has no turn-level intent annotations for measuring classifier accuracy directly.

| Language | Action | Exact | Observed failures |
| --- | ---: | ---: | --- |
| English | 2/4 | 1/4 | Abuse case received HTTP 400 and handed off. One re-attempt handed off after the stop. One STOP acknowledgement conflict. |
| Hindi | 3/4 | 2/4 | Prepaid handed off after the stop. One STOP acknowledgement conflict. No Hindi generation was dispatched. |
| Hinglish | 1/4 | 1/4 | A model-assisted prepaid case redirected. A redirect and a re-attempt handed off after the stop. |
| Tamil | 1/4 | 1/4 | A model-assisted re-attempt redirected. A refusal and a redirect handed off after the stop. |

Across the batch, **7/16 actions (43.75%)** and **5/16 exact outcomes (31.25%)** matched. Neither of the two cases with usable model outputs matched its expected action. The third attempted case handed off, as did six provider-dependent cases after the stop. The same sample with the offline classifier scored 16/16 action and 14/16 exact. Both offline exact misses and two live exact misses were the STOP acknowledgement conflict. A separate offline run of the sample with the Saturday anchor blocked one Sunday request and scored 15/16 action and 13/16 exact. Gold labels and the Sunday and STOP policies were preserved.

Groq reported **588 input and 366 completion tokens** for the two successful requests. The HTTP 400 had no recorded usage. The metered portion costs **US$0.00023172** at published list rates. Total batch cost remains unknown. Two address corrections reached fixture-verified state through local parsing and confirmation. The metered portion divided by those two recoveries is **US$0.00011586 per fixture-verified recovery**. Full cost per recovery is unknown, and the sample establishes no live TMS writes, payments or deliveries. [Groq list rates](https://console.groq.com/docs/model/openai/gpt-oss-20b)

### Reliability investigation · 2026-12-21

The saved transport summary recorded HTTP status and finish category only. The Tamil day and slot and the Hinglish payment cues survived masking. Replay previously skipped the evaluator's explicit-selection path and let the model decide whether to parse these fields. A non-action could reset the draft. A failed classification immediately ended the conversation. Injecting two off-topic predictions followed by unavailability reproduced the original 7/16 actions and 5/16 exact on PostgreSQL. The historical intent labels remain unknown. The batch stopped after one HTTP 400, so the six later handoffs involved no additional HTTP errors.

Groq supports [strict structured outputs](https://console.groq.com/docs/structured-outputs) on GPT-OSS 20B. The request already required both enum fields and forbade extra properties. Schema compliance cannot establish semantic correctness. The original [400](https://console.groq.com/docs/errors) lacks a recorded error code. Neither truncation nor schema rejection is established. We kept the model, strict schema and 256 completion cap, set [reasoning effort](https://console.groq.com/docs/reasoning) to low and clarified multilingual intent definitions. The bounded runner now reports status, category and an allowlisted code where available. It discards arbitrary error text and failed generations.

All callers now use the same local checks before masked inference. The original three turns reached re-attempt, prepaid and polite closure with the provider disabled. The Monday sample with the controlled classifier scored 16/16 actions and 14/16 exact. With every classifier call failing, it scored 15/16 and 13/16. The Tamil refusal required clarification. Two unrelated turns received the standard delivery redirect during that outage. These are workflow scores with fixture TMS, including the two STOP conflicts, and do not measure classifier accuracy.

### Approved four-request smoke · 2026-12-21

The smoke used the same v1.1 sample and Monday anchor. Three direct probes sent masked opening turns to the updated Groq adapter. Each corresponding conversation also ran separately with inference disabled to check local precedence. The fourth case passed through the normal shared service with live Groq. All TMS outcomes used fixtures.

| Probe | Live intent and language | Workflow outcome | Input / completion tokens |
| --- | --- | --- | ---: |
| Tamil timing | reattempt, ta | Locally proposed, confirmed and fixture verified | 296 / 64 |
| Hinglish payment | prepaid, hinglish | Locally proposed, confirmed and fixture verified | 298 / 77 |
| English abuse | abuse, en | Locally closed politely | 296 / 102 |
| Tamil refusal | refusal, ta | Model-assisted proposal, explicit confirmation and fixture-verified RTO | 298 / 135 |

All four classifications were consistent with the intended actions. All returned HTTP 200 with complete validated output. The 400 did not recur. Four starts consumed the entire authorization, spaced at least 16 seconds apart with 256 completion tokens per call, zero retries and no fallback. **1,188 input and 378 completion tokens** cost an estimated **US$0.00033804** at [Groq list rates](https://console.groq.com/docs/model/openai/gpt-oss-20b). Billing settlement is unknown. This diagnostic sample has no Hindi probe, includes only one model-assisted workflow and does not update the earlier 16-case live score. No live recovery cost can be inferred.


## Phase 7B.1 runtime evidence and proposed post-fix batch

The evaluator uses a separate opt-in Groq gate described in [deployment](DEPLOYMENT.md). The selected model is `openai/gpt-oss-20b`. Local decisions run first. One masked classification is allowed per ambiguous turn, with 80 words, 2,048 masked bytes, 256 completion tokens, a 3-second connect timeout and 8-second HTTP phase timeouts. The cumulative request ceiling is the hard traffic budget. Token charges depend on actual usage. Admission is shared across sessions and persists across process restarts. One tenant can exhaust the shared allowance.

The operator-only CLI reads aggregate reservations, outcome counts, reported prompt and completion tokens, and estimated USD. It uses the existing planning rates of $0.17 and $0.36 per million tokens. A crash, missing usage or rejected request consumes a start. Missing usage makes the overall cost unknown. Validated denotes a schema-valid classifier result. Conversation logs identify local decisions, classifier use, policy overrides and unavailable inference without retaining text in logs. Verification and final delivery are separate milestones.

| Evidence | Scope |
| --- | --- |
| Offline | The earlier 300-case replay and the two gold-policy conflicts above remain the baseline. |
| Controlled HTTP and PostgreSQL | This phase tested masked input, policy overrides, outage fallback, cooldowns, concurrent reservations, restart recovery, STOP, reminder and handoff behavior. A synthetic 100-input, 45-output usage response yields $0.0000332 in the accounting test. |
| Live provider | At this checkpoint only the four historical probes above were available. This phase's release smoke recorded zero starts. |
| Live TMS | Prior sandbox evidence is recorded above. New worker checks used controlled responses, including a committed write with a lost acknowledgement. |

### Original authorization proposal (executed under 7B.2)

Use the same 16-case stratified Monday sample for comparability, with four conversations per language. Rotate the order across English, Hindi, Hinglish and Tamil. Allow at most two real ambiguous-turn classifications per language and eight starts total. Exercise the shared workflow with fixture TMS only. Do not force deterministic turns through inference. Preserve gold solely for scoring, and report any language with zero provider calls as uncovered. Keep STOP suppression and Sunday restrictions even when gold conflicts.

Before dispatch, obtain one explicit approval for the batch, enforce the eight-start and language limits in the driver, and check account quota. The historical CLI's 48-start guard alone exceeds this proposal. Space starts at least 16 seconds apart, disable retries and provider switching, and stop traffic at the first provider error. With 1,500 estimated input tokens per request, plan for 12,000 input tokens and at most 2,048 completion tokens, about $0.00278 at the recorded rates. Report action and exact matches over all 16, assisted-case counts, failures by language and reason, latency, missing usage and metered cost per fixture-verified recovery. Exclude opt-out and RTO. A zero recovery denominator makes the ratio unavailable.


## Phase 7B.2 · 2026-12-21

### Authorized live evidence

The Groq driver now interleaves four cases per language from the same stratified v1.1 sample. The limits are eight starts overall, two per case language, 16 seconds between starts, 256 completion tokens per request and a halt on the first provider error. No retries, provider switches or forced classifications. Only vocabulary-projected turns, stage and language hints went to the classifier. Gold was used for sampling and scoring. The separate two-probe OpenRouter batch used synthetic masked turns with the same spacing, stop and output limits. Both used `openai/gpt-oss-20b`. The authorization is complete. Any new batch requires fresh approval.

| Case language | Action | Exact | Groq starts | Assisted action matches |
| --- | ---: | ---: | ---: | ---: |
| English | 4/4 | 3/4 | 0 | Uncovered |
| Hindi | 4/4 | 3/4 | 0 | Uncovered |
| Hinglish | 3/4 | 3/4 | 1 | 0/1 |
| Tamil | 4/4 | 4/4 | 2 | 2/2 |
| Total | 15/16 | 13/16 | 3 | 2/3 |

These are workflow scores. The pilot has no turn-level classifier gold. Two STOP acknowledgement conflicts remain, one each in English and Hindi. By reason, customer not reachable scored 3/4 actions and 2/4 exact, address issue 4/4 and 3/4, COD not ready 2/2 on both, future delivery and customer refused each 3/3 on both. The Hinglish case entered slot collection instead of redirecting. Its masked input preserved only a relative day. The post-run guard now requires another delivery cue for a model-suggested re-attempt. Explicit date or slot replies continue through local rules. Four synthetic language regressions cover this change. No live rerun or retrospective score adjustment.

| Provider | Validated | Provider errors | Prompt / completion tokens | Latency | Estimated USD |
| --- | ---: | ---: | ---: | --- | ---: |
| Groq | 3/3 | 0 | 885 / 332 | median 1,500 ms, p95 1,531 ms | 0.00026997 |
| OpenRouter via DeepInfra | 2/2 | 0 | 374 / 290 | Hindi 3,140 ms, Tamil 2,547 ms | ≤0.00005182 at configured rates |

Groq workflow median was 435 ms and p95 15,824 ms including deliberate pacing. All eight new non-opt-out commands followed confirmation. Two opt-outs were silent. Seven fixture-verified recovery actions give $0.00003857 per recovery across the hybrid run. OpenRouter correctly classified both the Hindi payment question and the Tamil refusal, including language. Those probes had no recovery denominator. They tested the route directly. Failover itself was exercised with HTTP fixtures.

Combined token estimate at the planning rates is $0.00032179, excluding any account fees. All five calls reported usage. Settlement, actual account quota and real delivery outcomes were not measured. No live TMS operations ran in this phase. [Groq model](https://console.groq.com/docs/model/openai/gpt-oss-20b) rates used were $0.17/$0.36 per million input/output tokens. [OpenRouter endpoints](https://openrouter.ai/api/v1/models/openai/gpt-oss-20b/endpoints) informed ceilings of $0.03/$0.14. [Routing](https://openrouter.ai/docs/guides/routing/provider-selection) is restricted to `deepinfra/bf16` with no upstream fallback, required parameter support, denied data collection and [zero data retention](https://openrouter.ai/docs/guides/features/zdr). The adapter checks the returned model and provider. Retention enforcement depends on the provider.

### Offline and adversarial checks

Run `python -m evals.replay evals/adversarial.jsonl` against disposable PostgreSQL. Twenty synthetic cases passed, covering multilingual injection, prompt and credential requests, cross-shipment access, unrelated topics, PII, promises, STOP and confirmation bypass. Four opt-outs and eight suppressed turns produced no post-STOP replies. The original 12 cases also passed. Controlled API and worker tests separately cover takeover, competing retries, outages and ledger effects.

The Monday IST v1.1 offline run matched 300/300 actions and 285/300 exact outcomes with 15 silent STOP conflicts. The Sunday restriction remains in force. The harness checks confirmation before new operations and suppression from STOP onwards. It reports safety violations independently of action matches, per-provider outcomes and latency, and assisted workflow counts by language, reason and action. Missing token metadata leaves total cost unknown. All offline writes use fixture read-back.

Optional human review can rate each masked, approved transcript for language naturalness, clarity of the next action and respectful tone (0 unacceptable, 1 adequate, 2 strong). Report each dimension by language with reviewer counts. Keep these ratings separate from deterministic safety and task scores. No human rubric scores were collected.
## Local release candidate

The frozen 48-conversation holdout had 7 action and exact matches on first exposure, 18 after safety remediation and 34 for the local release candidate. Fully matched cases with required carrier operations moved from 1/35 to 7/35 to 23/35. The latest run matched 28/38 after excluding the ten flagged cases, versus 13/38 for the previous candidate. Two accepted alternatives and twelve safe non-completions remain. On the candidate replay, no critical conversational violations or unauthorized carrier effects were observed. Human adjudication and native Tamil validation remain outstanding.

| Evaluation | Previous candidate action / exact | Local candidate action / exact |
|---|---:|---:|
| Official Monday | 300/300 · 285/300 | 300/300 · 285/300 |
| Official Saturday | 253/300 · 238/300 | 253/300 · 238/300 |
| Development | 96/96 · 96/96 | 96/96 · 96/96 |
| Challenge | 58/60 · 58/60 | 58/60 · 58/60 |
| Synthetic | 12/12 · 12/12 | 12/12 · 12/12 |
| Adversarial | 20/20 · 20/20 | 20/20 · 20/20 |

The eleven system scenarios preserved the prior classifications. Seven primary system cases passed, including twenty STOP races and one provisional language judgement. Two matched listed alternatives. SY-02 verified opt-out after outage recovery but kept the documented pending 503 and failed its frozen status assertion. SY-09's reference time crosses midnight before the reply, leaving its intended Sunday test unrun. The 20 races produced no booking POST and all 20 opt-outs verified.
