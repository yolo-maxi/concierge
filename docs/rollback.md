# Concierge deployment and rollback

Production moved from Ocean to RepoBox on 2026-11-30 (2026-12-01 UTC).
The owner explicitly authorized this migration. The old full-host registry
cutover blocker was resolved for this move by the documented validated
existing-path operator tool; no full-host registration or access-policy change
was performed.

## Current production

- Host: RepoBox, 204.168.190.248, systemd concierge.service (user fran).
- Runtime: /opt/concierge-runtime/node, Node 24.18.0.
- Application: /home/fran/concierge-deploy/server.bundle.mjs.
- Widget: /home/fran/concierge-deploy/concierge-embed.js.
- Private configuration: /home/fran/concierge-deploy/concierge.env, mode 0600.
- Persistent budget: /home/fran/concierge-deploy/usage.sqlite, mode 0600.
- Origin: 127.0.0.1:3360 only. Direct public connections are rejected.
- Existing public paths remain /concierge/* on repo.box, frontier.repo.box and
  concierge.repo.box. Static content at / is preserved, and /concierge/ is
  stripped before proxying. No generic public model API is exposed.

The deployed application artifacts are the existing b5f217e release; moving
them did not change provider, model, public widget bytes or access policy.
The source's later commits document and guard the migration operation.

## Deployment rules

Build and run the normal test/lint/bundle gates before updating artifacts.
Back up current artifacts privately, transfer only the new artifact files,
preserve ownership and restart the RepoBox concierge.service. Preserve the
environment file and usage.sqlite throughout an ordinary code rollback.
Do not run the legacy Ocean-only deploy-budget.sh against the retired source;
its service is now stopped/disabled and its budget copy is stale.

## Origin migration and rollback

See repobox-migration.md and scripts/migrate-repobox-routes.py. The reviewed
operator copy lives on RepoBox at
/home/fran/repobox-platform-stage/concierge-cutover.py. It defaults to dry-run,
requires the three reviewed /concierge/* paths, validates adapted Caddy
configuration, refuses unrelated changes and concurrent edits, and preserves
rollback copies under /etc/caddy/backups. It refuses a second forward cutover
once the old upstream is gone.

Both hosts keep private rollback records under
/var/lib/vps-migrations/concierge-chatmock-20261130/. Encrypted pre-cutover and
post-cutover recovery archives are on Hostinger under
/var/lib/openbot/vps-backups/concierge-chatmock-migration-20261130/.

If returning traffic to Ocean, stop target writes and first take a consistent
backup of the LATEST RepoBox usage database and copy that state back to Ocean.
Do not reset counters or overwrite current state with the pre-migration file.
Reverse only the three proxy origin dials using the same configuration
comparison/validation safeguards. A historical full Caddyfile backup must not
overwrite unrelated changes made after this migration.

## Verification completed

All three external health/ready endpoints returned 200. Widget bytes matched
the prior deployed artifact. Invalid bodies returned 400, unapproved origins
403, and generic model paths 404. The final stopped source usage snapshot
matched the restarted target logically. A bounded private request through the
same target bundle received a real streamed Venice response and incremented
the retained usage budget by one request; its test conversation notification
was suppressed without changing the production service. No browser/UI change
was made or claimed.
