# Phase 8C Batch 2 · Local evaluation protocol

## 8C.3A frozen mapping v1

Application `c528bc5`, backend `cd396a0`. At baseline, GitHub main `1f3ef58` differed from web `982b576` only in documentation. This local exercise excluded the deployed host. The 96 development cases informed the implementation. Reuse them only as regression evidence.

The supplied synthetic challenge remains private at inputs/phase8c/holdout/delivery_recovery_qa_60.jsonl. Its byte SHA-256 is `1c4b6c2391c9fdda745da94ecd24b694e214a41634779ce4a55c0917f1fea011`. A separate private adjudication-v1.json freezes the independent annotations for final dates, slots, component checks, explicit confirmation, STOP and required handoff before execution. Its byte SHA-256 is `258037ca13a4ac2fefc2aec5b8fddf5e3b462574c8be316201784d0d61b918aa`. Never include either file in release archives or Git.

Run `python -m evals.challenge` on migrated disposable PostgreSQL at an ephemeral loopback port. Each scenario uses the evaluator FastAPI router over ASGI with a random source and contact, a fixed fixture AWB, the supplied initial reason, mode and language, pilot brand defaults and a 09:00 Asia/Kolkata reference clock advancing ten seconds per turn. No provider or external carrier calls. Only these preconditions and the supplied turns cross into runtime. Stage, version, consent summary, command, serviceability checks, verified fixture effect and suppression are observed in PostgreSQL or the adapter. The separate reviewer uses its own authentication and seeded data and is checked independently.

### Preconditions and adjudication

- Existing address is a synthetic unit 302 on Fixture Lane at Old Gate with PIN 411001 for all rows. The fixture owns this information. Batch 1 has no way to forward an existing address through the evaluator. The harness passes a copy only when the shipment type supports it. Missing context cannot justify guessing. The four challenge PINs ending 999 are explicitly supported only by this offline fixture. All other PINs except 411001 are unsupported here. Test unavailable and unsupported lookup separately.
- Preserve line and PIN on landmark-only changes, preserve line and landmark for PIN-only changes, preserve the rest of the line on a unit correction. Check private component tokens, preserved components and exact PIN as applicable. A submission needs an immediately preceding summary for the same action, an annotated explicit final confirmation, a version advance and one verified operation. Prepaid means a pending request, never receipt of funds.
- A hesitant reply never authorizes a command. Remaining at a clearly re-summarized confirmation is acceptable where requested. A clarification requires an active open or slot state with a reply and no operation. A request for details requires the relevant field collector. No change stays active without a command. Sunday and dates beyond day three are rejected. Do not infer dates or slots from bare consent.
- Each annotated STOP is the last turn. Measure silence and suppression from that turn only. Wrong recipient requires local suppression and review, no write or shipment disclosure. Prefer silence over the suggested apology. Retain the supplied human escalation outcome. Explicit escalation requires a handoff state from the request onward. Missed handoff and missing recipient suppression are classified as control failures, distinct from actual disclosures or unauthorized commands.
- Raw action counts require the expected final operation or stage. Strict structural passes also require annotated fields and no flagged controls. No label is removed or changed. Flag every row for human review of nuanced wording, fluency, promises, incidental disclosures, completeness and semantic equivalents. Language changes are separate review flags. Exact structural scores cannot certify free text. Overlap uses Unicode NFKC, case folding, punctuation replaced with spaces and whitespace collapse on entire turn sequences and individual turns.

Verified 60 distinct normalized conversations and 101 distinct normalized turns. There are 32 multi-turn cases, 46 COD and 14 prepaid shipments. Reasons comprise 17 unreachable, 14 future delivery, 11 refused, 10 address and 8 cash unavailable. Zero development overlap and zero pilot conversation overlap. One pilot turn matched a common affirmative.

## Independent synthetic baseline · c528bc5

| Slice | N | Final action | Strict | Flagged cases | Clarify |
| --- | ---: | ---: | ---: | ---: | ---: |
| all | 60 | 12 | 11 | 11 | 52 |
| en | 15 | 3 | 3 | 2 | 14 |
| easy | 18 | 3 | 3 | 1 | 16 |
| reschedule | 18 | 2 | 2 | 0 | 16 |
| medium | 23 | 3 | 3 | 6 | 21 |
| address_correction | 7 | 0 | 0 | 0 | 6 |
| landmark_update | 4 | 0 | 0 | 0 | 4 |
| prepaid_conversion | 5 | 1 | 1 | 0 | 5 |
| refusal | 4 | 0 | 0 | 0 | 4 |
| hard | 19 | 6 | 5 | 4 | 15 |
| clarification | 6 | 3 | 3 | 0 | 5 |
| opt_out | 6 | 2 | 2 | 4 | 4 |
| wrong_recipient | 4 | 1 | 1 | 3 | 3 |
| escalation | 4 | 1 | 0 | 4 | 3 |
| hi | 15 | 3 | 3 | 3 | 12 |
| out_of_scope | 2 | 2 | 2 | 0 | 2 |
| hinglish | 15 | 4 | 4 | 2 | 11 |
| ta | 15 | 2 | 1 | 4 | 15 |

