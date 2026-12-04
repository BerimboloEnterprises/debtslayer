---
inclusion: always
---

# Quality and acceptance gates
Preserve the original four pillars: Oracle, monster showcase, Quest Journal with issue drafts, and PNG export. Establish baseline tests before refactoring. Every approved change includes unit, contract and integration tests as appropriate, documentation and rollback strategy. Run existing tests; report actual commands/results and failures. Never claim verification from a plan or screenshot path.
## Engineering tests
Cover scanner parsing, scope, malformed input, timeout, partial/unknown states, deduplication, redaction, isolation, model schema/reference validation, fallback and rate limits. Test migrations, idempotency, cancellation, immutable snapshots, compatible/incompatible evolution, regressions, achievement eligibility and duplicate awards. Test guild partial raids, world boss denominators, authorization and tenant isolation. Fixtures are labelled; real opt-in smoke tests are separate. Never execute scanned repo code in tests.
## Visual tests
Use Playwright to exercise repository input, real progress, reveal, evidence, quests, issue URL/copy, PNG export, error paths, navigation, history, evolution, achievements, raids and verdict as implemented. Test desktop/mobile, keyboard focus, reduced motion, contrast, overflow, console/network errors and loading/empty/partial states. Capture screenshots and inspect actual pixels with vision-capable model or human; a path or DOM snapshot is not visual inspection. Inspect exported cards for cropping, typography and sensitive fields. Iterate until acceptance or explicitly report remaining defects. No hackathon timeboxes.
## Release
Do not merge submitted branch during judging. Use small reversible commits, reviewed migrations and regression checks. No unapproved infrastructure spending or deployment. Document scanner/model versions, limitations and operational risks. Features are shipped only after acceptance; do not advertise planned features as working.

## Private access acceptance
Test anonymous public regression, authorized private acquisition, missing scopes, invalid/expired/revoked tokens, SSO restrictions, cancellation, restart and expiry. Verify cross-session IDOR denial, no credential leakage in logs/traces/errors/queues/worker environment/model payloads, redirect handling, private export defaults and deterministic-only mode. Use mocked tokens and a separately authorized private smoke-test repo; never commit real credentials.
