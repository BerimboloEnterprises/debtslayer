# Real collaboration
Status: proposed

## Scope
Design auth, GitHub App, membership, private repo permissions, assignment and audit.

## Requirements
Preserve existing behavior and evidence integrity. Apply relevant steering, contracts and security constraints. Inspect local implementation and write concrete requirements, design and tasks before coding. Record dependency and migration decisions.

## Acceptance gate
Tenant isolation tests, least privilege, revocation, sanitized sharing; explicit approval before enabling shared private access and durable private history.

## Delivery
Unit and integration tests, relevant Playwright flow, documentation, known limitations, rollback/checkpoint. Report actual test results. Do not start next change without approval.
