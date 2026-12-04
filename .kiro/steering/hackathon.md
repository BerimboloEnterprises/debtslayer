---
inclusion: always
---

# DebtSlayer — Hackathon Context and Status

## Event

DebtSlayer was built for a 55-minute hackathon on **December 3, 2026, 4:00–4:55 PM**. The goal was a complete, demonstrable application with real Amazon Bedrock integration and a distinctive visual experience.

## Delivered (P0)

- Public GitHub repository input.
- Deterministic bounded repository analysis with six findings.
- Amazon Ergo integration with validation, a repair attempt and a labelled fallback.
- Recurring Ergo the Oracle character.
- Summoning ritual driven by real server-sent progress events.
- Monster showcase with three archetypes and final artwork.
- Evidence-backed findings with methods and limitations.
- Quest Journal with copyable issue Markdown and prefilled GitHub issue links.
- Shareable 1080×1350 PNG bestiary card.
- README with setup, a demo script and screenshots.

## Verification performed

- 9 passing pytest tests covering repository input validation (including SSRF-style inputs), quest validation and Guardian selection.
- Playwright runs against `pallets/click`, `sherlock-project/sherlock`, `curl/curl` and `elementalsouls/Claude-BugHunter`: summoning, reveal, quests, issue link, card export and download, console errors and overflow (no console errors or horizontal overflow observed). A 390 px mobile layout was checked for `pallets/click`.
- Live Ergo responses were measured at 6.9–11.8 s for these repositories. These are observations, not guarantees.
- Not verified: behaviour on very large repositories beyond curl, a repository with issues disabled, non-GitHub-Actions CI, and a live Guardian run on a repository with zero concerns. The Guardian path is covered by a unit test and a near-healthy live run (sherlock).

## Not delivered (future enhancements)

Additional archetypes (Revenant, Lich, Golem), audio, native sharing, dependency advisory analysis, containerisation, cloud deployment and replay fixtures.

## Integrity rules

- Never present fixtures or cached data as a live analysis. The app has no fixtures.
- Never fabricate evidence, metrics or successful AWS calls. Telemetry shown is what Bedrock returned.
- Do not make unsupported claims about AWS model capabilities, performance or pricing.
- Do not execute repository code.

## Demo narrative (about 30 seconds)

Ergo welcomes the user → submit `pallets/click` → the summoning shows real discoveries → the monster is revealed → open the evidence → open a prefilled GitHub issue → export the collectible card.

## Instruction ownership

product.md: scope and acceptance. brand.md: identity and canonical copy. visuals.md: artwork and presentation. tech.md: architecture. analysis-integrity.md: facts and security. quest-generation.md: remediation quality. hackathon.md: event context and status. If documents conflict, security, factual integrity and competition compliance come first.
