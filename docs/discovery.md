# Dellivery NDR pilot discovery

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

- The local workspace had no `inputs/` directory. The checksum-verified public pack supplied the brief, kickoff, 2,000 COD events, and 300 gold-labeled conversations. The evaluation languages were 94 English, 69 Hindi, 88 Hinglish and 49 Tamil. There were 21 unanswered examples. These are fixture counts. [Pilot pack](https://github.com/neeraj0786/aiopen-r2-datasets/releases/tag/dellivery-v1)
- The TMS docs host could not be reached. Endpoint paths and payloads for workflow operations, cursor and error behavior, idempotency lifetime and lost-response verification, status transitions and payment completion are pending. Double-booking and missed events are key risks. [TMS docs](https://d1koyi9gmfyw6w.cloudfront.net/)
- Confirm the reminder delay, eligibility, time zone and slot cutoff, ownership of opt-out scope, messaging channel and consent, brand action matrix, script quality criteria, and the denominator, time window and clocks for each metric. Resolve the meaning of rescue with Operations and the cost numerator with Finance. Mask phones, addresses and other sensitive context before provider calls and logs.
- Phase 2 rechecked the published archive digest and found 2,000 distinct event IDs in 2,000 seed records. DNS still blocked access to the official docs. The integration gaps are listed in the [API contract](API_CONTRACT.md).
