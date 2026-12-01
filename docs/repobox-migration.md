# RepoBox migration, 2026-11-30

The owner explicitly authorized moving Concierge and ChatMock from Ocean to RepoBox. The existing public Concierge capability paths remain /concierge/* on repo.box, frontier.repo.box and concierge.repo.box, with their static pages and access behavior preserved. This is an existing-route origin migration, not full-host registry registration.

The operator helper scripts/migrate-repobox-routes.py (installed on RepoBox under /home/fran/repobox-platform-stage/concierge-cutover.py) defaults to dry-run. It uses Caddy adaptation to prove that only the three reviewed private origin dials change, requires each proxy to remain scoped to /concierge/*, validates the candidate, checks concurrent edits, backs up the old Caddyfile, reloads atomically and restores on failure. --apply is the authorized cutover. Other hosts, static roots, prefix rewriting and auth/header behavior must compare unchanged.

Preserve the stopped Ocean service, exact deployed bundle/embed/packet files and a SQLite-consistent final usage.sqlite snapshot. On RepoBox use the same Node 24.18.0 runtime, bind 127.0.0.1:3360, keep credentials private, set CONCIERGE_BUDGET_PATH to /home/fran/concierge-deploy/usage.sqlite and permit writes only to the deployment state directory. Preserve the 200-call / 2,000,000-unit budget and all pause/alert state. Never reset the usage database to move an app.

Recovery snapshots for both hosts are encrypted off-server under Hostinger /var/lib/openbot/vps-backups/concierge-chatmock-migration-20261130/. Private deployment rollback artifacts stay under /var/lib/vps-migrations/concierge-chatmock-20261130/ on each host. A rollback after real target traffic must first preserve/copy back the latest target usage state; do not reset counters using the earlier snapshot.

Verify loopback health/ready, three external health/embed routes, malformed-request/origin and generic-model-path denials, provider connectivity, SQLite state continuity, and unchanged unrelated routes. ChatMock remains loopback-only, owned by its dedicated chatmock user; remaining Ocean AI bridges use a temporary private transport to RepoBox until separately migrated. No raw model endpoint is published.

## Completed verification

The final source SQLite snapshot was taken with Ocean Concierge stopped.
Its logical state hash matched the restarted RepoBox database. All three
public health/ready and widget-byte checks passed; origin denial, malformed
requests and generic-model-path rejection remained intact. A real private
Venice stream through the migrated bundle succeeded and was charged to the
retained database; no test Telegram/webhook notification was emitted.

ChatMock 1.40 uses the existing Python 3.11.15 runtime, recreated under
/opt/chatmock/{python,venv}, with dedicated non-login user chatmock and
private writable state at /var/lib/chatmock (directory 0700, auth.json 0600).
chatmock.service is enabled and listens only on 127.0.0.1:8111. Model discovery
and a real completion passed. Ocean's PM2 chatmock-proxy is stopped and that
state is saved. Remaining Ocean AI bridges temporarily use
chatmock-repobox-tunnel.service, a pinned private SSH local forward from Ocean
127.0.0.1:8111 to RepoBox 127.0.0.1:8111. The existing Uni Kitchen reverse path
also passed model discovery. These remaining bridges/tunnels still require
their own migration before Ocean is retired.

Pre-cutover backup: Hostinger pre-cutover.tar.age, 79,502,472 bytes,
SHA-256 27d2fb8fd688efc9ecd28cdac08d5037d43d37d1242c644f9eb468e7bbf9232a.
Post-cutover backup includes current target authentication, a consistent
current usage database, installed unit definitions and the resulting Caddy
configuration. Backup receipts are in the protected migration record.

All 23 existing RepoBox containers remained running, and Kodu health passed.
The old Ocean Concierge unit is stopped/disabled; its artifact/configuration
files remain available for deliberate rollback, with stale usage state clearly
excluded from any blind restoration.
