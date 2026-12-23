# Product requirements

RelayNDR helps Dellivery resolve failed deliveries before return. The [discovery notes](discovery.md) record the current process, reported baselines, targets and open policy questions. The [traceability matrix](REQUIREMENTS.md) tracks delivery and acceptance evidence.

## User journeys

| User | Journey | Acceptance |
| --- | --- | --- |
| Customer | Receive outreach in a supported language, propose a slot or address correction, or request prepaid. Review the proposed change and confirm. | The workflow validates required fields, applies brand rules, and confirms the outcome after TMS verification. The TMS issues the prepaid payment link. Verification of that request does not establish payment. |
| Customer | Stop contact, decline delivery, use abusive language, or leave the conversation unanswered. | STOP immediately suppresses outbound messaging. Carrier opt-out stays pending until verified. Persistent refusal follows RTO policy. Abuse closes politely. Unanswered outreach gets one reminder before desk handoff. |
| Desk agent | Filter shipments, inspect conversations and the timeline, and take over. | Automation yields ownership without sending duplicate replies or performing competing write-backs. |
| Courier | Prepare the next delivery run. | The courier sees the verified TMS change after customer confirmation. |
| Operations lead | Review contact, resolution, rescue and time-to-resolve metrics. | Metrics follow agreed cohort and event definitions and can be reconciled to shipment timelines. |
| Pilot evaluator | Replay the labeled conversations through the evaluation endpoint. | Enabled routes use the shared workflow and preserve the [wire contract](API_CONTRACT.md). Report outcomes and cost per rescued shipment. |

## Release criteria

- Keep TMS traffic within the per-key limit. Confirm through sandbox evidence that retries and lost responses cannot duplicate a re-attempt.
- Keep raw customer PII and credentials out of prompts and logs. Enforce STOP and prohibit unauthorized promises across supported languages and brands.
- Agree the outreach and resolution clocks, the denominator for each percentage, and the rescue and cost definitions before publishing pilot measures.
