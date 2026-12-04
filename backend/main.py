import asyncio
import json
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from . import analysis, ergo, github
from .models import SummonResult

app = FastAPI(title="DebtSlayer")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET"], allow_headers=["*"])


def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/summon")
async def summon(repo: str):
    async def stream():
        try:
            result = None
            async with asyncio.timeout(120):
                async for ev in analysis.analyse(repo):
                    if ev["type"] == "progress":
                        yield sse("progress", {k: ev[k] for k in ("stage", "status", "message", "discovery")})
                    else:
                        result = ev
                yield sse("progress", {"stage": "oracle", "status": "active", "message": "Consulting the Oracle…", "discovery": None})
                monster, quests, tel = await ergo.interpret(result["archetype"], result["findings"], result["scope"])
                src = "Ergo spoke." if monster.source == "ergo" else "Ergo was silent; deterministic fallback in use."
                yield sse("progress", {"stage": "oracle", "status": "done", "message": src,
                                       "discovery": f"{len(quests)} quest{'s' if len(quests) != 1 else ''} validated against findings"})
                yield sse("progress", {"stage": "awaken", "status": "done", "message": f"{monster.name} awakens.", "discovery": None})
                scope = result["scope"]
                full = SummonResult(
                    repository=scope.repository, repository_url=f"https://github.com/{scope.repository}", scope=scope,
                    findings=result["findings"], threat=result["threat"], monster=monster, quests=quests, telemetry=tel,
                    analysed_at=datetime.now(timezone.utc).isoformat(),
                )
                yield sse("result", full.model_dump())
        except github.RepoError as e:
            yield sse("error", {"message": str(e)})
        except TimeoutError:
            yield sse("error", {"message": "The ritual took too long and was sealed. Try a smaller repository."})
        except Exception:  # noqa: BLE001
            yield sse("error", {"message": "The ritual faltered unexpectedly. Please try again."})

    return StreamingResponse(stream(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
