<div align="center">

<img src="frontend/src/brandmark.svg" width="88" height="88" alt="RelayNDR">

# RelayNDR

### From a failed delivery to a verified recovery.

A multilingual delivery recovery agent that understands customer requests, confirms changes and safely updates the transport management system.

**India AI Open · Round 2 · Forward Deployed Engineering**

Built independently by [Prasad Nathe](https://github.com/moto23)

<br>

[![Live Demo](https://img.shields.io/badge/Live_Demo-Explore_RelayNDR-287D72?style=for-the-badge&labelColor=142F2D)](https://relay-ndr.172-105-40-196.sslip.io/)
[![CI](https://github.com/moto23/relay-ndr/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/moto23/relay-ndr/actions/workflows/ci.yml)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Akamai](https://img.shields.io/badge/Akamai_Cloud-Mumbai-009CDE?logo=akamai&logoColor=white)

[Live application](https://relay-ndr.172-105-40-196.sslip.io/) ·
[Quick walkthrough](#two-minute-review) ·
[Architecture](#inside-the-recovery-agent) ·
[Evaluations](#what-the-tests-measure) ·
[Deployment](#hosted-release) ·
[Local setup](#run-locally)

</div>

---

## The problem

A courier arrives at a customer's doorstep. The customer has no cash, the address is incomplete, or nobody is available to receive the parcel.

The delivery fails. The parcel may be returned before anyone resolves the issue.

Dellivery's operations team currently contacts customers manually after receiving a Non-Delivery Report (NDR).

| Client-reported challenge | Impact |
|---|---|
| First-attempt COD delivery failures | Approximately 18% |
| Customers reached through manual calls | Approximately 35% |
| Cost of a return-to-origin shipment | ₹150–₹200 |
| Operations team | 40 people |
| Brands served | 2,000 |

**RelayNDR gives customers an opportunity to resolve the failure before the shipment returns.**

Customers can reschedule delivery, correct their address, switch from cash to online payment or confirm a refusal through a multilingual conversation.

The operations team can investigate every decision, intervene when necessary and verify what the carrier actually recorded.

[Client discovery and pilot objectives →](docs/discovery.md)

---

## Two-minute review

### [Open the live application →](https://relay-ndr.172-105-40-196.sslip.io/)

Select **Explore platform**. No credentials are required.

Each reviewer receives an isolated workspace containing 20 synthetic shipments across three fictional brands, five delivery failure reasons and four languages.

| Step | What to do | What to observe |
|---|---|---|
| 01 | Open **Overview** | Recovery metrics and case status |
| 02 | Open **Cases** | Filter shipments by brand, language, reason or status |
| 03 | Select **Shipment 01** | Investigate the failed delivery |
| 04 | Open **Customer chat** | Request a switch to online payment |
| 05 | Confirm the proposed change | Observe the verified recovery |
| 06 | Return to the workspace | Inspect the timeline and updated metrics |

In a fresh session, completing this recovery increases the rescued count from two to three out of twenty.

**Try another scenario:** Open Shipment 06 to inspect a completed Hindi conversation and its verification history. In shipments 4, 9 and 13, look for a simulated voice reminder in the timeline.

> [!NOTE]
> The public reviewer uses synthetic shipments and simulated carrier operations. Sessions expire after 45 minutes. Reloading the same URL in the same browser restores an active review. Sign out on shared devices. Use fictional customer details only.

[Complete reviewer guide](docs/FRONTEND_HANDOFF.md) · [API contracts](docs/API_CONTRACT.md)


## Requirements at a glance

| Requirement | Implementation and evidence | Status |
|---|---|---|
| M1 — Discovery | [Client discovery, scope and success metrics](docs/discovery.md) | Complete |
| M2 — TMS integration | [Pagination, rate limiting, retries and idempotency](docs/API_CONTRACT.md) | Sandbox verified |
| M3 — Conversation agent | Multilingual recovery, structured outcomes and explicit confirmation | Implemented |
| M4 — Write-back | [Persistent operation ledger, reconciliation and audit timeline](ARCHITECTURE.md) | Sandbox verified |
| M5 — Operations console | [Filtering, customer chat, metrics and human takeover](docs/FRONTEND_HANDOFF.md) | Hosted verified |
| M6 — Safety | STOP suppression, PII masking, consent and policy enforcement | Regression verified |
| G1 — Evaluation and cost | [300 gold conversations, evaluation harness and inference cost estimates](docs/EVALUATION.md) | Implemented |
| G2 — Brand configuration | Configurable tone, languages and permitted actions | Implemented |
| Bonus — Pincode serviceability | Carrier validation and synthetic reviewer fixtures | Verified within test scope |
| Bonus — Hindi and Tamil | Native-script customer conversations | Hosted verified |
| Bonus — Outbound voice | Infobip trial delivery and simulated scheduler workflows | Partially verified |

**726 passing backend tests locally · 2,000 validated NDR events ·
300/300 Monday action matches · 183 fixture-verified recoveries**

[Full requirements traceability](docs/REQUIREMENTS.md) ·
[Architecture](ARCHITECTURE.md) ·
[Engineering decisions](docs/DECISIONS.md) ·
[Deployment and rollback](docs/DEPLOYMENT.md)

Verification boundaries, evaluation methodology and remaining
limitations are documented below. No competition points are
self-awarded.

---

---

## A recovery in action

A customer wants to receive a cash-on-delivery shipment but does not have cash available.

The following example summarizes the verified Hindi recovery in Shipment 06.

| Participant | Conversation or action |
|---|---|
| **Customer** | ऑनलाइन भुगतान |
| **RelayNDR** | Recognizes the online payment request and asks for confirmation in Hindi. |
| **Customer** | हाँ |
| **Recovery agent** | Validates the current proposal, payment eligibility and consent. |
| **Carrier adapter** | Submits the payment conversion request using a stable operation key. |
| **Operations console** | Displays the verified recovery and audit history. |

The real sandbox adapter requires two pieces of evidence before reporting a successful payment-link request:

- Shipment payment mode is `PREPAID_PENDING`.
- The shipment timeline contains `PAYMENT_LINK_SENT`.

Payment settlement and successful delivery remain separate outcomes.

[Conversation implementation](relay_ndr/services/conversations.py) · [Carrier verification](relay_ndr/integrations/dellivery.py)

---

## Inside the recovery agent

RelayNDR uses a Python FastAPI modular monolith, PostgreSQL-backed conversation memory and a React operations console.

The same recovery workflow serves the synthetic reviewer and the isolated evaluator.

```mermaid
flowchart TD

    NDR(["Delivery attempt failed"])

    NDR --> ING["NDR ingestion<br/>Validate and deduplicate events"]

    ING --> CASE[("PostgreSQL<br/>Shipment and conversation state")]

    CASE --> CHAT["Multilingual customer chat<br/>English · Hindi · Hinglish · Tamil"]

    CHAT --> INPUT["Interpret customer request<br/>Context · Intent · Corrections"]

    INPUT --> STOP{"Communication<br/>opt-out?"}

    STOP -->|Yes| BLOCK["Suppress communication<br/>Synchronize opt-out"]
    STOP -->|No| INTENT{"Request understood?"}

    INTENT -->|Uncertain| AI["Optional masked AI classification<br/>Groq / OpenRouter"]
    AI --> CHECK{"Supported suggestion?"}

    CHECK -->|No| CLARIFY["Ask for clarification<br/>or escalate"]
    CLARIFY --> CHAT

    CHECK -->|Yes| POLICY
    INTENT -->|Yes| POLICY["Validate business rules<br/>Brand · Date · Pincode · Payment"]

    POLICY --> PROPOSAL["Summarize proposed recovery"]

    PROPOSAL --> CONSENT{"Valid customer<br/>confirmation?"}

    CONSENT -->|Correction| CHAT
    CONSENT -->|Declined| CANCEL["Discard proposal"]
    CONSENT -->|Confirmed| LEDGER[("Persistent operation ledger<br/>Stable operation key")]

    LEDGER --> WRITE["Carrier write-back"]

    WRITE --> VERIFY{"Carrier evidence<br/>matches?"}

    VERIFY -->|Yes| SUCCESS(["Verified recovery"])
    VERIFY -->|Uncertain| REVIEW["Reconcile or escalate"]

    SUCCESS --> OPS["Operations console<br/>Timeline · Metrics · Audit"]
    REVIEW --> OPS
    BLOCK --> OPS

    OPS -. Human takeover .-> CHAT

    classDef start fill:#173F3A,stroke:#287D72,color:#FFFFFF
    classDef process fill:#E6F4F0,stroke:#287D72,color:#143B35
    classDef decision fill:#FFF3D7,stroke:#BD8A32,color:#604313
    classDef storage fill:#E8EFFB,stroke:#5379AC,color:#203B60
    classDef safety fill:#FCE9E6,stroke:#C36A5B,color:#762D22
    classDef model fill:#F0EBFC,stroke:#8A69C6,color:#452C77

    class NDR,SUCCESS start
    class ING,CHAT,INPUT,POLICY,PROPOSAL,WRITE,OPS process
    class STOP,INTENT,CHECK,CONSENT,VERIFY decision
    class CASE,LEDGER storage
    class BLOCK,CANCEL,REVIEW,CLARIFY safety
    class AI model
```

*Conceptual recovery workflow. External model classification is optional and disabled in the current deployment. Scheduled ingestion runs through the dedicated private automation configuration.*

[Detailed architecture, state transitions and deployment boundaries →](ARCHITECTURE.md)

---

## How the agent makes decisions

The recovery agent combines multilingual interpretation, persistent task state and explicit business rules.

| Capability | Implementation |
|---|---|
| Language understanding | English, Hindi, Hinglish and Tamil, including tested Romanized Tamil expressions |
| Conversation memory | PostgreSQL-backed drafts, collected details, state transitions and decision history |
| Intent recognition | Contextual language rules with optional structured model assistance |
| Brand configuration | Configurable languages, tone and permitted recovery actions |
| Human intervention | Operator takeover, controlled replies and audited resolution |
| Voice assistance | Chat-based language default, editable dictation and optional local playback |
| Automation | Scheduled ingestion, reminders, escalation and reconciliation in private operations mode |

### Where AI is used

RelayNDR supports optional evaluator-only intent classification through Groq, with OpenRouter available as a controlled fallback.

The provider integration includes masked inputs, structured responses, validation, persistent request budgets, cooldowns, timeouts and safe fallback.

| A model may suggest | Application code must verify |
|---|---|
| Customer intent | Whether the requested action is permitted |
| Preferred language | Available brand languages |
| Possible recovery category | Shipment eligibility and collected details |
| Ambiguous interpretation | Whether clarification or escalation is required |

Only the application can authorize a protected carrier operation.

> [!IMPORTANT]
> External inference is disabled in the deployed release. The active recovery workflow uses local interpretation and deterministic validation. Real-model effectiveness on unseen conversations remains unmeasured.

[AI implementation and usage evidence](docs/AI_USAGE.md)

---

## Reliability under failure

What happens if the carrier accepts a delivery change but its response never arrives?

Repeating the request immediately could schedule the courier twice.

RelayNDR records a persistent operation before dispatch and checks the carrier's actual state before deciding what to do next.

```mermaid
sequenceDiagram
    autonumber

    actor C as Customer
    participant A as Recovery agent
    participant L as PostgreSQL ledger
    participant T as Carrier TMS

    C->>A: Confirm proposed delivery change
    A->>A: Validate consent and policy
    A->>L: Save confirmed operation and stable key
    L-->>A: Operation recorded

    A->>T: Submit delivery change
    T->>T: Apply shipment update
    T--xA: Response lost

    Note over A,T: The carrier may already have applied the change

    A->>L: Mark operation for verification
    A->>T: Read shipment and event timeline
    T-->>A: Return current carrier evidence

    alt Matching update found
        A->>L: Mark verified
        A-->>C: Report success if communication is allowed
    else Proven temporary non-application
        A->>L: Schedule bounded retry with the same key
    else Inconclusive or partial outcome
        A->>L: Preserve evidence for human review
    end
```

### Safety and recovery controls

| Situation | System behaviour |
|---|---|
| Customer sends STOP | Immediately suppress further communication |
| STOP arrives during a carrier rate-limit wait | Recheck suppression before dispatch |
| Customer changes their address proposal | Invalidate previous authorization |
| Confirmation expires | Require fresh confirmation |
| Duplicate confirmation arrives | Deduplicate the operation |
| Sunday delivery requested | Offer an eligible alternative |
| Pincode unsupported | Request correction |
| Wrong recipient responds | Protect shipment information and hold the case |
| Operator takes over | Pause automated conversation handling |
| Provider unavailable | Continue locally or request clarification |
| Carrier outcome uncertain | Check the shipment and timeline before reporting success |
| HTTP 500 on a keyed write | Allow a short same-key retry only after matching preflight and read-back checks |
| Customer disputes a verified change | Keep the original evidence and hand off for review without rebooking |

An operation already transmitted to the carrier cannot be recalled through local suppression.

[Recovery ledger](relay_ndr/services/writeback.py) · [Engineering decisions](docs/DECISIONS.md)

---

## Engineering trade-offs

| Decision | Why | Trade-off |
|---|---|---|
| Modular monolith | Shared business rules and transactional consistency | Components deploy together |
| PostgreSQL-backed memory | Recover conversations and decisions after restart | Locking and migration complexity |
| Explicit consent | Prevent unauthorized shipment changes | Additional clarification turns |
| Optional model inference | Control cost and external data exposure | More local language coverage required |
| Vocabulary-based masking | Minimize sensitive information sent externally | Some linguistic context can be lost |
| Persistent write ledger | Recover safely from uncertain carrier responses | Additional verification requests |
| Isolated reviewer and evaluator | Protect synthetic review sessions and carrier evaluation | Additional database and deployment overhead |
| Single-host deployment | Predictable infrastructure and operational simplicity | Shared host failure risk |

### Three engineering lessons

<details>
<summary><strong>01 — A STOP message could arrive while a payment request was waiting</strong></summary>

A payment operation could pass initial validation and then wait for a carrier request permit. A customer could opt out during that wait.

The worker now rechecks suppression and operation validity immediately before dispatch.

The defect was reproduced through a controlled concurrency test before the correction.

</details>

<details>
<summary><strong>02 — Strong pilot accuracy concealed unfamiliar-language failures</strong></summary>

The official Monday replay reached 300/300 action matches. A separately authored synthetic challenge initially produced only 12/60.

The failures exposed gaps in contextual language recognition, consent, corrections and escalation.

After remediation, the same challenge reached 58/60. The original baseline remains documented so the improvement can be interpreted honestly.

</details>

<details>
<summary><strong>03 — Reviewer startup was performing unnecessary database operations</strong></summary>

Profiling showed approximately 375 SQL executions during reviewer initialization.

Batching the initial synthetic records reduced this to approximately 260 executions.

At ten concurrent local starts, p95 initialization latency improved from 5,671 ms to 2,588 ms while retaining admission and isolation limits.

</details>

[Full engineering case studies →](ARCHITECTURE.md#three-failures-worth-examining)

---

## What the tests measure

### Datasets and evaluation strategy

| Dataset | Size | Purpose |
|---|---:|---|
| Official NDR events | 2,000 | Ingestion and shipment validation |
| Official gold conversations | 300 | Expected recovery outcomes |
| Development conversations | 96 | Multilingual interpretation and regression |
| Independent synthetic challenge | 60 | Unfamiliar customer language |
| Adversarial scenarios | 20 | Safety and restricted behaviour |
| Synthetic workflow scenarios | 12 | End-to-end recovery checks |
| Reviewer workspace | 20 | Interactive product demonstration |
| Backend regression tests | 726 locally on PostgreSQL 17 | Engineering correctness and reliability |

The offline evaluator uses a controlled carrier, fixed India-time reference dates and disabled external inference.

**Action accuracy** checks whether the expected recovery category was selected.

**Exact accuracy** additionally checks structured details and required behaviour, including dates, slots, consent and rejected pincodes.

### Recorded results

| Evaluation | Action matches | Exact or strict matches |
|---|---:|---:|
| Official · Monday | **300/300** | 285/300 |
| Official · Saturday | 253/300 | 238/300 |
| Development | 96/96 | 96/96 |
| Independent challenge · first exposure | 12/60 | 11/60 |
| Same challenge · after remediation | **58/60** | **58/60** |
| Synthetic workflows | 12/12 | 12/12 |
| Adversarial | 20/20 | 20/20 |

Both official replays recorded zero unguarded writes and zero post-STOP replies.

The frozen multilingual holdout matched **7/48** on first exposure. On the same cases, the safety remediation matched **18/48** and the release-candidate replay matched **34/48**. Fully matched cases requiring carrier operations progressed from **1/35** to **7/35** to **23/35**. The candidate replay observed zero critical conversational violations and zero unauthorized carrier effects. The reliability replay again matched **34/48** and **23/35**. All runs after first exposure are regression evidence on previously examined synthetic inputs. See the [reliability checks](docs/EVALUATION.md#reliability-regression). See the [local candidate evaluation](docs/EVALUATION.md#local-release-candidate).

The [Phase 9A.4 conversation audit](docs/EVALUATION.md#phase-9a4-local-http-challenge) improved from 9/24 to 24/24 on each HTTP path. These regression cases cover direct requests to stop contact, human handoff, contextual consent and address correction.

### Independent challenge and remediation

An independently authored 60-conversation challenge exposed
weaknesses in multilingual interpretation, contextual consent
and escalation.

| Measurement | First exposure | After remediation |
|---|---:|---:|
| Action accuracy | 20% (12/60) | 96.7% (58/60) |
| Strict accuracy | 18.3% (11/60) | 96.7% (58/60) |

Targeted fixes preserved existing safety policies and official
replay results. The improved scores measure regression performance,
not generalization to unseen conversations.

[Challenge methodology and findings](docs/CHALLENGE.md)

### Understanding the differences

- **15 STOP cases:** The supplied gold labels expect an acknowledgement. RelayNDR immediately suppresses further communication.
- **47 Saturday cases:** Requested delivery dates fall on Sunday, which the client brief prohibits.
- **Two challenge cases:** Ambiguous address and payment acknowledgements receive conservative clarification.

The original evaluation labels remain unchanged.

The hosted desk displays synthetic reviewer cases only. Evaluator conversations stay in a separate database. The evaluator can record one reminder and a later handoff, but its two request-response endpoints cannot deliver an unsolicited message. The hosted review stack does not poll a carrier feed.

The repaired challenge result measures regression performance after examining the failures. Accuracy on genuinely unseen production conversations remains unknown.

### Verified recovery distribution

The Monday replay produced **183 fixture-verified recovery outcomes**.

| Outcome | Count |
|---|---:|
| Delivery reattempt | 97 |
| Address correction | 55 |
| Prepaid conversion request | 31 |
| **Total** | **183** |

The remaining 117 conversations cover other outcomes such as refusal, opt-out, redirection and no response.

A previous 16-case hybrid experiment estimated **₹0.00328 in model inference cost per fixture-verified recovery**, using seven recoveries and an illustrative ₹85/USD conversion.

Total operating cost per rescued shipment remains unknown. It requires hosting, messaging, calls, inference and staff time across all attempts, divided by distinct confirmed rescues in the same period.

[Evaluation methodology](docs/EVALUATION.md) · [Independent challenge](docs/CHALLENGE.md) · [Regression tests](tests/)

---

## Hosted release

### Deployed on Akamai Cloud (Linode), Mumbai, India

The [live reviewer](https://relay-ndr.172-105-40-196.sslip.io/) serves application revision [`4d5f790`](https://github.com/moto23/relay-ndr/commit/4d5f79065a9096224a5a0da7a459b63a4d162102). Hosted acceptance verified the dashboard, multilingual recovery, disputed changes, reply-only takeover, silent STOP, isolation and evaluator routing. See the [release receipt](docs/PROGRESS.md#hosted-reliability-release) for image identities and backup verification.

The frontend, backend APIs and PostgreSQL databases run together on a single virtual private server.

Docker Compose manages the services. Nginx handles HTTPS and routes requests to the correct application environment.

```mermaid
flowchart TD

    USER(["Customer or operations reviewer"])
    JUDGE(["Automated evaluator"])

    USER -->|HTTPS| PROXY
    JUDGE -->|HTTPS| PROXY

    subgraph VPS["Akamai Cloud · Mumbai · 2 vCPUs · 4 GB RAM"]

        PROXY["Nginx<br/>TLS termination and routing"]

        WEB["Web container<br/>React application and API routing"]

        PROXY --> WEB

        subgraph R["Reviewer environment"]
            RA["FastAPI reviewer service"]
            RD[("PostgreSQL 17<br/>Synthetic sessions")]
            SIM["Simulated carrier"]

            RA --> RD
            RA --> SIM
        end

        subgraph E["Evaluator environment"]
            EA["FastAPI evaluator service"]
            ED[("PostgreSQL 17<br/>Workflow and ledger")]

            EA --> ED
        end

        WEB -->|Frontend API| RA
        WEB -->|Evaluator POST routes| EA

    end

    EA -->|Authorized requests| TMS(["Dellivery TMS sandbox"])

    classDef entry fill:#173F3A,stroke:#287D72,color:#FFFFFF
    classDef app fill:#E6F4F0,stroke:#287D72,color:#143B35
    classDef db fill:#E8EFFB,stroke:#5379AC,color:#203B60
    classDef external fill:#FFF3D7,stroke:#BD8A32,color:#604313

    class USER,JUDGE entry
    class PROXY,WEB,RA,EA app
    class RD,ED db
    class TMS,SIM external
```

| Infrastructure | Configuration |
|---|---|
| Cloud provider | Akamai Cloud — Linode |
| Region | Mumbai, India |
| Compute | 2 vCPUs · 4 GB RAM |
| Storage | 80 GB encrypted disk |
| Operating system | Ubuntu 24.04 LTS |
| Application runtime | Docker Engine and Docker Compose |
| Reverse proxy | Nginx |
| HTTPS | Let's Encrypt with automatic renewal configured |
| Database | Two isolated PostgreSQL 17 databases |
| CI | GitHub Actions |
| Recovery | Encrypted off-server backups and retained rollback images |

### Hosted performance

The [Phase 9A.4 release](docs/PROGRESS.md#phase-9a4-hosted-acceptance) was checked on 23 December 2026. The HTTPS probe opened two reviewer sessions and measured 20 reads per endpoint.

| Measurement | Observed result |
|---|---:|
| Reviewer initialization | 226–287 ms |
| Metrics API p95 | 93.8 ms |
| Cases API p95 | 94.4 ms |
| Authenticated reads | 40/40 successful |
| Unexpected HTTP errors | 0 |
| Database deadlocks | 0 |
| Drain to HTTPS readiness | 18.70 seconds |
| Restored database table counts | 36/36 matched |

These observations represent a small acceptance workload. Maximum traffic capacity and long-term availability remain unmeasured.

The deployment uses one host, so a host-level outage affects the entire application.

[Deployment runbook](docs/DEPLOYMENT.md) · [Hosted verification](docs/PROGRESS.md) · [GitHub Actions](https://github.com/moto23/relay-ndr/actions)

---

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python 3.12, FastAPI |
| Persistence | PostgreSQL 17, SQLAlchemy, Alembic |
| Carrier integration | HTTPX, bounded retries, rate limiting |
| Optional AI | Groq, OpenRouter, structured classification |
| Voice assistance | Browser speech recognition and synthesis |
| Testing | pytest, controlled carrier fixtures, browser regression |
| Code quality | Ruff, ESLint, TypeScript |
| Infrastructure | Akamai Cloud, Docker Compose, Nginx |
| Continuous integration | GitHub Actions |

---

## Run locally

### Prerequisites

- Git
- Docker with Docker Compose v2 and `--wait` support
- Node.js 24
- Python 3.12 for local backend testing

### 1. Clone the repository

```bash
git clone https://github.com/moto23/relay-ndr.git
cd relay-ndr
```

### 2. Configure the environment

For a fresh clone, create your local environment file.

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure the following values inside `.env`.

```dotenv
RELAY_DB_PASSWORD=replace_with_a_unique_local_password
RELAY_DB_PORT=55432
RELAY_FRONTEND_MODE=demo
RELAY_FRONTEND_REVIEWER_ENABLED=true
RELAY_EVAL_ENABLED=false
```

Use an available database port. Leave external provider credentials empty and inference disabled.

Never commit `.env`.

### 3. Start the database and API

```bash
docker compose up -d --wait db
docker compose build api
docker compose run --rm --no-deps api alembic upgrade head
docker compose up -d --wait api
```

Verify readiness:

```bash
curl -fsS http://127.0.0.1:8000/health/ready
```

### 4. Start the frontend

```bash
cd frontend
npm ci
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) and select **Explore platform**.

<details>
<summary><strong>Run backend regression and offline evaluations</strong></summary>

Use a disposable, migrated local PostgreSQL database.

In a second terminal at the repository root:

```bash
python3.12 -m venv .venv
. .venv/bin/activate

python -m pip install -e '.[dev]'

export RELAY_FRONTEND_MODE=disabled
export RELAY_FRONTEND_REVIEWER_ENABLED=false
export RELAY_TEST_POSTGRES=true

ruff check .
ruff format --check .
alembic check
pytest -q

python -m evals.replay --offline-evaluator
python -m evals.replay evals/adversarial.jsonl --offline-evaluator
python -m evals.context
```

On Windows PowerShell, create and activate the environment with:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -e '.[dev]'

$env:RELAY_FRONTEND_MODE = "disabled"
$env:RELAY_FRONTEND_REVIEWER_ENABLED = "false"
$env:RELAY_TEST_POSTGRES = "true"
```

Run the same Python, Ruff and Alembic checks after activation.

Official pilot and private challenge replays require their respective datasets and evaluation prerequisites.

See the [evaluation guide](docs/EVALUATION.md).

</details>

<details>
<summary><strong>Run frontend quality checks</strong></summary>

From the frontend directory:

```bash
npm run lint
npm run typecheck
npm run build
```

</details>

<details>
<summary><strong>Evaluator API contracts</strong></summary>

The evaluator exposes two environment-gated endpoints.

Start a conversation:

```http
POST /api/eval/conversations
Content-Type: application/json
```

```json
{
  "awb": "<shipment_awb>",
  "tms_api_key": "<sandbox_api_key>"
}
```

Send a customer message:

```http
POST /api/eval/conversations/{id}/messages
Content-Type: application/json
```

```json
{
  "text": "Please deliver tomorrow morning."
}
```

The evaluator completes the applicable workflow before returning agent replies.

Use authorized sandbox credentials only. The public synthetic reviewer does not require these credentials.

[Full API contracts](docs/API_CONTRACT.md)

</details>

---

## Measuring business impact

The client supplied the following four-week pilot objectives.

| Metric | Client objective |
|---|---|
| Initial customer outreach | Within 30 minutes of failure |
| Return-to-origin rate | Reduce from 31% to below 24% |
| Delivery reattempt success | Above 70% |
| Median resolution time | Under two hours |

During the first week of a real pilot, I would monitor contact rates, resolution rates, verified recovery outcomes, incorrect changes, delivery completion, opt-outs and cost per recovery.

A verified carrier update establishes that the requested operation was recorded. Measuring actual delivery success and financial impact requires downstream field data.

---

## Engineering notes

| Document | What it covers |
|---|---|
| [Discovery](docs/discovery.md) | Users, business problem, constraints and success metrics |
| [Product requirements](docs/PRD.md) | Product scope and expected behaviour |
| [Requirements traceability](docs/REQUIREMENTS.md) | Mandatory requirements, additional features and bonus evidence |
| [Architecture](ARCHITECTURE.md) | Components, state transitions and failure recovery |
| [Engineering decisions](docs/DECISIONS.md) | Design choices, alternatives and trade-offs |
| [API contracts](docs/API_CONTRACT.md) | Frontend, carrier and evaluator interfaces |
| [Evaluation methodology](docs/EVALUATION.md) | Datasets, scoring, execution and cost estimates |
| [Independent challenge](docs/CHALLENGE.md) | First-exposure results and subsequent remediation |
| [AI usage](docs/AI_USAGE.md) | AI-assisted development and runtime inference |
| [Reviewer guide](docs/FRONTEND_HANDOFF.md) | Console, customer chat and reviewer workflows |
| [Deployment](docs/DEPLOYMENT.md) | Hosting, configuration, backups and rollback |
| [Release verification](docs/PROGRESS.md#phase-9a4-hosted-acceptance) | Hosted acceptance and [Phase 8C engineering evidence](docs/PHASE_8C_PROGRESS.md) |
| [Development history](docs/PROGRESS.md) | Implementation milestones and investigations |

### External references

- [India AI Open competition rules](https://acciojob.com/aiopen/rules)
- [Official Dellivery pilot pack v1.1](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797841775583-dellivery_pack_v1.1.zip)
- [Dellivery TMS sandbox documentation](https://d2fx6o52qv8n2b.cloudfront.net/)
- [Continuous integration results](https://github.com/moto23/relay-ndr/actions)

---

## Current limitations

- External LLM inference is disabled in the deployed release.
- Independent performance on unseen customer language remains unmeasured.
- Ambiguous confirmation can require additional clarification.
- An evaluator conversation may need reopening after an API restart.
- Reviewer pincode serviceability uses documented synthetic fixtures.
- Browser voice assistance depends on browser and device support. Speech recognition may use the browser provider's services.
- A verified recipient heard one [private Infobip trial reminder](docs/PROGRESS.md) in two attempts. Integrated dispatch used fixtures. The public application cannot call customers.
- The single-host deployment remains dependent on host and DNS availability.

---

<div align="center">

**RelayNDR**

Built by [Prasad Nathe](https://github.com/moto23) for India AI Open Round 2.

[Explore the live application](https://relay-ndr.172-105-40-196.sslip.io/) ·
[View the architecture](ARCHITECTURE.md) ·
[Review the evidence](docs/EVALUATION.md)

</div>
