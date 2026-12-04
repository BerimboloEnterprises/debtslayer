# DebtSlayer

**Your technical debt has achieved sentience.** Summon it. Understand it. Defeat it.

DebtSlayer analyses a public GitHub repository, summons an RPG monster from the real findings, and hands you evidence-backed remediation quests. Code owns the facts. Amazon Ergo owns the interpretation.

## The four pillars
- **Ergo the Oracle** narrates and interprets, via Amazon Bedrock Converse (`us.amazon.ergo-1.0`).
- **The Monster**: archetype chosen deterministically from findings (Hydra, Necromancer, Guardian), named and given lore by Ergo.
- **The Quest Journal**: up to three quests. Every quest must cite verified finding IDs, or it is rejected. Copy issue Markdown or open a prefilled GitHub issue form (nothing is submitted for you).
- **The Bestiary Card**: 1080×1350 PNG rendered client-side from local assets.

## Run locally
Requirements: Python 3.14, Node 26, AWS credentials with Bedrock access to `us.amazon.ergo-1.0` in `us-east-1`.

```bash
python3.14 -m venv .venv && .venv/bin/pip install -r backend/requirements.txt
.venv/bin/uvicorn backend.main:app --port 8000          # terminal 1
cd frontend && npm install && npm run dev               # terminal 2 → http://localhost:5173
```
Optional: copy `.env.example` values into your environment (`GITHUB_TOKEN` raises API rate limits).

Tests: `.venv/bin/python -m pytest backend`

## How it stays honest
- Analysis is a bounded, read-only snapshot: GitHub API plus raw file fetches from two fixed hosts. Repository code is never executed or installed.
- Measured: TODO/FIXME markers, oversized files, test indicators, commit concentration (no names shown), documentation, dependency manifests. Each finding lists its method and limitations.
- Only finding identifiers and short evidence strings go to Ergo, never source code. Its output is validated with Pydantic, with one repair attempt. If Ergo fails, a clearly labelled deterministic fallback is shown.
- The threat level is a playful heuristic, not a quality or security score. Telemetry shown is what Bedrock actually returned.

## Artwork
Generated during the event with Amazon Bedrock Stable Image Control Sketch from Pillow sketches (`scripts/generate_art.py`), saved as static assets in `frontend/public/art`. No runtime image generation.

## Demo script (~30s)
Landing, Ergo greets you → submit `pallets/click` → summoning shows real discoveries → monster reveal → open evidence → create GitHub issue draft → export the card.

Screenshots from the verified run are in `shots/`.
