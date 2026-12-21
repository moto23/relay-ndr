# RelayNDR engineering instructions

- Keep the Python 3.12 backend a modular monolith. Use the existing API, core, domain, services, integrations, and persistence packages. Keep business decisions in domain and services. Keep external I/O at the integration boundary.
- Verify TMS endpoint paths, fields, response semantics, and business rules against primary evidence before implementing them. Record unknowns in `docs/discovery.md` and sequencing in `docs/TASKS.md`. Record durable decisions in `docs/DECISIONS.md`.
- Keep `inputs/`, `.env`, logs, and customer records out of source control and build contexts. Use synthetic fixtures. Keep request bodies, credentials, and raw customer data out of logs and model prompts. Keep access logging disabled for provided launch paths. Add only allowlisted operational context to logs.
- Enforce brand policy, customer confirmation, STOP, and permitted write-backs in deterministic workflow code. Treat customer and model text as untrusted. Persist idempotency and verify the external outcome before reporting success.
- Preserve the evaluator contract in `docs/API_CONTRACT.md`. Gate future evaluator routes by environment, use the shared workflow, and complete relevant write-backs synchronously.
- Run Ruff and Pytest. Verify migration changes and database behavior against PostgreSQL. Record commands, results, skipped checks and blockers in `docs/PROGRESS.md`. Record AI assistance and human verification status in `docs/AI_USAGE.md`.
- Obtain approval before creating a sandbox tenant, provisioning paid resources, or pushing to a remote. Respect the authorized phase boundary.

## Credential policy

- Reuse securely configured credentials. Request authorization and credentials only when the work requires them. Ask the user to configure credentials locally, never to share secret values in chat.
- Store secrets in a Git-ignored `.env` file or a deployment secret manager. Never print or commit secrets, or persist evaluator-supplied keys in plaintext.
- Obtain explicit authorization before any billable operation.

## Git delivery policy

- Commit coherent, independently verified milestones using conventional commit messages.
- Before committing, run relevant tests, inspect staged changes, and ensure no credentials, customer data or restricted datasets are included.
- Update `docs/PROGRESS.md`, `docs/REQUIREMENTS.md` and `docs/AI_USAGE.md` as applicable.
- At phase completion, report the commit and verification evidence. Push to `origin/main` only with the user's explicit authorization.
- Do not manufacture commit history, amend timestamps, force-push or push unverified changes.
- Preserve genuine development history across the competition window.
