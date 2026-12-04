---
inclusion: always
---

# DebtSlayer — Product

## Mission

DebtSlayer turns real software engineering findings into an RPG experience that is entertaining and useful. A user submits a public GitHub repository. DebtSlayer analyses a bounded snapshot, summons a monster that represents the detected characteristics, and presents evidence-backed remediation quests.

Amazon Ergo powers the Oracle, which interprets deterministic findings and gives the monster and quests their voice.

## Product pillars (all implemented)

1. **Ergo the Oracle** welcomes the user, narrates the summoning, introduces the monster and interprets the findings.
2. **The Monster** is selected deterministically from findings and named by Ergo, with lore, personality and static pixel-art illustration.
3. **The Quest Journal** presents up to three quests per repository. Each cites verified findings, objectives and a measurable victory condition.
4. **The Bestiary Card** is a collectible 1080×1350 PNG rendered in the browser.

## User journey

1. **Enter the dungeon.** Landing screen with Ergo, the canonical headline, a repository input and example repositories. No registration.
2. **Summoning ritual.** Animated ritual driven by real server-sent progress events. Discoveries shown are measured values.
3. **Monster reveal.** Artwork, name, subtitle, archetype, lore, Oracle commentary, engineering attributes, expandable evidence and a heuristic threat level.
4. **Quest Journal.** Priority, flavour text, evidence, objectives, victory condition, copy-as-Markdown and a prefilled GitHub issue link.
5. **Share.** Preview and download the bestiary card.

## Design principles

- Entertainment attracts users; engineering value makes them stay.
- Code owns the facts. AI owns the interpretation.
- Healthy repositories summon a Guardian. Concerns are never manufactured.
- Analysis is bounded and is never presented as a comprehensive audit.

## Implemented archetypes

Hydra (oversized source files), Necromancer (unfinished work and missing test indicators) and Guardian (few detected concerns). Each has final artwork.

## Not implemented (future enhancements)

Revenant, Lich and Golem archetypes; native sharing; audio; dependency vulnerability analysis; replay fixtures.

## Out of scope

Private repositories, user accounts, persistence, automatic code changes, automatic issue submission, vulnerability scanning, runtime image generation, multiplayer and historical tracking.

## Acceptance criteria

A user can submit a public repository, watch the summoning, meet the monster, inspect real evidence, open a prefilled issue draft and download a bestiary card. This flow was verified in a browser against `pallets/click`, `sherlock-project/sherlock`, `curl/curl` and `elementalsouls/Claude-BugHunter`.
