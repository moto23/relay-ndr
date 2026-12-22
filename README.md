<p align="center">
  <img src="frontend/src/brandmark.svg" width="76" height="76" alt="RelayNDR brand mark">
</p>
<h1 align="center">RelayNDR</h1>
<p align="center"><strong>From a failed delivery to a verified recovery.</strong></p>
<p align="center">Dellivery NDR Rescue · India AI Open Round 2 · Prasad Nathe</p>

<p align="center">
  <a href="https://relay-ndr.172-105-40-196.sslip.io/"><img alt="Open the RelayNDR live demo" src="https://img.shields.io/badge/Live_demo-Explore_platform-287d72?labelColor=142f2d"></a>
  <a href="https://github.com/moto23/relay-ndr/actions/workflows/ci.yml"><img alt="Backend and frontend CI on main" src="https://github.com/moto23/relay-ndr/actions/workflows/ci.yml/badge.svg?branch=main"></a>
</p>

[Try it](#two-minute-review) · [Architecture](#inside-the-recovery-agent) · [Evidence](#what-the-tests-measure) · [Run locally](#run-locally) · [Engineering notes](#engineering-notes)

A courier reaches the door. The customer has no cash. Can the desk switch the order to online payment before the parcel starts its return journey?

RelayNDR takes a non-delivery report (NDR), asks the customer what would help, and checks the requested change against the transport management system (TMS). The desk can follow the conversation, take over, and see exactly what the carrier confirmed.

The [client brief and kickoff](docs/discovery.md) describe a 40-person desk reaching about 35% of customers by phone. About 18% of cash-on-delivery shipments fail on the first attempt. The first chat is due within 30 minutes. The four-week pilot aims to bring returns below 24% from 31%, exceed 70% reattempt success and resolve cases in under two hours at the median. Those targets need field data.

## Two-minute review

**[Open RelayNDR](https://relay-ndr.172-105-40-196.sslip.io/) → Explore platform.** No credentials required. You get 20 isolated synthetic shipments for 45 minutes. Use fictional details. The workspace persists your actions and simulates the carrier. Reloading clears browser access.

1. **Find a case.** In **Overview**, note the rescued share. In **Cases**, filter by language or reason. Open **Workspace** and select **Shipment 01**.
2. **Switch perspectives.** Choose **Open customer chat**. Select **Draft a request to pay online**, review it and send. The request is still a proposal. Reply `yes` to confirm.
3. **Check the evidence.** Use the back arrow to return to the investigation. Under **Resolve & Log**, follow the request, customer confirmation and verified change. In a fresh session the rescued count moves from two to three out of twenty.
4. **Try a boundary.** On another open case, take over as an operator. Send `STOP` from customer chat. The thread stays silent and operator reply options disappear.

<details>
<summary><strong>Follow a Hindi recovery in Shipment 06</strong></summary>

The [seeded conversation](relay_ndr/services/reviewer.py) runs through the shared workflow. The customer asks for online payment with “ऑनलाइन भुगतान”. RelayNDR summarizes the switch in Hindi and asks for confirmation. “हाँ” authorizes that proposal. The reviewer adapter applies the command and verifies the same operation before the timeline shows success.

The [carrier adapter](relay_ndr/integrations/dellivery.py) requires both `PREPAID_PENDING` and a `PAYMENT_LINK_SENT` event for the matching shipment. That establishes a link request. Payment settlement and successful delivery remain separate outcomes.

</details>

## Inside the recovery agent

```mermaid
flowchart TD
    accTitle: How a request reaches verification
    accDescr: Two isolated APIs use the same workflow code. Each saves decisions in its own database and verifies through its own adapter.
    R["Reviewer chat and desk"] --> A["Reviewer API"]
    E["Evaluator requests"] --> B["Evaluator API"]
    A --> C["Policy and consent"]
    B --> D["Policy and consent"]
    C --> F[("Reviewer ledger")]
    D --> G[("Evaluator ledger")]
    F <--> H["Simulated carrier"]
    G <--> I["Dellivery sandbox"]
```

The two columns show separate runtime instances of the same workflow. The React console and customer chat use a Python 3.12 FastAPI modular monolith. Both deployments share [conversation logic](relay_ndr/services/conversations.py). Each runs with its own PostgreSQL 17 database. A separate private automation mode supports polling and scheduled work.

**Production inference is disabled.** Local rules handle English, Hindi, Hinglish and Tamil. They distinguish “stop calling me” from “stop the return”, retain useful address fields and ask for missing details. A proposal expires after 30 minutes. Disputing an address withdraws permission to apply it, even if the next message says yes.

An optional evaluator classifier can suggest intent and language from masked text. Deterministic code checks the original request, brand permissions, serviceability, date window and current consent. Only that code can construct a protected command. [AI-assisted development](docs/AI_USAGE.md) and runtime classification have separate evidence.

### When the carrier times out

The expensive mistake is scheduling a courier twice. RelayNDR records an operation key before the write. If the reply disappears, the worker reads the shipment back. Matching fields and timeline evidence can close the operation. Uncertain results go to review. Only a proven non-application permits a bounded write retry.

STOP immediately suppresses further replies. Human takeover pauses automation. With no response, the scheduled workflow records one reminder before handoff. A browser can dictate an editable draft and play replies using a local voice. Speech recognition may send audio to the browser provider. Outbound calls and external message delivery remain outside the demo.

## What the tests measure

The private v1.1 pack contains **2,000 unique NDR events** and **300 gold conversations**. The offline evaluator uses a fixed India-time calendar, a simulated carrier and disabled inference. An action match checks the outcome category. Exact scoring also checks the expected structured fields and behavior.

| Replay | Action | Exact or strict |
| --- | ---: | ---: |
| Official · Mon 5 Jan 2026 | 300/300 | 285/300 |
| Official · Sat 10 Jan 2026 | 253/300 | 238/300 |
| Development · used for tuning | 96/96 | 96/96 |
| Independent synthetic · first run | 12/60 | 11/60 |
| Same cases after fixes · regression | 58/60 | 58/60 |
| Synthetic smoke | 12/12 | 12/12 |
| Adversarial | 20/20 | 20/20 |

Fifteen gold cases expect a STOP acknowledgement. RelayNDR suppresses it immediately. On Saturday, 47 requested dates also fell on Sunday. The workflow refuses those slots. The original labels remain intact.

Monday produced **183 fixture-verified recoveries** across 97 reattempts, 55 address corrections and 31 prepaid requests. The independent challenge exposed substantial gaps beyond the pilot. Once those failures informed fixes, the second score measured regression coverage. Two consent-sensitive cases remain unresolved. See the [scoring protocol](docs/EVALUATION.md) and [challenge adjudication](docs/CHALLENGE.md).

## Hosted release

The [22 December 2026 deployment](docs/PHASE_8C_PROGRESS.md) retained the approved frontend and replaced both APIs on one Mumbai VPS with two vCPUs and 4 GB RAM. The [release CI run](https://github.com/moto23/relay-ndr/actions/runs/51087852451) passed 467 backend tests and the frontend checks.

| Hosted observation | Result |
| --- | --- |
| Reviewer admission · two probes | 338 ms and 221 ms |
| Metrics and cases · 20 reads each | p95 of 52.1 ms and 55.6 ms |
| Encrypted off-server restores | 36 table counts matched before and after rollout |

The probe measured a small staggered workload. The interval from drain to HTTPS readiness was 31.42 seconds. Both databases stayed on schema `0009_workflow_decision`. A single host remains a failure domain. Monitoring runs on that host. The [runbook](docs/DEPLOYMENT.md) covers certificate renewal, health checks, backups and rollback.

## Run locally

Use a fresh clone, Docker Compose v2 with `--wait` support and Node.js 24. From the repository root, copy `.env.example` to `.env` only if absent. Set a unique local `RELAY_DB_PASSWORD`, choose a free `RELAY_DB_PORT` such as `55432`, and set `RELAY_FRONTEND_MODE=demo` and `RELAY_FRONTEND_REVIEWER_ENABLED=true`. Leave provider keys empty and inference disabled.

```sh
docker compose up -d --wait db
docker compose build api
docker compose run --rm --no-deps api alembic upgrade head
docker compose up -d --wait api
curl -fsS http://127.0.0.1:8000/health/ready
cd frontend
npm ci
npm run dev
```

Open [local Vite](http://localhost:5173) and choose **Explore platform**. Vite proxies the frontend API to port 8000.

<details>
<summary><strong>Run the PostgreSQL, replay and frontend checks</strong></summary>

Use the disposable database you just migrated. In a second POSIX shell at the repository root, create a Python 3.12 virtual environment. Leave the API container in demo mode and reset the test shell to the CI defaults. The test flag enables PostgreSQL integration cases. Keep the private pilot archive outside Git.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
export RELAY_FRONTEND_MODE=disabled RELAY_FRONTEND_REVIEWER_ENABLED=false
export RELAY_TEST_POSTGRES=true
ruff check .
ruff format --check .
alembic check
pytest -q
python -m evals.replay --offline-evaluator
python -m evals.replay evals/adversarial.jsonl --offline-evaluator
cd frontend
npm run lint
npm run typecheck
npm run build
```

On Windows use `py -3.12 -m venv .venv` and `.\.venv\Scripts\Activate.ps1`. Set the same three variables with PowerShell syntax such as `$env:RELAY_TEST_POSTGRES = "true"`. The [evaluation guide](docs/EVALUATION.md) covers private data prerequisites and inference cost assumptions.

</details>

## Engineering notes

- [Discovery](docs/discovery.md) · [Product requirements](docs/PRD.md) · [M1–M6, G1–G2 and bonus evidence](docs/REQUIREMENTS.md)
- [Architecture and failure studies](ARCHITECTURE.md) · [Design decisions](docs/DECISIONS.md) · [API contracts](docs/API_CONTRACT.md)
- [Reviewer and console guide](docs/FRONTEND_HANDOFF.md) · [Verification history](docs/PROGRESS.md) · [India AI Open rules](https://acciojob.com/aiopen/rules)
