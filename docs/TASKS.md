# Prioritized backlog

## P0 · Discovery and contracts

1. Obtain authoritative TMS docs or OpenAPI and confirm rate windows, pagination, retry errors, idempotency guarantees and read-back. Obtain approval before creating a sandbox tenant.
2. Confirm channel, consent and STOP scope, reminder delay, slot time zone and cutoff, address and pincode write rules, brand policy and metric definitions.
3. Design initial migrations and state transitions for ingested events, conversations, outbound messages, verified TMS writes, opt-out and takeover.

## P1 · Recovery workflow

1. Bind the existing paginated ingestion service and read transport to the verified live contract. Confirm ordering and replay semantics before adding durable checkpoints. Verify with an authorized sandbox key. Write reconciliation remains a later milestone.
2. Implement brand policy, masked model input, deterministic confirmation and refusal, reminder and STOP handling across supported languages.
3. Persist the shipment timeline and implement authenticated operations APIs, metrics and takeover. Implement the React/Vite/TypeScript console.
4. Implement gated evaluator routes with synchronous write-back. Replay the 300 gold scenarios and measure cost per rescued shipment using agreed definitions.

## P2 · Optional extensions

- Validate pincode serviceability when its contract is available. Confirm the kickoff dependency before enabling address write-back.
- Assess native Hindi/Tamil script quality and optional voice with consent and language coverage.
