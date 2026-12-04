---
inclusion: always
---

# DebtSlayer — Technical Architecture

## Principles

Keep analysis deterministic. Use one runtime model. Validate all AI output. Keep the stack small: no database, no authentication, no queue.

## Stack

- Frontend: React, TypeScript, Vite, CSS, SVG animations and canvas PNG export. Fonts via `@fontsource`.
- Backend: Python 3.14, FastAPI, Pydantic, httpx, boto3.
- Testing: pytest unit tests (`backend/test_core.py`) and Playwright-driven browser verification.
- Local only. The app runs on `localhost`; cloud deployment is not part of this build.

## Request flow

1. `GET /api/summon?repo=…` opens a server-sent event stream. `EventSource` was chosen over WebSockets for simplicity and automatic framing.
2. `backend/github.py` validates input, then reads from `api.github.com` and `raw.githubusercontent.com` only. Fixed hosts prevent SSRF.
3. `backend/analysis.py` emits real `progress` events and produces findings, an archetype and a heuristic threat level.
4. `backend/ergo.py` sends sanitised findings to Amazon Ergo and validates the response.
5. The stream ends with a `result` event, or an `error` event containing a user-safe message.

The contract is defined in `backend/models.py` and mirrored in `frontend/src/types.ts`. Progress events contain stage, status, message and an optional discovery. The overall request has a 120 s timeout.

## Amazon Bedrock

**Oracle (runtime):** Bedrock Converse in `us-east-1` with inference profile `us.amazon.ergo-1.0`. The foundation model identifier is `amazon.ergo-1.0`, and the profile is overridable via `ERGO_MODEL_ID`. Credentials use the standard AWS provider chain and never reach the front end.

Implementation notes:
- The `temperature` parameter is not sent because Ergo does not accept it.
- Responses may contain `reasoningContent` blocks. Only `text` blocks are read; reasoning is not decoded or logged.
- Reasoning tokens count toward `maxTokens`. An initial limit of 3000 truncated responses with `stopReason=max_tokens`, so the limit is 8000. Responses whose `stopReason` is not `end_turn` are rejected.
- One bounded repair attempt follows invalid JSON.
- A single call produces the monster name, subtitle, lore, personality, Oracle lines and quests.
- Telemetry comes from the Bedrock response: model ID, measured latency, output tokens and total tokens, summed over attempts. Input tokens are returned but not displayed because cached tokens make them hard to interpret.

**Artwork (development time only):** Stable Image Control Sketch via `InvokeModel`. See visuals.md. The application has no runtime image-generation dependency.

## Fallback

If Ergo fails, returns invalid JSON or returns no valid quests, the backend returns a labelled fallback monster name and deterministic quests for the flagged findings. The UI shows "fallback mode". Findings are unaffected.

## GitHub issues

Issue Markdown is built by the backend from validated quest content and verified evidence. The "Create GitHub issue" action opens `https://github.com/<owner>/<repo>/issues/new` with encoded title and body in a new tab. No GitHub write permission, OAuth or App is used, and the app never claims that an issue was created. A Markdown copy action is provided and uses a prompt fallback if the clipboard is unavailable.

## Bestiary export

The canvas renderer in `frontend/src/card.ts` draws the card from local assets after waiting for bundled fonts. The PNG is generated client-side and downloaded as `debtslayer-<owner>-<repo>.png`.

## Configuration

Environment variables: `AWS_REGION`, `ERGO_MODEL_ID`, optional `GITHUB_TOKEN` (read-only; raises rate limits). `.env.example` lists them. Secrets are never committed.

## Error handling

Handled with user-safe messages: invalid input, missing or private repository, GitHub rate limits, request timeout, incomplete or invalid model output (fallback) and PNG failure. Stack traces and credentials are not exposed.

## Runtime

Python 3.14.6, Node.js 26.5.0, npm 11.17.0 on macOS ARM64. Containerisation is not implemented.

## Not implemented

Docker image, cloud deployment, caching, persisted results and dependency advisory lookups.
