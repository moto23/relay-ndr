# AI assistance and verification

## Hosted reliability verification

With separate owner approvals, Codex checked the deployed revision, built from the verified archive, tested the encrypted backups in isolation and deployed `4d5f790`. [Hosted checks](PROGRESS.md#hosted-reliability-release) used synthetic fixtures and evaluator route validation. Independent human walkthrough and native Tamil review remain open.

## Reliability review after 6ba452e

Codex used the supplied Claude audit to select reproductions, checked the client brief, kickoff, cached carrier instructions and prior duplicate-key evidence, then implemented bounded recovery, review and language changes. All new carrier faults used HTTP fixtures. Human review of transcripts and native Tamil validation remain open. The audit score is an estimate and was excluded from verification.

## Local release candidate

Codex reviewed the frozen traces and used observed error classes to improve scoped timing, address and consent rules. The same frozen runner measured regression after changes, and the six established replay sets were run against both candidates with local fixtures. No external model, live carrier or telephone request was used. Human transcript adjudication and native Tamil review remain outstanding.

## Targeted local remediation after the frozen holdout

Codex reviewed the original transcripts, fixture effects, audit ledger, scoring manifest and the supplied carrier and client materials. Synthetic paraphrase and ledger regressions were added locally. The post-change holdout reuses the frozen runner and scoring criteria and provides regression evidence. Human transcript adjudication and native Tamil review remain outstanding. External inference was disabled for the replay.

## Phase 9A.4 · hosted verification

Codex checked the [deployed release](PROGRESS.md#phase-9a4-hosted-acceptance) with synthetic reviewer sessions, automated browser interactions and an isolated evaluator fixture. Browser speech used simulated events. No model request, telephone call or live carrier operation was part of this release check. The earlier human playback confirmation applies only to the private Infobip trial.

## Phase 9A.4 · local conversation audit

Codex treated the supplied Claude findings as hypotheses, wrote synthetic regression cases before changing the implementation and compared both HTTP paths using disposable PostgreSQL. The challenge was authored during this audit and informed the fixes. It cannot establish independent hidden-test accuracy. Speech browser checks use synthetic events. No external inference, telephone call, hosted service change or live carrier write was used.

## Phase 9A.3B · voice preparation and acceptance

Codex reviewed Infobip's contract, prepared the [controlled checks](PROGRESS.md), integrated the reminder scheduler and verified the release. After a reporting permission failure the owner replaced the key. Two authorized standard English text-to-speech requests used synthetic content and the owner's verified number. The first expired. The owner confirmed hearing the delivery-time instruction on the second. No customer transcript, recording or external LLM was used. Scheduler tests used controlled responses. Public reviewers see simulations only.

## Phase 9A.2 · conversational recovery and reviewer continuity

Codex reproduced the reported sequence, edited the workflow and UI, and ran synthetic tests. No external inference, audio upload or live carrier operation was used for this work. A local structured classifier received two masked turns on the existing 60-case replay. Its detail and reattempt suggestions left actions and strict matches at 58/60. Neither failure justified relaxing consent. Scripted provider responses covered payment, refusal, suppression and unavailability. These checks measure application behavior, not a provider's accuracy.

Local configuration indicated a Groq setting and an evaluator OpenRouter setting. Presence does not verify credits, quota, current latency or availability. Production inference stays disabled. See [historical measurements](EVALUATION.md). Masking removes unknown words that may carry intent. There is no demonstrated gain from adding OpenCode or forwarding audio to a hosted transcription API. Browser dictation can use its own provider after the user opts in. The default follows chat context, without acoustic language detection. Human microphone, accent and voice-quality review remains open.

## Phase 9A · repository documentation

Prasad Nathe is the individual participant. Codex assisted with writing, diagramming and cross-checking the brief, implementation, stored reports, CI and reviewer journey. Impeccable guidance informed reading order, terminology and accessibility. No application changes or runtime inference were needed. The participant still owns the final explanation and human review. Historical experiments below have their own scopes and approvals.

## Phase 8C.5B · hosted verification

The owner authorized deployment, controlled hosted verification and subsequent GitHub synchronization. Codex assisted with release comparison, operational commands, restore checks, synthetic probes and the deployment receipt. Automated checks found two mistaken probe expectations about slot selection and reviewer discovery. Existing contracts resolved both. No runtime changes were made. The provider gates remained disabled. Hosted testing used synthetic reviewer cases and an isolated evaluator response fixture. No external inference requests, live TMS mutations or new human language-quality assessment occurred.

## Phase 8C.5A · pre-release assessment

Codex reviewed the bounded model adapters, masking, grounding, operator authorization, contact suppression and reconciliation. It reproduced two defects outside the challenge and implemented narrow fixes. No external inference was enabled. Tests with synthetic markers inspected both providers' actual serialized request bodies using MockTransport, checked the projected vocabulary and injected echoed error text. Names did not appear in captured operational logs or model content for these five cases. A separate Hindi marker included a protected name fragment, so bypassing both mock providers was the correct behavior.

The existing five vocabulary probes still retain 13/21 words, including payment and delivery cues across English, Hindi, Hinglish and Tamil with a Romanized example. Projection loses unfamiliar descriptions and names. Suppression and consent use unmasked local scope and exact affirmative checks. Provider payloads carry a bounded projection, stage, language and classification instructions. Responses are schema-checked, subject to grounding and unable to supply the address or approval. The Groq and restricted OpenRouter fallback paths use durable accounting and cooldowns. Captured examples cannot rule out an allowlisted word also being a personal name. Messages and address snapshots remain sensitive PostgreSQL records. Operational errors use fixed categories, access logs are disabled and the SQL engine hides parameters.

| Failure source | Plausible contribution from classification |
| --- | --- |
| Unfamiliar phrasing | A grounded model might distinguish natural refusal or a delivery preference when useful cues survive |
| Masking | Missing context cannot be recovered reliably. Prefer local extraction and clarification |
| Workflow state | Stale grants, missing address fields and STOP races require deterministic workflow checks |
| Policy | Silent STOP and Sunday constraints apply to every path |
| Consent ambiguity | The two outstanding challenge cases need explicit customer clarification |
| Fixture assumptions | Synthetic PIN coverage and the assumed opening address do not establish real serviceability or label correctness |

No controlled test measures live provider accuracy. No live experiment is justified for these two residual failures. Reconsider only for a measured class of linguistic errors with preserved cues, approved privacy review, explicit budget and independent consent to make the calls. Owner and multilingual human review remain outstanding.

## Phase 8C Batch 2

Codex checked the independently supplied synthetic challenge, prepared private adjudication notes before scoring, wrote the evaluation and admission harnesses, investigated failures and edited the backend and tests. Only the baseline preceded failure inspection. Owner and native-speaker review remain open. No live inference or carrier calls.

The classifier receives a bounded vocabulary projection, stage and language. Names and unknown words become placeholders. High-risk spans bypass suggestions entirely. A control set of five short synthetic utterances retained the following allowlisted word counts before and after, with every synthetic name removed.

| Language | Total | Before | After |
| --- | ---: | ---: | ---: |
| English | 5 | 2 | 2 |
| Hindi | 4 | 3 | 3 |
| Hinglish | 5 | 3 | 3 |
| Tamil | 3 | 2 | 2 |
| Romanized Tamil | 4 | 2 | 3 |

These counts measure visible vocabulary, not understanding. Twelve sensitive examples stayed local and their messages did not appear in captured logs. Unknown spelling, words shared with names, speech transcripts and unlabelled locations need further privacy review. This is no assurance of universal de-identification.

| Fixture | Evidence |
| --- | --- |
| A · Disabled | Deterministic challenge and official replays, no provider attempts |
| B · Structured | A grounded suggestion may propose an action. A customer must approve it |
| C · Invalid | Schema, truncation and refusal checks fail closed |
| D · Unsupported | Grounding, brand and workflow gates can override a suggestion, including a false STOP |
| E–F · Outages | Mock transports cover primary failure, restricted fallback and both unavailable |
| G · Limits | Reservations persist across restart and shared exhaustion blocks further calls. Cooldowns remain enforced |
| H · Stale | A delayed classifier cannot overwrite a newer correction or reply after suppression |

Provenance distinguishes local rules, a local classifier, validated assistance and override. Attempts and decisions are operational evidence only. Existing Groq and OpenRouter controls remain opt-in with bounded provider configuration. Neither provider was evaluated live. Neither residual miss justifies sending more text or outsourcing consent. Reconsider only with a new independent, privacy-reviewed set of unresolved intents and explicit approval of a small budget and stop conditions.

## Phase 8C Batch 1

Codex treated the external reviews as hypotheses. It authored and froze the 96 synthetic development examples before changing business logic, inspected aggregate pilot evidence locally, implemented shared rules, and ran local PostgreSQL, carrier fixture, API, offline replay and frontend checks. These examples include reported failures and development inputs seen by the implementer. No blind or native-speaker validation has occurred. The 51 original audit cases were unavailable. No live inference, TMS traffic or external deployment. Owner review of this batch remains open.

## Phase 8B

The owner reviewed and approved the visual evidence and authorized a web-only rollout, a single synthetic sandbox prepaid change with an identical retry, and GitHub verification. The operator kept the existing infrastructure and disabled external inference.

Codex performed the approved rollout and both restore drills. Hosted browser checks used emulated devices and mocked speech. The deterministic evaluator completed one sandbox write, independently checked through two carrier reads and the database ledger. The first load run encountered a rate limit during overlapping tests. The separate run passed without any configuration change. See [hosted evidence](PROGRESS.md#phase-8b-hosted-verification).

Codex inspected the public [Madar reference](https://madarplatform.com/en/) at desktop and mobile sizes, used the installed Impeccable skills and authored an original SVG delivery scene. It preserved the existing branding and policies, added independently authored test inputs, measured the code split and prepared the organizer draft. The tests use fixture classifiers. Native-speaker review, physical device performance and an organizer ruling remain open.

## Phase 8A.1

The owner approved the final visual gallery and animation recordings. Codex then backed up both databases, deployed application commit `811c280`, verified the hosted flows and restored both snapshot pairs in isolated databases. The evaluator success cases used an offline mock carrier on the same server. No production evaluator keys or provider calls were used.

Codex used the installed Impeccable layout, motion, accessibility and UI guidance to refine the existing product. It implemented workflow evidence, admission handling, browser checks and synthetic utterances, then ran local offline replays. The new utterances are developer tests, with no independent blind scoring. The LLM provenance tests substitute controlled responses. No hosted inference, gold edits or live carrier transactions were authorized or performed. Physical input testing and native-speaker review remain open.

## Phase 8A hosted verification

Codex verified the release and SSH trust, configured the approved VPS and automatic HTTPS, ran hosted synthetic checks, tested encrypted restores and service restart, and documented operations. The owner unlocked SSH locally, confirmed the cloud firewall, approved VPS changes and authorized the free ACME account. The carrier success cases were isolated fixtures. Browser speech was simulated. No paid generation or live carrier writes were requested by these tests. Human product acceptance, native-speaker evaluation, device testing, independent security review and account billing verification remain open.

## Final local release verification

Codex prepared encrypted backups, rehearsed restores, migrated both local databases and exercised the rebuilt review stack. It checked provider metadata using read-only requests and ran a synthetic workflow with networkless HTTP fixtures. The owner declined external inference. Prior provider results remain historical. Tests used simulated speech and simulated carrier effects. Physical device checks, live model behavior and a public release were not verified in this run.

## Release-default multilingual remediation

Codex grouped opening-stage misses by language and intent using local aggregate diagnostics. It updated shared deterministic interpretation and clarification, wrote independent multilingual regression cases and updated the reviewer summary. Automated checks compared the new test prompts to the supplied turns locally and replayed the pilot with simulated carrier operations and inference off. No provider was called. Human review of language nuance and performance on fresh conversations remains open.

## Final pre-deployment audit

Codex verified the supplied archive locally, introduced an explicit provider-disabled evaluator replay and compared it to the fixture classifier. The audit found missing operator replies and a stale three-case release smoke. Codex added localized operator-selected messages, audit attribution, a median duration and an aggregate reviewer disclosure. Tests used synthetic browser speech, a fixture carrier and local PostgreSQL. No new model or live carrier evaluation was performed. Human review of localized copy and device speech remains open.

## Phase 7D

Codex authored 20 synthetic reviewer scenarios and exercised them through the deterministic conversation service, local writer and UI. The problem owner approved the Phase 7C design and supplied the updated scoring rubric. Codex mapped the criteria to existing evidence and tested the expanded reviewer in Edge. Human acceptance of the dataset and product walkthrough remains pending.

## Phase 7C

Codex refined the existing React, Motion, CSS and SVG presentation and extended the voice browser regression. It compared production builds in Edge, reviewed desktop and mobile captures, checked keyboard interaction and reduced motion, and recorded a synthetic reviewer flow. Browser speech events and playback were simulated. Human visual approval, screen reader review and physical microphone and speaker checks remain pending. [Local evidence](PROGRESS.md)

## Phase 7B.5

Codex corrected premature failure handling and added controlled retry, rate-limit and lost-acknowledgement tests. After 171 local tests passed, Codex used separate authorization for one fresh synthetic sandbox run. A read-only ledger check confirmed both writes and the audit sequence. The run used an advanced service clock. Human review of the results remains pending.

With subsequent explicit approval, Codex executed one bounded sandbox run, counted HTTP methods and status codes, and checked aggregate local ledger counts after the stop. No response bodies, credentials or shipment identifiers are included in the evidence. The upstream 500 prevented live workflow verification beyond ingestion.

Codex checked outgoing scope and secret signatures, pushed the authorized checkpoint and verified both hosted jobs and the backend test count. Codex inspected the unattended verification runner and requested bounded authorization. GitHub ran the tests with fixture TMS responses.

## Phase 7B.4

Codex inspected the pushed Actions run read-only, corrected CI, implemented brand resolution, budget admission and bounded rehearsal, isolated test schemas, updated the runbook, and ran the [local checks](PROGRESS.md). Tests used synthetic wire responses and offline replay. Physical voice review, client policy approval, hosted CI, live unattended TMS writes and production operator sign-off remain outstanding. No new provider, outbound call or deployment evidence was collected.

## Phase 7B.3

Codex reviewed the prior OpenRouter rejection offline, implemented the browser voice controls and ran the checks in PROGRESS.md. Automated Chromium tests used synthetic transcripts, fixture replies and simulated permission failures. Human microphone, speaker, accessibility and multilingual accuracy review remain pending.

## Phase 7B.2 targeted live verification

With explicit authorization, Codex ran two external masked classifications against the shared workflow. Local fixture setup initially stopped before inference and was corrected. Groq returned a validated result. A fixture Groq 503 exercised the real OpenRouter fallback, whose response failed validation. Codex stopped at that error. Only the direct Groq conversation completed duplicate confirmation and fixture read-back. See PROGRESS.md for usage and measured outcomes.

## Phase 7B.2 credential remediation

Codex verified local credential presence and example placeholders, scanned working files, Git objects, the index diff and built frontend assets with content-free reporting, and prepared the bounded live verification plan in PROGRESS.md. The owner reported revocation. Remote credential validity and the proposed two-call verification await authorization. No inference was performed during this audit.

## Phase 7B.2 - 2026-12-21

Codex reviewed the shared policy and inference paths and official provider documentation, implemented optional failover, wrote synthetic attack cases and verified the [local checks](PROGRESS.md). With explicit authorization, Codex ran the hybrid Groq sample (three starts under an eight-start cap) and two direct OpenRouter probes. No retries or live writes. The provider outputs were used for intent and language only. Codex narrowed the date guard after a live mismatch and verified the correction offline. [Evaluation](EVALUATION.md) records measured usage and limitations. Native-speaker review and a live test of the final correction have not occurred.

A configuration inspection printed an OpenRouter credential from an unintended populated example entry. Codex removed the entry, left the ignored local configuration intact and advised revocation. No credential values belong in reports or staged files.

## Phase 7B.1 - 2026-12-21

Codex traced the deployment gates and recovery workflow, implemented PostgreSQL inference reservations, scheduled work and restart checks, and prepared a bounded multilingual plan. Verification used controlled HTTP responses, disposable PostgreSQL databases and an isolated local release build. The aggregate meter showed zero live starts. The historical provider and TMS results are documented in [evaluation](EVALUATION.md). Human authorization for the proposed batch and operator review of the live polling configuration remain pending.

## Phase 7A.5 · 2026-12-21

Codex applied the installed design and accessibility guidance to the existing illustration and frontend. It checked pilot baseline wording against discovery, inspected desktop and mobile screenshots, recorded the local animation, and ran the verification described in [progress](PROGRESS.md). Recovery checks used private synthetic sessions. Human visual approval is pending.

## Phase 7A.4 - 2026-12-21

Codex reviewed the existing product in Chrome, applied the local Impeccable and better-design guidance, and implemented the frontend refinement. The reference sites informed design principles only. No suitable local logistics photography was available, so Codex authored a fictional SVG street map. No third-party artwork was copied. Codex inspected screenshots and ran the [checks in progress](PROGRESS.md) with isolated synthetic cases. No external TMS writes, billable inference, remote push or deployment occurred. The user retains visual approval.

## Phase 7A.3 · 2026-12-21

Antigravity built the public scrollable RelayNDR website at `/`, separated operator authentication to `/login` and the authenticated dashboard to `/console`, added a lazy-loaded Three.js hero scene with isometric SVG fallback, applied Impeccable and `better-*` design guidance, rebuilt the `relay-phase7a2-review` web container on `http://127.0.0.1:8081/`, and verified top-to-bottom desktop and mobile views via Chrome CDP against the real FastAPI/PostgreSQL review stack. Reference research used web summaries for Terminal Industries / REJOUICE and Madar / Vide Infra (live browser browsing was unavailable in this session). No backend changes, live TMS writes, billable AI calls, commits, or deployments occurred. See [progress](PROGRESS.md).

## Phase 7A.2 · 2026-12-21

Antigravity refined the `frontend/` UI on top of Phase 7A.1 (`512daeb`) using the Cinematic Delivery Recovery Intelligence token palette, introduced the dual-mode `RelayLine` component (illustrative entrance flow and backend-derived workspace progress tracker), upgraded the product entrance, dashboard, workspace, audit timeline, and customer chat, and performed a pixel-level visual critique and polish pass. Verification used `npm run typecheck`, `npm run lint`, `npm run build`, mathematical WCAG contrast checks, static security scanning, and real headless Chrome CDP automation (`1440×900`, `390×844`, `360×800`) against a temporary out-of-repo synthetic API proxy mirroring `docs/frontend-openapi.json`. Design reference research used web summaries for Linear and Plain; external browser browsing for Madar and United Carriers was unavailable in this session, and the Impeccable CLI engine binary was blocked by sandbox permissions. No backend changes, live inference, live TMS calls, commits, or deployments occurred. Live FastAPI/PostgreSQL E2E and human screen-reader review remain pending. See [progress](PROGRESS.md).

## Phase 7A.1 · 2026-12-21

Codex implemented reviewer admission, expiry, synthetic isolation, the browser handoff, and single-origin routing. Verification used disposable local PostgreSQL databases, production browser assets and fictional input. The evaluator routing smoke rejected incomplete envelopes and an unbound conversation before contacting TMS. Reviewer recovery verification used the local simulator. Phase 7A.1 generated no hosted inference requests or sandbox traffic.

## Groq reliability · 2026-12-21

Codex reviewed the sanitized transport summary, masked cues, strict schema and Groq documentation, reproduced the workflow failure with injected predictions, and implemented and tested the hybrid decision path. The offline replay used gold for selection and scoring only. After offline checks and explicit user authorization, a guarded local runner dispatched four masked GPT-OSS 20B requests with no retries or provider switch. Three were direct diagnostic probes, one used the shared workflow. No model output supplied operational fields or authorized a write. All TMS outcomes were simulated. See [results, usage and limitations](EVALUATION.md). Independent human language review remains pending.

## TMS-2 · Approved Groq sample

After explicit approval, Codex used the existing local Groq credential for a single capped batch. The transport counted three generation starts, recorded only response classifications and stopped on the first failure. Input passed through the existing mask and schema guard. TMS verification stayed in the fixture. The same-sample weekday and weekend comparisons used no provider calls. Gold was used for selection and scoring. See [evaluation evidence](EVALUATION.md).

## TMS-2 · 2026-12-21 workspace date

Codex validated the supplied v1.1 archive, adapted the replay and scoring, fixed reproducible workflow defects, and tested the resulting code with PostgreSQL and local frontend checks. The offline classifier used masked turns and stage. Gold outcomes were used in validation, sample selection and scoring, with no gold fed to the conversation engine. The TMS poll used the existing tenant credential. No new tenant, live TMS write, billable model call or cloud deployment occurred. Groq sampling and the cost estimate were prepared from published rates. Independent human and live-language quality review remain pending. See [evaluation](EVALUATION.md).

## TMS-1 · 2026-12-21 workspace date

Codex inspected the organizer's new documentation and the supplied v1.1 archive, created one authorized tenant, implemented and tested the adapters, and verified local HTTP and browser behavior. The live smoke used explicit selections with inference disabled. Gold labels were excluded from agent inputs. Lost response and cross-tenant scenarios used controlled HTTP fixtures. No billable model request or 300-case replay ran. Independent human review remains pending. See [verification evidence](PROGRESS.md).

## Phase 7A · 2026-12-21 workspace date

Codex reviewed deployment inputs and removed a credential from the pending example without printing it or changing the ignored local configuration. It prepared the release images, proxy, Compose modes, role validation, smoke checks and [runbook](DEPLOYMENT.md). It exercised Docker Desktop, local Chrome, PostgreSQL, a disposable TLS certificate, injected migration failure, backup recovery and synthetic read traffic. [Progress](PROGRESS.md) records test results and measurement limits. No live inference, TMS requests or hosting changes occurred. Independent human review and hosted validation remain pending.

## Phase 6C · 2026-12-21 workspace date

Codex reviewed the Phase 6B source, checkpointed it, implemented integration and accessibility fixes, and verified real local Compose, browser and evaluator behavior. Playwright used the installed Chromium browser and synthetic case data. Evaluator and verified write-back behavior used controlled adapters. No live inference, tenant creation or hosted deployment occurred. Human and screen-reader review remain pending. See [progress](PROGRESS.md).

## Phase 6B · 2026-12-21 workspace date

Antigravity scaffolded and implemented the `frontend/` React/TypeScript/Vite/Tailwind application from [FRONTEND_HANDOFF.md](FRONTEND_HANDOFF.md) and [frontend-openapi.json](frontend-openapi.json), applying Impeccable and `better-*` design guidance (layout, typography, color contrast, motion, accessibility). It ran `typecheck`, `lint`, `build`, static security scanning, mathematical WCAG contrast checks, Vite proxy smoke tests against a temporary out-of-repo synthetic mock API, and headless Chrome screenshots of `/login` and `/chat` entry. Interactive authenticated browser verification (`chrome_devtools` MCP), real FastAPI/PostgreSQL demo-mode E2E, live TMS verification, and human review remain pending. See [progress](PROGRESS.md).

## Phase 6A · 2026-12-21 workspace date

Codex implemented and tested the private frontend API, schema export and handoff. It used a disposable PostgreSQL database and controlled workflow fixtures. The one authorized live Groq request contained synthetic masked input and returned a validated classification. See [progress](PROGRESS.md).

## Phase 5 · 2026-12-21 workspace date

Codex verified the ignored local credential by presence and in-memory equality with the resolved Compose API setting. It submitted one authorized synthetic Gemini request and received HTTP 402. It made no further live inference requests. Codex implemented the harness, usage accounting, fallback and defensive tests, and ran synthetic replay with fixture inference and fixture TMS evidence. The official release asset remained unavailable. See [evaluation](EVALUATION.md) and [progress](PROGRESS.md).

## Phase 4 · 2026-12-21 workspace date

Codex implemented the conversation service, localized templates, Gemini classifier adapter and gated evaluator routes. Google lists Gemini 3.1 Flash-Lite as stable with structured outputs. The synthetic tests exercised the production workflow using controlled provider and TMS responses. They establish state, privacy and integration behavior. Native-speaker quality review and the 300-case evaluation are pending. [Google model documentation](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite)

The public pilot release returned 404 and the workspace had no conversation file. The user authorized using earlier pilot evidence and synthetic fixtures. The authorized live smoke test stopped at local credential loading before dispatch. No model generation, billing change or key rotation occurred.

## Phase 3 · 2026-12-21 workspace date

Codex added the credential policy, implemented the internal write ledger and fixture adapter tests, and ran the PostgreSQL, migration and Ruff checks recorded in [progress](PROGRESS.md). The single documentation retry returned an access error. Adapter outcomes and lease/retry settings are local design choices. The tests establish local recovery behavior only. Sandbox verification and human review remain pending.

## Phase 2 · 2026-12-21 workspace date

Codex checked the pilot archive digest and inspected the README, kickoff, event field names and distinct event ID count. It implemented the generic GET transport, ingestion service, migration, local seed importer and synthetic tests. HTTP fixture header names, parameters and envelopes exist only to exercise adapter behavior. The official TMS docs remained unreachable. Codex ran the [recorded verification](PROGRESS.md) locally using real PostgreSQL and reviewed the milestone changes. No live tenant or customer conversation was used.

## 2026-12-21 · workspace execution date

- Codex inspected the fresh workspace and prerequisites, read the published pilot pack and sampled dataset structure, and drafted the Phase 1 backend, tests, configuration and documentation.
- Codex verified the pilot archive against its published SHA-256, reviewed the brief and kickoff, and used only aggregate fixture counts and field structure in the documentation. Phase 1 made no application model calls. Development verification used a disposable local PostgreSQL stack.
- Codex executed the commands in [progress](PROGRESS.md) and revised the code based on lint, HTTPX compatibility and Compose startup results. The client and evaluation features were documented from source material. TMS endpoint contracts, hosted CI and human review remain pending.
