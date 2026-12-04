---
inclusion: always
---

# DebtSlayer — Quest Generation

## Objective

Convert verified findings into concrete, useful improvements presented as RPG quests. A quest must be actionable without further questions.

## How quests are produced

Amazon Ergo drafts quests in the same call that creates the monster identity. The backend (`validate_quests` in `backend/ergo.py`) then accepts or rejects each draft.

- Up to three quests. Healthy repositories receive none.
- Only findings flagged as concerns can be the subject of a quest.
- Every referenced finding ID must exist. Quests with unknown IDs, or with IDs of findings that are not concerns, are dropped.
- Displayed evidence is copied from the verified findings, not from model text.
- Steps are limited to three, and each is truncated to 35 words.
- If Ergo is unavailable, deterministic fallback quests are produced for unfinished work, oversized files and missing test indicators. They are shown with the fallback label.

## Quest structure

ID, fantasy title, flavour text, professional objective, finding IDs, evidence, priority (high, medium, low), effort (small, medium, large), up to three steps, a measurable victory condition, an optional snippet, an issue title, issue Markdown and an issue URL.

## Writing requirements

- Titles and flavour are witty. Objectives and steps are concise, professional and specific.
- Steps name what to change and reference real file paths from the evidence where possible.
- Nothing is invented: file paths, line numbers, dependencies, vulnerabilities, coverage or architectural defects.
- Large files and TODO counts are described as indicators, not proof of poor design.

## Issue formatting

The backend builds issue Markdown with Context, Evidence, Proposed actions (checklist), Acceptance criteria, an optional snippet marked as requiring review, and Analysis limitations. Fantasy flavour stays out of the body except for a short provenance line.

## User actions

- **Copy issue Markdown** copies the title and body.
- **Create GitHub issue** opens a prefilled new-issue form for the analysed repository in a new tab. The user reviews and submits. The app never claims that an issue was created, because opening the form does not submit it. If issues are disabled or the user lacks permission, the copy action remains available.

## Quality gate

Before accepting a quest: is it supported by evidence, is the objective specific, are the steps actionable, is the victory condition measurable, and would a senior engineer find it useful?

## Observed results

Verified runs produced evidence-backed quests such as splitting `lib/vtls/openssl.c` in curl and adding a root README for sherlock-project/sherlock, whose README lives only under `docs/`.

## Future enhancements

Detecting repositories with issues disabled before opening the form, and richer suggested snippets.