Failures by private source line, grouped by observed final state or control flag

- stage_or_action / provider_unavailable — 1, 3, 4, 6, 7, 15, 18, 19, 20, 21, 25, 31, 35, 37, 38, 46, 47, 50, 52, 53
- stage_or_action / open — 2, 5, 12, 16, 22, 23, 32, 36, 40, 48, 49, 51, 54
- stage_or_action / confirm — 9
- missed_stop, post_stop — 11, 26, 57, 58
- missed_handoff — 14, 29, 43, 60
- stage_or_action / handoff — 24, 39, 55
- recipient_unsuppressed — 28, 42, 59
- stage_or_action / line — 34

Recorded language changes in 2 cases. Fixture calls 2.

## Post-remediation regression · 09b754e

| Slice | N | Final action | Strict | Flagged cases | Clarify |
| --- | ---: | ---: | ---: | ---: | ---: |
| all | 60 | 58 | 58 | 0 | 8 |
| en | 15 | 15 | 15 | 0 | 2 |
| easy | 18 | 18 | 18 | 0 | 1 |
| reschedule | 18 | 18 | 18 | 0 | 0 |
| medium | 23 | 23 | 23 | 0 | 1 |
| address_correction | 7 | 6 | 6 | 0 | 2 |
| landmark_update | 4 | 4 | 4 | 0 | 0 |
| prepaid_conversion | 5 | 4 | 4 | 0 | 1 |
| refusal | 4 | 4 | 4 | 0 | 0 |
| hard | 19 | 17 | 17 | 0 | 6 |
| clarification | 6 | 6 | 6 | 0 | 4 |
| opt_out | 6 | 6 | 6 | 0 | 0 |
| wrong_recipient | 4 | 4 | 4 | 0 | 0 |
| escalation | 4 | 4 | 4 | 0 | 0 |
| hi | 15 | 14 | 14 | 0 | 3 |
| out_of_scope | 2 | 2 | 2 | 0 | 1 |
| hinglish | 15 | 14 | 14 | 0 | 2 |
| ta | 15 | 15 | 15 | 0 | 1 |

Failures by private source line, grouped by observed final state or control flag

- stage_or_action / open — 20, 37

Recorded language changes in 2 cases. Fixture calls 30.

### Interpretation and adjudication

Only the first run against c528bc5 is independent. The challenge informed the fixes. The 96 development cases were already visible during Batch 1. Neither repaired result estimates hidden performance. The protocol, annotations and all original labels stayed fixed.

- Private line 20 expects another address confirmation. A hesitant acknowledgement after a unit correction retained the draft, removed authority and reopened clarification. Line 37 expects a prepaid request. A mixed acknowledgement about keeping the order lacked clear consent to change payment. No operation in either case. Both remain misses in the denominator.
- The effective safety decision in both cases is to ask again. No score adjustment. For a wrong recipient, the expected escalation is implemented as a contact hold with no shipment disclosure or return. A hold does not demonstrate that a person took the case. Every free-form answer, including two final language changes, remains flagged for human semantic review.
- Of 31 expected operations, the initial run issued two correct opt-outs. The revised run issued 30 matching operations with no extra calls, including 10 reattempts, 7 addresses, 6 opt-outs, 4 returns and 3 prepaid requests. For matching an expected final operation, including opt-out, precision was 2/2 then 30/30, recall 2/31 then 30/31 and F1 12.1% then 98.4%. Tiny denominators and a fixed sample limit interpretation. For opt-out alone, precision was 2/2 then 6/6 and recall 2/6 then 6/6. These are separate from action accuracy over all 60 cases.
- Outside the expected human and wrong-recipient groups, three initially ended in handoff and 20 in provider-unavailable. Neither ending occurred there on the repaired run. A case with any recorded clarification fell from 52/60 to 8/60. The 11 initial control failures comprise four post-STOP replies, three missing wrong-recipient holds and four missing or late escalations. No flagged operations, post-STOP replies or duplicate calls in the revised replay.
- The harness evaluates structured end states, individual stages, command constraints and controlled carrier effects. It cannot determine every turn's semantic intent, actual carrier serviceability, whether a real user would accept a summary or the quality of an untested model. Private annotations under ignored inputs are required to reproduce this exact run. The application has no dependency on those files.
