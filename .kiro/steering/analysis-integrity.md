---
inclusion: always
---

# DebtSlayer — Analysis Integrity

## Fundamental rule

Code owns the facts. AI owns the interpretation. Every measurement comes from deterministic analysis in `backend/analysis.py`. Nothing is fabricated: findings, evidence, paths, line numbers and repository characteristics all come from fetched data.

## Scope of analysis

Analysis covers a bounded snapshot of a public repository.

- File tree from the GitHub Git Trees API, with a recorded truncation flag.
- Up to 70 first-party source files, each ≤ 250 KB, within 6 MB in total. The largest files are read first, then an even spread of the rest.
- Up to 100 recent commits for contributor concentration.
- Up to 6 GitHub Actions workflow files and the root `package.json`.
- Excluded: vendored, generated, build and dependency directories (such as `node_modules`, `vendor`, `dist`, `build`), lockfiles, and minified or generated files.

The result records repository, branch, commit reference, files catalogued, files inspected, bytes read, commits sampled, exclusions and limitations. The UI shows these and states that the analysis is not a comprehensive audit.

## Implemented findings

| ID | Measurement | Concern threshold |
|---|---|---|
| `unfinished-work` | TODO/FIXME lines in sampled files, top files, example locations | ≥ 10 markers |
| `large-files` | Sampled source files over 500 lines, with line counts | Any file over 1000 lines with at least 2 large files, or 4 or more large files |
| `testing` | Test files by path pattern; CI workflows containing a test command | No test files and no CI test commands |
| `commit-concentration` | Share of sampled commits from the top contributor, with sample size | ≥ 85% of at least 30 commits |
| `documentation` | README and recognised documentation files | No `README*` file at the repository root |
| `dependencies` | Manifest files and root `package.json` counts | Never flagged |

Unavailable measurements are reported as unavailable, not zero. Each finding carries a method and a limitations statement.

Known limits:
- Marker counts and line counts cover the sampled files only.
- A missing test indicator does not prove that no tests exist, and no coverage percentage is ever claimed.
- Contributor concentration is not a bus factor. Contributor names are never shown or exported.
- README detection checks the repository root only. A repository with a README only under `docs/` is flagged, and the finding lists the documentation files that do exist.
- Documentation presence says nothing about quality.
- Dependency analysis reports manifest characteristics only. No outdated or vulnerable dependency claims are made.

## Monster classification

`choose_archetype` is deterministic. No concerns yields Guardian. Otherwise a Hydra score (oversized files) is compared with a Necromancer score (unfinished work, plus missing test indicators). A single minor concern, such as documentation or concentration alone, yields a Guardian. Only archetypes with final artwork are used.

## Threat level

A playful heuristic (levels 0–5: Serene to Calamitous) calculated from the concerns above. The UI lists the contributing factors and labels it as not a quality or security score.

## AI validation

- Only finding IDs, categories, measurements, short evidence strings (paths and counts) and limitations are sent to Ergo. Source code is not sent.
- The system prompt treats findings as data and instructs the model to ignore instructions embedded in them.
- Output is validated with Pydantic, with one repair attempt.
- Each quest must reference known finding IDs, and every referenced finding must be a flagged concern. Other quests are dropped.
- Quest evidence is taken from the verified findings, never from model output.
- Healthy repositories receive no invented quests.

## Security

- Input is restricted to validated GitHub `owner/repo` identifiers or URLs. Other hosts are rejected.
- Only two fixed hosts are contacted, redirects are not followed, and response sizes are bounded.
- Repository code is never executed, installed or built.
- Repository content is untrusted and is escaped by React.
- Model output is never executed.
- AWS credentials stay on the backend.

## Transparency

Users can see what was measured, how, what was not measured and why each quest was recommended.
