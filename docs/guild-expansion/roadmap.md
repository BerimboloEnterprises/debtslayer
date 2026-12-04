# Roadmap

All changes are proposed. Dependencies are sequential by default; parallelize independent adapters only after scanner contracts stabilize. Persistence may move earlier if required for achievements.

- **00-baseline** — Baseline audit: Inspect local source, steering, API types, tests, artwork and branch. Run existing tests and demo; record actual results, gaps, current commit, and migration map. Replace obsolete hackathon instructions.
- **01-scanner-framework** — Scanner foundation: Implement adapter protocol, normalized contracts, job states, bounded commit acquisition, isolated execution and legacy adapter.
- **01a-private-repository-access** — Optional fine-grained PAT, secure acquisition, session-scoped private results, permission-aware metadata and explicit inference consent.
- **02-security-scanners** — Application and dependency security: Integrate Semgrep, Gitleaks and OSV/Trivy adapters with trusted rules, redaction and dedup.
- **03-infrastructure-scanners** — Infrastructure and containers: Integrate Checkov/Trivy, Hadolint and deterministic HCL checks.
- **04-workflow-scanners** — Workflow security: Integrate zizmor and actionlint; detect CI and automation indicators.
- **05-collaboration-metrics** — Collaboration and governance: Implement GitHub pagination, 90-day cohort, human comments/reviews and governance indicators.
- **06-engineering-attributes** — Remaining domains and assessment: Add maintainability, testing, operations, governance adapters; deterministic versioned assessment and coverage.
- **07-expanded-bestiary** — Archetypes and abilities: Implement deterministic archetype policy, new static art and grounded abilities.
- **08-achievement-engine** — Achievements: Implement versioned eligibility, rarity, current vs historical status.
- **09-oracle-verdict** — Final verdict and engineering mode: Add evidence-linked verdict, prioritized findings, professional export and narrative fallback.
- **10-encounter-persistence** — History: Implement local SQLite storage interface, migrations, immutable snapshots and repository identity.
- **11-monster-evolution** — Evolution: Compare compatible snapshots, stable identity, stage transitions, regressions and improvement achievements.
- **12-guild-raids** — Guilds and world bosses: Create local guilds, multi-repo job orchestration, shared rule aggregation, campaign cards.
- **13-quest-tracking** — Quest lifecycle: Link explicit GitHub issue drafts/IDs, track issue status separately from verified resolution.
- **14-shared-guilds** — Real collaboration: Design auth, GitHub App, membership, private repo permissions, assignment and audit.
- **15-aws-deployment** — Cloud and scheduled encounters: Terraform proposal, worker isolation, queues, persistence migration, monitoring, cost caps and schedules.
