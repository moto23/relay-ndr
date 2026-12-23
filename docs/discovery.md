# Dellivery NDR pilot discovery

## Open questions from the frozen holdout

Confirm whether a single failed delivery can accept more than one recovery, when a verified booking can be amended, and how results should be communicated after an uncertain write. The carrier contract supplies individual operations and read-back. It does not establish those customer policies. Review Tamil wording with a native speaker. The late Saturday reminder fixture crosses midnight, so its next reply refers to Monday. A separate fixture is needed to measure a Sunday-relative reply after a reminder.

## Phase 8B policy questions

The supplied brief and kickoff control current behavior. The [organizer rules](https://acciojob.com/aiopen/rules) do not resolve the two scoring conflicts. Confirm whether STOP requires an empty messages array or a single acknowledgement, and which reference date, timezone and fresh-consent rule to use when a relative day lands on Sunday. No response has been verified. Preserve the original [gold results and policy tests](EVALUATION.md#phase-8b-acceptance).

## Users and current process

Dellivery’s 40-person NDR desk in Gurugram calls customers from a spreadsheet after failed delivery attempts. The client reports reaching roughly 35% of customers, often after the courier has marked the parcel for return. Customers need a way to resolve the failure in their language. Desk agents need the conversation and shipment history plus takeover. Couriers need confirmed TMS changes on the next run. Operations leads and brands need rescue and cost visibility.

## Reported baselines and pilot targets

| Measure | Client evidence |
| --- | --- |
| First-attempt COD failures | About 18% |
| RTO rate for pilot brands | 31% baseline, below 24% after four weeks |
| Cost of an RTO | INR 150–200 in two-way freight |
| Re-attempt success | Above 70% target. Baseline pending. |
| Time to resolve | Below two hours median target. Baseline and clock definitions pending. |
| Outreach and cost | First chat within 30 minutes of failure. Finance expects an explanation above INR 10 per rescue. |

## Pilot scope and constraints

- Poll paginated NDR events even if a webhook is available. Kickoff reports 50 records per page, 30 requests per minute per key, intermittent 500s and write deduplication via `Idempotency-Key`.
- Support English, Hindi, Hinglish and Tamil, structured slots and address corrections, and COD-to-prepaid via the TMS payment link. The brief specifies morning, afternoon or evening from today through three days ahead, excluding Sundays. The desk needs house number, landmark and pincode. Kickoff calls for serviceability before address write-back. Confirm intent before mutation.
- Send exactly one reminder for an unanswered outreach, then hand off. Honor STOP permanently for subsequent messaging and use the TMS opt-out capability. Respect persistent refusal with RTO, end abusive exchanges politely, and enforce the ban on refund, discount and free-delivery promises.
- Include verified writes, a shipment timeline, an operations console with takeover, brand rules, and evaluation. Voice is optional. Carrier routing, collecting payment directly, refund execution, and production rollout are outside this pilot scope.

## Evidence and open risks

- The supplied v1.1 archive contains 2,000 events and 300 gold conversations. Each sandbox key receives new AWB and NDR prefixes and fresh attempt timestamps. The seed describes five reason codes and includes missing language preferences. Gold remains evaluation-only.
- The [current sandbox](https://d2fx6o52qv8n2b.cloudfront.net/) documents bearer authentication, next-page polling, IST scheduling, serviceability, opt-out and keyed writes. One authorized tenant demonstrated all five actions and read-back. See [wire evidence](API_CONTRACT.md).
- Confirm idempotency retention, concurrent paging semantics, cross-shipment opt-out expectations, brand-specific permissions, reminder timing, same-day cutoffs, language quality, city changes and payment completion. Confirm metric clocks and cost inputs before assessing business impact.

## First-week measurement plan

Group eligible shipments by brand, failure reason and language. Compare attempt time with first outreach and flag delays beyond 30 minutes. Report inbound replies, handoffs, opt-outs, unresolved writes and repeat bookings daily. Audit a sample of confirmed changes against carrier records. Track delivered reattempts against attempted reattempts, then reconcile final returns by cohort after four weeks. Divide channel, hosting, model and desk costs by distinct verified rescues over the same period. Report missing outcomes separately.

## What the desk can verify

The desk needed to answer a customer after takeover. The investigation view now lets an operator preview a permitted localized reply, send it in shipment chat and see who sent it in the history. The audit records role and time. The shared operator credential cannot identify individual staff members. External messaging and outbound telephony remain outside the verified channel.

The dashboard measures average and median elapsed time from conversation opening to the first verified change. Opt-outs and returns count toward resolution. The rescue numerator includes verified delivery attempts, address corrections and prepaid changes. Customer receipt, payment settlement and the four-week RTO target require carrier and business follow-up. A seeded reviewer clock cannot establish the pilot median. [Final replay and cost assumptions](EVALUATION.md#final-official-replay-and-cost)
