# Private repository access
Status: proposed. Depends on 01-scanner-framework; precedes 02-security-scanners.

## Requirements
Support anonymous public scans and optional fine-grained GitHub PAT for selected private repositories. Provide masked input, permission guidance, access/visibility indicators, explicit private evidence inference consent and deterministic-only mode. Use read-only Contents/Metadata and optional Pull requests/Issues read for relevant endpoints; verify exact permissions and SSO requirements. Never request write access for scanning.

## Design constraints
Trusted acquisition/API component only; no tokens in workers, prompts, URLs, logs, persistent browser storage, durable jobs or databases. Protected POST, transient session/job-bound in-memory handles, bounded lifetime and cleanup. Validate hosts/redirects, do not forward authorization across origins. Session-bound authorization on jobs/events/results, revalidate access before sensitive retrieval, fail closed. Initial private artifacts expire with session; durable private history and shared access require later authenticated design. No private public cards by default. Explicit preview for exports. GitHub issue draft remains user-submitted. No unattended PAT scans.

## Acceptance gate
Public flow unchanged. Authorized private scan produces normal findings and monster when inference consent granted; deterministic-only works without consent. Invalid/expired/revoked/insufficient permissions produce safe actionable errors or partial coverage. Test cross-session access, credential leakage, redirects, cancellation, expiry, restart and artifact cleanup. Verify no token reaches Bedrock or workers. Mock API tests plus explicitly authorized private smoke test; report actual outcomes.

## Delivery
Requirements/design/tasks, threat model, tests, Playwright credential flow, permission documentation and rollback. Stop at acceptance gate.
