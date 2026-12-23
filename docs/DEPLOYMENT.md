# Single-host release runbook

## Reliability cutover precautions

Keep reviewer and evaluator databases isolated. The reviewer displays synthetic cases only. The evaluator records reminder deadlines internally. Public review has no carrier polling or external reminder delivery. Before switching or rolling back, drain both APIs and check again for active operations. In particular, an HTTP 500 can leave a retry with prior checks. An older image could treat that row as unsent. Keep such work on the matching version for reconciliation and preserve its operation key.

## Hosted reliability release

Mumbai serves `4d5f79065a9096224a5a0da7a459b63a4d162102` using the existing Compose configuration and schema 0009. See the [release receipt](PROGRESS.md#hosted-reliability-release). Keep encrypted pair `20261223T125847Z` and the previous directory `/srv/relay/b88228a8c1f887a056518b93b807be334075b5c1`.

For compatible rollback, use the precautions above. Drain web and both APIs, check for unresolved work and verify the five `pre-4d5f790` tags against the [previous image identities](PROGRESS.md#final-hosted-release). Restore their corresponding latest tags, atomically point `/srv/relay/current` back to the previous directory and use the existing wrapper with `--no-build --pull never`. Require both migration jobs to exit zero. Start both APIs, check drift and readiness, then start web and verify HTTPS, routing, isolation and monitoring. Keep both data volumes and reconcile uncertain effects on the matching revision before rollback.

## Final hosted release

The previous rollout served application commit `b88228a8c1f887a056518b93b807be334075b5c1` with the existing reviewer and evaluator split, schema 0009 and Compose configuration. The [hosted receipt](PROGRESS.md#final-hosted-release) identifies the archive, image digests, exact running manifests, health and synthetic acceptance. The web image includes the separately labelled frozen holdout progression. Retain encrypted pair `20261223T113943Z`, the immediately previous release `ee0b422` and its matching images.

For a cutover, record the currently running backend, migration and web digests. Verify encrypted backups and isolated restores of both databases. Drain active work, including unresolved carrier operations. Replace the web image, two APIs and migration jobs using the existing publication procedure and keep both database volumes. Verify readiness, HTTPS, route separation and monitoring using synthetic traffic. Evaluator sessions are process-local and may need reopening.

For compatible rollback, verify schema 0009 and check active work. Drain web and both APIs. Verify and restore the five `pre-b88228a` tags as the corresponding latest tags. Point `/srv/relay/current` at the retained `/srv/relay/ee0b42295f91743db6c2b66e109b43f46d67e186` directory. Use the existing wrapper to run both migration jobs, verify zero exits, then restart both APIs and web with readiness checks. Preserve both current databases and reconcile uncertain carrier effects by read-back. Review pending opt-outs after rollback because older code has a smaller read-back allowance.

## Phase 9A.4 · previous production release

Both APIs and migration jobs used `ee0b422` on the existing Mumbai host. See the [historical release receipt](PROGRESS.md#phase-9a4-hosted-acceptance) for digests and the restore drill. That cutover retained the web image, two PostgreSQL volumes, isolated networks and schema `0009_workflow_decision`. Keep the calling and inference gates off. The private voice restrictions below still apply.

**Compatible rollback.** Check active work, drain web and both APIs, and preserve new records. Compare the four `pre-9a4` backend tags with the [9A.3B receipt](PROGRESS.md#phase-9a3b--hosted-release--23-december-2026-ist) (image prefix `dd1c30d2db30`). Confirm both schemas are 0009. Restore those four latest tags and atomically switch `/srv/relay/current` to `/srv/relay/8740809cb6a72045c817bdc2728b76872a121fb4`. Use the existing wrapper with `up -d --no-deps --no-build --pull never --force-recreate migrate evaluator-migrate`. Require both exit codes zero, then run the same command for `api evaluator-api` with `--wait`. Check digests and schema drift, start the unchanged web container and verify HTTPS, isolation and monitoring. Reopen evaluator bindings as needed. Review unresolved opt-outs manually on the older backend. Never downgrade or restore over live volumes for this switch.

## Phase 9A.3B · previous production release

The [release receipt](PROGRESS.md) identifies the application snapshot and images. Both APIs and migration services use the same verified backend. The frontend image, Compose files, volumes and schema 0009 are unchanged. The build snapshot is a Git tree created before publishing documentation. Only allowlisted paths enter the archive.

**Keep calling disabled.** No Infobip variables belong in the hosted reviewer or evaluator environment. A new reviewer session shows simulated reminders on shipments 4, 9 and 13. Use the existing HTTPS probe below to check those histories and access isolation.

The private scheduler requires the frontend, evaluator and carrier automation to be disabled. It reads process variables under `RELAY_INFOBIP_` only when `VOICE_ENABLED` is explicitly true. A future authorized test needs a dedicated synthetic database, source `voice-trial`, a synthetic AWB starting with `SYNTHETIC-`, a specific `CONSENT_CHAT`, timezone-aware `CONSENT_UNTIL` and `EXPIRES_AT`, verified `TEST_TO_NUMBER`, trial `FROM_NUMBER`, `BASE_URL` and protected `API_KEY`. Default `MAX_CALLS` is zero and `PREVIOUS_ATTEMPTS` defaults to two. Preserve both prior attempts across database restores. No additional budget is authorized. Do not infer an expiry from the displayed remaining days.

For rollback, drain web and both APIs, preserve current records and verify the schema. Confirm the `pre-9a3b` tags match the prior API and web digests in [progress](PROGRESS.md) and migration prefixes `e1cc69cbd1a6` and `0ba98fd0d6ee` respectively for reviewer and evaluator. Restore the four backend latest tags, switch the current symlink atomically to `/srv/relay/b69e4ca06779eec7017ad19d7bd17e02d3dbd7f3` and use the existing wrapper with `up -d --no-deps --no-build --pull never --force-recreate migrate evaluator-migrate`. Require both exit codes zero. Repeat for `api evaluator-api` with `--wait`. Check drift, start the unchanged web container and verify HTTPS and isolation with the matching prior probe. Do not overwrite either database. Reopen evaluator sessions as needed.

## Phase 9A.2 · previous production release

The web, API and migration images use the staged Git tree `b69e4ca06779eec7017ad19d7bd17e02d3dbd7f3` (tag `b69e4ca06`). The release preceded the publication commit. The archive excludes tests and documentation. The tree ID identifies the local build snapshot. It is not a public commit. The release check compares the allowlisted archive contents against the publication tree. Both databases remain at `0009_workflow_decision`. See [verification](PROGRESS.md) for image digests and restore checks.

### Compatible rollback from b69e4ca06

Drain ingress and both APIs after checking recent activity. Take and verify a new encrypted pair. Preserve both current volumes and reconcile any uncertain writes. Check schema compatibility. The retained `pre-9a2` tags for web, both APIs and both migration services must match web `982b576` and API/migration `7334861`. Restore those five latest tags and switch the current symlink atomically to `/srv/relay/733486169da4d2ee62356e17481b51e5982af608`. Use the existing wrapper with `up -d --no-deps --no-build --pull never` for both migration jobs, require zero exits, then use the same options with `--wait` for both APIs and finally web. Check digests, schema drift, HTTPS, routing, isolation and monitoring. Expect fresh reviewer entry on the previous UI and reopened evaluator sessions. Never overwrite production data with an earlier backup for this rollback.

## Phase 8C.5B · previous production release

[RelayNDR](https://relay-ndr.172-105-40-196.sslip.io/) ran both APIs and migration images at `7334861` with the existing `982b576` frontend and two separate PostgreSQL databases at `0009_workflow_decision`. The [deployment receipt](PHASE_8C_PROGRESS.md) records full hashes, hosted checks and timings. The restored encrypted pairs are `20261222T144512Z` before cutover and `20261222T145011Z` after acceptance. Retain both plus newer backups. The older sections document prior releases.

### Compatible rollback from 7334861

1. Pause ingress, check for active users, drain both APIs and secure a fresh encrypted pair. Review any nonterminal operations and preserve every record since the snapshots. Verify both revisions remain 0009. If data integrity or schema compatibility is uncertain, keep writes paused and obtain a separate recovery decision.
2. Keep both database services, project name, volumes and the web image intact. The previous release directory is `982b57666efae8af98e53c56f51e5b0322ab3b74`. Both API and both migration images have retained `811c280` and `pre-8c5b` tags. Verify the tags match one another and the previous API IDs start with `010436fd11a8` and `037e7ad791f1` respectively. Restore their corresponding latest tags and atomically repoint the current symlink to the previous directory.
3. Use the existing privileged wrapper and `up -d --no-deps --no-build --pull never migrate evaluator-migrate`. Require both exits zero. Repeat with `--wait api evaluator-api` in place of the migration names. Check image IDs, health, both schema revisions and drift. Confirm suppression and reconcile uncertain operations before reopening. The previous APIs lack the latest dispatch and consent fixes. Keep unsafe writes paused even if health is green.
4. Start the retained web container, verify HTTPS, evaluator rejection paths, reviewer isolation and monitoring. Reopen evaluator sessions as needed. A compatible rollback never restores over live data, downgrades a database or blindly repeats a carrier request.

## Phase 8C.5A · local candidate and proposed 8C.5B procedure

No production connection was made. Last recorded hosted versions are web 982b576 and APIs 811c280. Local candidate 7334861 leaves the frontend, dependency lock, deployed proxy configuration and schema 0009 unchanged. The existing web-only procedure below is historical. This release would replace both APIs and their matching migration images.

1. Obtain owner approval for the exact backend rollout and operational checks. Verify the pinned host key, actual running tags, both schema revisions, capacity, certificate, monitor and backups. Preserve the same host, resources, domain, project, volumes and provider gates. Stop if the observed baseline differs until reconciled.
2. Stage only tracked allowlisted build inputs. Retain the previous release and immutable image tags. Build both APIs and both migration images from the same verified revision. Inspect configuration without printing interpolated values. Confirm separate credentials and networks, no public internal ports, disabled inference and no automation key.
3. Schedule a quiet window. Drain ingress, check for pending operations, active sessions and unresolved evidence. Evaluator capabilities are in memory and will require reopening. Quiesce web and both APIs while keeping the databases available. Create and transfer fresh encrypted backups of both databases. Require successful checksum and isolated restore of each before switching. Do not discard newer ledger state.
4. Switch the release atomically. Run both existing migration jobs and require 0009_workflow_decision plus clean drift checks. Start both APIs, verify readiness separately, then start the unchanged web proxy. Verify public HTTPS, health, session isolation, a synthetic reviewer journey, STOP, and both evaluator routes with rejected local envelopes. No real evaluator key is required. Check error rates, resource use and timers before restoring normal traffic.
5. If checks fail, drain traffic again and retain the failed release and logs without sensitive content. At unchanged 0009, restore both prior 811c280 API tags, matching configuration and migrators on the existing volumes. Keep the approved web. Recheck migrations, readiness, HTTPS and persisted state. Preserve suppression and reconcile outstanding operations. The old API lacks the new dispatch safeguards. Do not reopen writes where they could run unsafely. For actual data corruption or incompatible schema, stop and request recovery approval. Restore into isolated storage, reconcile post-backup changes and cut over only after verification. Never delete the live volumes or replay uncertain writes blindly.

The local drill tests the repository Nginx paths. The outer host proxy, TLS renewal, public rate limits, encrypted backup keys and VPS capacity require separate authorized checks. Pushing, live TMS effects, external inference and submission require their own authorization.

## Phase 8B web rollout

The [live application](https://relay-ndr.172-105-40-196.sslip.io/) served web release `982b576` with the unchanged `811c280` APIs and schema 0009. See [hosted verification](PROGRESS.md#phase-8b-hosted-verification). Retain the restored pre-switch pair `20261222T120629Z` and post-switch pair `20261222T121236Z`. Only the latter includes the sandbox write ledger.

Verify the local release and approval first. Compare the staged backend, migrations, dependencies, Compose files and proxy configuration with `811c280`. These files must match for this web-only rollout. Keep schema 0009, database volumes, the running APIs, provider ceilings and the existing domain. Verify the old web image against its rollback tag. Retain the old directory and tag. Before switching web, run the encrypted backup service, pull the completed pair to the protected Windows profile and run the isolated restore drill below.

Switch the release symlink atomically and run `sudo /usr/local/sbin/relay-compose up -d --no-deps --no-build --pull never --wait web`. Verify public HTTPS, both evaluator gates, the four browser suites, isolation and load. For a compatible rollback, restore the previous web tag as `relay-review-web:latest`, switch the symlink back to the retained 811c280 release and repeat the web-only command and readiness checks. Preserve the existing databases. A web rollback cannot undo a carrier change.

The single authorized synthetic prepaid check and identical retry are complete. Do not repeat them during smoke tests or rollback. Reconcile ambiguous results from the ledger and fresh reads. Any further sandbox write requires separate approval.

## Phase 8A.1 upgrade

Phase 8A.1 deployed `811c280` at 0009. See [hosted verification](PROGRESS.md#phase-8a1-hosted-verification). Retain the 0008 rollback pair `20261222T113106Z` and the verified 0009 pair `20261222T113456Z`. The older pair predates the hosted tests. Preserve subsequent activity and reconcile it before any rollback.

Before rollout, set `RELAY_REVIEW_ORIGIN` to the local production build and run `node frontend/tests/landing-story.cjs`. Repeat against the public URL after rollout. This check uses only same-origin reads. For manual review, pause and resume the van with the keyboard, scroll through the parcel handoff, replay the customer replies, switch languages and expand the payment policy. The homepage is illustrative. For persisted evidence open Shipment 01, draft a request in customer chat, send it, confirm and return to the investigation.

Keep the same hostname, networks, credentials, cost ceilings and proxy. Build from the allowlisted release archive and retain the previous images. Check for active evaluation and pending operations. Quiesce web and both APIs, take and transfer the encrypted pair, then switch the release and run both migrators with Compose. Expect `0009_workflow_decision` in each public schema, 12 reviewer tables in the private demo schema and no demo schema tables on the evaluator. Older turns have no retrospective classifier labels.

Run `node frontend/tests/recovery-journey.cjs` with the HTTPS origin below for two additional reviewer sessions. Test a payment change through chat, then return to the decision timeline and the console. Allow at most 10 new sessions per minute, 60 active sessions over 45 minutes and 90 mutations per session. Reuse an open tab when possible. Wait for capacity after a 429.

For rollback from 0009 to 0008, follow the **incompatible schema** procedure below. The previous migrator cannot resolve the newer revision. The 0009 downgrade refuses a populated public evidence table. Preserve the latest encrypted pair and reconcile any events since the pre-upgrade backup before cutover. Obtain approval before any destructive recovery.

## Phase 8A production review

[Open RelayNDR](https://relay-ndr.172-105-40-196.sslip.io/) and choose **Explore platform**. Use fictional inputs. The evaluator paths use the same HTTPS origin and require an authorized tenant for live operations. The [22 December checks](PROGRESS.md#phase-8a-hosted-verification) used no live keys. Keep the host available through 31 January 2027. Review continuation on 2 February. No automatic shutdown or deletion is scheduled.

### Operating the host

- The original baseline was `87bfe78`. The Phase 8A.1 API release was `811c280`. The Docker build contexts came from allowlisted Git archives. They exclude developer env, pilot files, tests, logs, agent directories and repository metadata. Use the same immutable commit for both APIs and their migrators.
- Use the pinned host key and existing SSH agent. The non-root deployment login stages the archive and can read encrypted snapshots. Only the separate administrative login can elevate. Neither login belongs to the Docker group. Both use the owner's existing key, so compromise of that key also compromises administrative access. Root SSH, forwarding and passwords are disabled. Preserve console access and verify another login before rotating keys or changing ingress.
- The owner confirmed the cloud firewall drops unsolicited inbound traffic, restricts SSH to the owner's IP and permits public TCP 80 and 443. Outbound default is accept. UFW denies other ingress. The host's IPv4 SSH rule relies on the upstream source restriction. Check Cloud Manager before changing that restriction.
- Host Nginx redirects HTTP reads, rejects plaintext writes and serves HTTP-01. TLS 1.2/1.3 fronts only loopback port 8080. Both proxies disable access logging. At the reliability cutover, host `nginx -T` showed per-IP limits of 3 requests/s with burst 8 for the evaluator and 12 requests/s with burst 36 for other API routes, returning 429 on rejection. These settings are external to the repository and were inspected without load testing. Application admission limits and the rolling carrier request budget apply independently. The free wildcard DNS depends on the current address and third-party resolution.
- `certbot.timer` handles renewal. The deploy hook tests and reloads Nginx. Check expiry, port 80 challenge reachability and DNS before renewal. The first certificate expires 22 March 2027. The reload hook passed. No renewal event has yet been observed. No email is registered with ACME.
- `/srv/relay/current` points at the reviewed release. The root-only `/usr/local/sbin/relay-compose` wrapper clears inherited overrides and selects production plus review with a root-only private environment. Four separately generated random values protect the two database administrators and application roles. Both inference flags and all three ceilings remain off or zero. No operator TMS key is installed.
- `relay-check.timer` probes five healthy services, public HTTPS readiness, at least seven days of certificate validity, more than 8 GiB free and a completed backup less than 30 hours old every two minutes. Inspect failures in the journal. This is host-local monitoring without external paging. A full host outage requires an independent check. Docker restarts exited services. Health check failures alone do not trigger restarts.

Run as the administrative SSH user. Avoid environment or raw log dumps.

```sh
sudo /usr/local/sbin/relay-compose ps -a
sudo /usr/local/sbin/relay-compose exec -T evaluator-api python -m relay_ndr.services.evaluator_agent
sudo systemctl start relay-check.service
systemctl show relay-check.service relay-backup.service -p Id -p Result
systemctl list-timers relay-check.timer relay-backup.timer certbot.timer
```

To repeat the controlled HTTPS checks, run the following on the client with Python 3.12, Playwright and Chromium available. Allow for four 45-minute synthetic sessions. The optional load flag adds exactly 40 authenticated reads. The speech test loads deployed assets and intercepts chat requests and speech events.

```powershell
$env:RELAY_REVIEW_ORIGIN = 'https://relay-ndr.172-105-40-196.sslip.io'
.\.venv\Scripts\python.exe deploy/review_probe.py $env:RELAY_REVIEW_ORIGIN --load
node frontend/tests/reviewer-acceptance.cjs
node frontend/tests/voice-chat.cjs
```

### Backups and recovery

The persistent `relay-backup.timer` runs at 20:30 UTC (02:00 IST). It streams a custom-format dump from each database into separate OpenSSL CMS AES-256-GCM archives for the Windows recovery certificate. Only the public certificate resides on the host. The service writes the release ID, SHA-256 manifest and completion marker under `/var/backups/relay`. Each database has its own snapshot time. Quiesce writers before a coordinated upgrade backup. Growth to 2 GiB of archives or free space of 8 GiB or less blocks another run. No automatic pruning. Review storage and obtain approval before removing anything.

The limited Windows task **RelayNDR Encrypted Backup Pull** runs at logon and 09:00 IST. It runs a private copy of [pull-backups.ps1](../deploy/pull-backups.ps1) under `%LOCALAPPDATA%\RelayNDR\production`. It fetches completed snapshots missing locally through pinned SSH and verifies all three checksums. The client must be signed in, online, on an allowed source address and able to sign via the SSH agent. Task result zero and the latest verified timestamp establish successful transfer. Missed runs extend the off-site recovery window. Preserve the protected Windows profile, encrypted key, DPAPI blob and recipient certificate. Loss of that profile can prevent recovery. No independent key escrow was configured.

Use the following drill from the project root under the owning Windows account with Git OpenSSL, Docker Desktop and the pinned PostgreSQL 17 image present. Substitute the intended UTC snapshot. The [verifier](../deploy/verify_backup.py) checks hashes, decrypts in memory and restores into two new databases on a temporary network-disabled PostgreSQL instance. Compare all counts before reviewer expiry can change them. The drill accepts small 0008 or 0009 review dumps.

```powershell
$base = Join-Path $env:LOCALAPPDATA 'RelayNDR\production'
$protected = [IO.File]::ReadAllBytes("$base\recovery.dpapi")
$unlock = [Security.Cryptography.ProtectedData]::Unprotect($protected, $null, 'CurrentUser')
try {
    [Text.Encoding]::ASCII.GetString($unlock) | .\.venv\Scripts\python.exe deploy/verify_backup.py 20261222T095200Z
    if ($LASTEXITCODE -ne 0) { throw 'Restore failed' }
} finally {
    [Array]::Clear($unlock, 0, $unlock.Length)
}
```

### Rollback on this host

1. Drain admission and wait for evaluator conversations to finish. Record pending ledger entries and cumulative inference counts. Stop the web and both APIs. Leave both database services running. Run `sudo systemctl start relay-backup.service` and verify the off-host copies before making changes.
2. The first known-good baseline is `87bfe78`. Protected directory `/srv/relay/rollback-87bfe78` contains image IDs, matching proxy configuration and a private configuration snapshot. Five application and migration images have the tag `87bfe78`. Keep the pinned database digest. Verify image IDs and retain the current certificates and any subsequently rotated secrets.
3. For compatible schemas, point the release symlink back to the retained directory. Use the saved image IDs for the matching Compose services, verify proxy configuration with `nginx -t`, and start using the wrapper with `up -d --no-build --pull never --wait`. Check both migration exits, both Alembic heads and drift, health, provider counters and synthetic routing before restoring ingress.
4. For incompatible schemas, restore the matched encrypted pair to a fresh isolated project with independent secrets and volumes. Follow the restoration procedure below with decrypted streams supplied over a trusted channel. Reconcile ledger outcomes, STOP, access revocation and metering before switching the proxy. Preserve failed volumes. Never run a blind downgrade or replay ambiguous work.

The restart and isolated restores were exercised. The first release has no older production version to switch back to. A complete machine rebuild and a live rollback were not exercised.

### Hosting budget

Use the existing 4 GB VPS only. At the supplied [plan price](https://www.akamai.com/cloud/pricing/cpu) of $0.036/hour capped at $24 per month, allow up to 240 hours in December, a full January and 48 hours in February. That is about $34.37 through the review date before tax, overages or unrelated charges. Reserve $40 of the reported $100 credit. Verify credit expiry and accrued charges in [Cloud Manager billing](https://techdocs.akamai.com/cloud-computing/docs/understanding-how-billing-works). Account balances were not accessed. No additional paid services were provisioned.

**Scope** · One public HTTPS URL for isolated synthetic review and the authorized sandbox evaluator. The existing private demo and standalone evaluator are also available. Inference defaults to disabled. See [contracts](API_CONTRACT.md) and [local measurements](PROGRESS.md).

## Final release checks

[Local verification at bd31ccf](PROGRESS.md#final-local-release-verification) used the review overlay without the old local demo-route override. Verify both public schemas with Alembic and check `relay_frontend_demo` separately in the reviewer database. Public tables alone can be empty while the reviewer schema holds active conversations. Compare restored records before reopening admission, since normal expiry can remove old sessions.

When upgrading from 0005, the new evaluator meter cannot account for earlier external usage. Keep both inference flags off and all three ceilings at zero. Preserve existing reservations on upgrades from newer revisions. Reconcile historical approvals, the current ledger, provider billing and available quota separately before any new authorization. See the [release evidence](EVALUATION.md#release-verification-at-bd31ccf).

Back up both databases and run both migration services to head (`0009_workflow_decision`) before starting the APIs. For historical upgrades through `0008_operator_reply`, the additive table links a sent operator message to its chat turn and timestamp. Reviewer schemas create this table during startup. Downgrade refuses to discard existing reply attribution. For incompatible revisions, follow the isolated recovery procedure and reconcile subsequent writes.

The default evaluator has external inference disabled. The [offline replay](EVALUATION.md#final-official-replay-and-cost) measures this configuration with a simulated carrier. Enabling provider-assisted evaluation requires separate authorization and the dedicated gates below. For local acceptance, run the review smoke against a dual-database review instance. Confirm 20 synthetic cases, timed resolutions and rejection of malformed evaluator requests. The 8081 visual reviewer uses demo-only routing. Verify the public certificate, evaluator routing, and physical voice controls during a separately approved release.

## Prepare a release

Use a dedicated Linux host with Docker Engine and Compose 2.24.4+ (TLS uses `!override`). For one small review instance, start with **2 vCPU, 2 GiB RAM and 20 GiB SSD** using prebuilt images. Allow **4 GiB RAM** for on-host builds, plus space for retained images, WAL, growing data and backups. These are planning estimates. Monitor free disk, memory, CPU, HTTP errors and readiness. This stack has one host and no automatic failover.

Use a clean checkout of a reviewed commit. Run commands from its root in a POSIX shell with no inherited `RELAY_*` or `COMPOSE_*` overrides. Compose shell variables take precedence over the private file. Reserve a separate project name, env file, port, credentials and volume for each instance. Never combine mode overlays. Keep development `compose.yaml` separate.

1. Create a private directory outside the checkout with mode 0700 and an env file with mode 0600. Use the blank fields in [the example](../.env.example) as a guide. Use a password manager to generate **independent** random values of at least 32 bytes encoded as URL-safe text. Avoid shell history, shared terminals and recorded sessions.
2. Set `RELAY_POSTGRES_ADMIN_PASSWORD` and `RELAY_DB_PASSWORD`. The bootstrap script creates the non-superuser database owner `relay_app` once per empty volume. Only the database receives the admin password. Changing the file alone cannot rotate initialized database passwords. During maintenance use interactive `psql` as the local administrator and `\password relay_app` or `\password postgres`, update the secret store, then recreate affected containers.
3. Use `mode=review` for the submitted URL. Set independent `RELAY_EVAL_POSTGRES_ADMIN_PASSWORD` and `RELAY_EVAL_DB_PASSWORD` in addition to the demo database credentials. Review mode requires no user-facing credentials in the environment. Private `mode=demo` still needs `RELAY_FRONTEND_VIEWER_TOKEN` and accepts a separate optional `RELAY_FRONTEND_OPERATOR_TOKEN`. Set `RELAY_HTTP_PORT` if 8080 is occupied. Never put secrets in Vite variables, build arguments or URLs. Docker administrators can inspect runtime environments. Restrict daemon access and avoid printing Compose config, inspect output or environment dumps.

```sh
envfile=/secure/relay/review.env
mode=review
project=relay-review
dc() {
  docker compose --env-file "$envfile" -p "$project" \
    -f compose.production.yaml -f "compose.$mode.yaml" "$@"
}
dc config --quiet
dc build
dc up -d --no-build --wait --wait-timeout 120
dc ps -a
dc exec -T api alembic current
dc exec -T api alembic check
dc exec -T evaluator-api alembic check
python deploy/smoke.py "$mode" "$envfile"
```

Use Python 3.12 with the README host dependencies for the smoke script. It reads the private file and calls loopback. Review serves the SPA at `http://127.0.0.1:8080/`. Both one-shot migrations must exit 0 before their APIs start. Check `dc logs --tail 40 migrate evaluator-migrate` privately if they fail and keep traffic closed. Only Nginx publishes a socket. The browser can fetch Google Fonts under the existing design, with local font fallbacks. For a single mode, omit commands for services absent from that overlay.

Build inputs use image digests, `npm ci` and exact Linux Python versions in `requirements.lock`. Refresh pins alongside dependency changes, review Docker contexts and rerun tests and smoke checks. Record the release commit, image IDs, schema revision, config versions and backup location privately. Retain the previous images and matching proxy files for rollback.

## HTTPS and reviewer access

For standalone TLS, supply a protected directory containing only `fullchain.pem` and `privkey.pem` readable by container UID 101. Set `RELAY_TLS_DIR` to the absolute directory path in the private file. The TLS overlay replaces the HTTP port with loopback 8443. To serve an approved private network, set `RELAY_TLS_BIND` to its specific interface and `RELAY_TLS_PORT` to the intended port. Restrict ingress to reviewers and use a trusted certificate matching the hostname. No public HTTP listener is required.

```sh
tls() { dc -f compose.tls.yaml "$@"; }
tls config --quiet
tls up -d --no-build --wait --wait-timeout 120
tls exec -T web nginx -t
```

Use `tls` in place of `dc` for subsequent operations on that instance. Check the real HTTPS hostname and certificate chain before sharing access. For a loopback test certificate with an IP SAN, use `python deploy/smoke.py "$mode" "$envfile" --ca /path/to/test-ca.pem`. After external certificate renewal validate with `nginx -t` then run `tls exec -T web nginx -s reload`. Alternatively terminate HTTPS at an existing trusted host proxy forwarding to the loopback HTTP listener. Disable request logging there and keep the same origin.

Submit the single HTTPS URL after checking the certificate and both paths below. Reviewers choose **Explore platform** and get 20 isolated synthetic cases. The browser uses a host-only Secure HttpOnly reviewer cookie with Strict SameSite and a server-validated selector. Case chat tokens stay in memory. Preserve same-origin headers through both proxies. Session creation is capped globally at 10 starts per rolling minute and 60 retained sessions. Each session permits 90 successful mutations and expires after 45 minutes. The application purges expired sessions and their scoped data at startup, once per minute and on admission. In-flight session locks defer cleanup until a safe pass. Apply ingress traffic controls appropriate to a public host. The global creation limit can temporarily reject valid visitors during bursts. Retire the stack after review. See [reviewer onboarding](FRONTEND_HANDOFF.md#reviewer-onboarding).

For private token-based demo mode, share the least-privileged credential through an approved channel. Rotate static tokens by changing the env file and recreating the API.

## Evaluator and provider gates

In review mode, `/api/frontend/*` reaches the synthetic API with evaluator routes disabled and no egress. The two evaluator POST paths route to `evaluator-api` over a dedicated proxy network. Nginx discards the browser Authorization and Cookie headers for those paths. The evaluator uses its own network, database, volume and credentials. It receives the submitted sandbox credential in the existing opening envelope. Both backends use the same application image build inputs. The smoke checks routing with locally rejected envelopes and an unbound conversation ID. A release can verify these without issuing sandbox requests. Probe the evaluator readiness separately with `dc exec -T evaluator-api alembic check` as part of the release.

For a separate instance set `mode=evaluator`, `project=relay-evaluator` and `envfile=/secure/relay/evaluator.env`, then use the release sequence above with another port. The evaluator overlay enables `RELAY_EVAL_ENABLED`, hides the SPA and frontend API, and grants API egress. Permit HTTPS to [the official host](https://d2fx6o52qv8n2b.cloudfront.net/) and restrict inbound access to authorized evaluators. Use TLS beyond loopback. The proxy serves health and the two [POST contracts](API_CONTRACT.md). Demo returns 404 for both. The smoke script sends empty objects and expects 422 in evaluator mode, so release checks need no tenant.

Each opening must supply its own authorized key and current tenant AWB. Valid submissions can write sandbox state. The evaluator never falls back to the operator's key. Keep one worker because session bindings and per-key request budgets are process-local. Bindings expire after an hour. Drain sessions before restart. Reopening requires the tenant credential and eligible shipment. Inspect unresolved ledger entries with the same tenant before resuming any pending operation.

For local polling, put the authorized operator key in `RELAY_TMS_API_KEY` in the ignored development env. Use a separately migrated host database. Run `python -m relay_ndr.services.poll_tms --pages 2` for a bounded check. Omitting the limit traverses all open pages. Only one process should use a given key at a time. Allow a minute between independent runs with the same key to avoid overlapping rolling windows. Reuse a tenant and poll from page one to capture changes.

Review sessions use the deterministic classifier. Only the standalone evaluator API or the review project's evaluator-api receives the dedicated inference settings. Keep the defaults until inference has explicit authorization. In the ignored release environment, map the approved credential to `RELAY_EVAL_GROQ_API_KEY`, set `RELAY_EVAL_GROQ_ENABLED=true` and supply `RELAY_EVAL_GROQ_MAX_STARTS` from 1 through 100. This is a lifetime cumulative ceiling for this evaluator database. Approval for N additional starts means setting the ceiling to current starts plus N, subject to the upper bound. Restarts retain counts. Restore from a backup with inference disabled and reconcile usage before re-enabling. The gate reads process environment only.

Inspect aggregate counters with `dc exec -T evaluator-api python -m relay_ndr.services.evaluator_agent` (service `api` for the standalone evaluator). A missing key or zero ceiling with the gate enabled fails startup. Spacing is at least 16 seconds via `RELAY_EVAL_GROQ_SPACING_SECONDS`. Unsuccessful or interrupted attempts impose a minimum 60-second cooldown from reservation. Admission failures take the existing clarification or handoff path. See [evaluation](EVALUATION.md).

### Optional evaluator failover

Leave `RELAY_EVAL_OPENROUTER_ENABLED=false` and its ceiling at zero unless both routes have separate approval. In the evaluator environment only, set a distinct `RELAY_EVAL_OPENROUTER_API_KEY`, a positive `RELAY_EVAL_OPENROUTER_MAX_STARTS` (1–100 cumulative) and enable the flag alongside Groq. Use the per-provider counters when adjusting either ceiling. Set `RELAY_EVAL_MAX_TOTAL_STARTS` to the authorized cumulative database-wide ceiling (0–200, zero blocks both). An empty value uses the sum of enabled provider ceilings. Every reservation, including unknown or failed attempts, counts toward both limits. For a smaller overall authorization always configure that lower ceiling. Start counts bound requests. Dollar estimates depend on actual usage and rates. The release gate reads process variables, while the evaluation CLI uses separate credentials. Never copy keys into the example file. Restrict provider egress to `api.groq.com` and, if enabled, `openrouter.ai`.

Groq quota, transport timeout, transient upstream failure, provider-only exhaustion or cooldown can admit one separately budgeted OpenRouter attempt. Global exhaustion, unavailable accounting, invalid responses and permanent failures block fallback. A blocked primary whose last outcome is permanent, pending or unknown also blocks fallback. OpenRouter has independent spacing (`RELAY_EVAL_OPENROUTER_SPACING_SECONDS`, minimum 16), cooldowns and budget. A failed start imposes at least 60 seconds on that provider. Longer Retry-After values persist across restarts. Disable fallback if the approved [route or prices](EVALUATION.md) change. Migration 0007 preserves prior reservations as Groq. Downgrade refuses to discard the provider field when fallback records exist. Keep accounting intact and use the pre-upgrade backup with inference disabled if rollback requires the older schema.

### Private single-tenant automation

For automation and the evaluator, set the optional process variable `RELAY_BRAND_POLICIES` as a JSON array in the private Compose env file. For example,

```dotenv
RELAY_BRAND_POLICIES='[{"brand":"North","tone":"formal","languages":["hi"],"actions":["reattempt"]},{"brand":"South","tone":"warm","languages":["ta","en"],"actions":["prepaid"]}]'
```

Use exact TMS brand names and client-approved settings. Duplicate brands, unsupported values and empty language lists fail startup. The first language is the fallback. Unmatched brands keep the warm four-language pilot policy and all four actions subject to domain checks. Changes apply on restart to new conversations. Existing snapshots and synthetic reviewer policies persist.

Use `compose.production.yaml` plus `compose.automation.yaml` in a separate project with its own database and a private loopback port. Supply an operations-only `RELAY_AUTOMATION_TMS_KEY`, an independent operator bearer and `RELAY_FRONTEND_SOURCE` equal to the existing Dellivery source alias (dellivery- followed by the lowercase SHA-256 hex digest of that credential). The overlay enables polling, eligibility checks, chat history, reminder and handoff processing immediately. Start only against an authorized tenant. `RELAY_AUTOMATION_WRITES` defaults to false. Enabling it dispatches existing eligible confirmed commands as well as new ones. Review pending work before enabling. Use one API process per tenant and avoid competing pollers. The rolling rate window is process-local. Wait out the previous 60-second window on restart when required. The sample and evaluator projects exclude this operations key.

### Bounded unattended verification

Require explicit approval covering a single existing synthetic sandbox tenant and two persistent changes. Use a fresh migrated database whose name starts with `relay_smoke_`, a dedicated process with `RELAY_AUTOMATION_TMS_KEY` supplied through the environment, and no concurrent workers. After approval, set `RELAY_AUTOMATION_ENABLED=false` and `RELAY_AUTOMATION_WRITES=true` in that process only and run `python -m deploy.automation_smoke --approved-sandbox-writes` once.

The runner reads one open page, considers at most four candidates and requires three distinct eligible shipments and contacts. It advances the service clock for one reminder and handoff, retries a confirmation with the same ID, checks STOP silence, then allows one opt-out and one reattempt on different shipments. Every attempt counts toward the 24-request ceiling. The shared client retries transient GET failures up to four total attempts with exponential backoff and jitter, subject to Retry-After and its deadlines. A terminal GET failure stops the run. Each permitted POST is consumed before dispatch. An ambiguous write goes to ledger read-back. Success requires both verified outcomes. Keep the database for reconciliation on any interruption. A fresh run requires fresh approval. This check uses no LLM or customer channel.

## Health, backups and recovery

The smoke script polls GET readiness for up to 11 responses while the proxy refreshes API addresses. It retries only 502, 503 and 504. Keep ingress closed until all checks pass. Probe `/health/live` for process health and `/health/ready` for database connectivity through the proxy. Check a real authenticated read after each release. Docker restarts exited long-running containers. An unhealthy status alone needs operator attention. Check database capacity and connectivity before restarting anything. Use `dc down` to stop without deleting the volume. Never use `down -v` for retained data.

Take a database dump before upgrades and on a schedule appropriate to the data loss budget. In review mode repeat the database steps for `evaluator-db` with a separate filename. Use the matching service at restore and start both databases before starting the APIs. Restrict and encrypt storage, keep a separate off-host copy, verify checksums and practice restoring. Dumps include transcripts and token digests. Use a new filename each time and retain matching secrets and release metadata separately.

```sh
umask 077
backup=/secure/relay/backups/relay-$(date -u +%Y%m%dT%H%M%SZ).dump
dc exec -T db pg_dump -Fc -U relay_app -d relay_ndr -f /tmp/release.dump &&
dc cp db:/tmp/release.dump "$backup" &&
dc exec -T db rm -f /tmp/release.dump &&
sha256sum "$backup" > "$backup.sha256"
```

For restoration choose a **new, empty** project, a separate protected env file and an unused loopback port. Use the matching release and mode. Do not start migrations before restoring. Verify the backup source and checksum first. Stop on any failure.

```sh
project=relay-restore
envfile=/secure/relay/restore.env
sha256sum -c "$backup.sha256" &&
dc up -d --wait db &&
dc cp "$backup" db:/tmp/release.dump &&
dc exec -T db pg_restore --single-transaction --no-owner --no-acl \
  -U relay_app -d relay_ndr /tmp/release.dump &&
dc exec -T db rm -f /tmp/release.dump &&
dc up -d --build --wait --wait-timeout 120 &&
dc exec -T api alembic check &&
python deploy/smoke.py "$mode" "$envfile"
```

Compare case, conversation and ledger counts with the snapshot. Verify customer access and reconcile pending external effects before admitting traffic. A restore can revive old access tokens or suppression state. Revoke stale access and reconcile opt-outs.

For an upgrade, drain traffic, stop web and all API services including evaluator-api in review mode, back up the database, build the new revision and run the startup checks. If the previous revision supports the current schema, stop traffic, restore the previous image/config versions and restart with the same project and volume. For incompatible changes, restore the pre-upgrade backup into an isolated project using the previous revision. Reconcile changes since the backup before switching ingress. Preserve the failed volume for diagnosis. Avoid automatic downgrades and blind replay of queued writes.
