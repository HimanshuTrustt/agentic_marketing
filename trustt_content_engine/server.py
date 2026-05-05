"""
FastAPI server exposing the content engine over HTTP with SSE streaming.

Endpoints:
- GET  /api/health       — health check
- GET  /api/config       — returns available providers, models, audience options
- POST /api/generate     — kicks off a generation, streams progress via SSE

Run:
  uvicorn server:app --reload --port 8000
"""
from __future__ import annotations
import asyncio
import json
import sys
import threading
from pathlib import Path
from queue import Queue, Empty
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).parent))

from config import load_config
from agents.orchestrator import run as run_orchestrator

app = FastAPI(title="TRUSTT Content Engine API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


PROVIDER_MODELS = {
    "anthropic": [
        {"id": "claude-sonnet-4-6", "label": "Claude Sonnet 4.6 (recommended)"},
        {"id": "claude-opus-4-7", "label": "Claude Opus 4.7"},
        {"id": "claude-haiku-4-5-20251001", "label": "Claude Haiku 4.5 (fastest)"},
    ],
    "openai": [
        {"id": "gpt-4o", "label": "GPT-4o (recommended)"},
        {"id": "gpt-4o-mini", "label": "GPT-4o Mini (fastest)"},
        {"id": "gpt-4.1", "label": "GPT-4.1"},
    ],
}


class GenerateRequest(BaseModel):
    topic: str
    audience: str = "CXO"
    provider: str = "anthropic"
    model: str | None = None
    skip_research: bool = False


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/config")
def get_config_options():
    """Return UI options: providers, models, audiences, plus context status."""
    try:
        cfg = load_config()
        ctx_path = cfg.company_context_path
        ctx_text = ctx_path.read_text(encoding="utf-8") if ctx_path.exists() else ""
        ctx_ready = ctx_path.exists() and "[ADD" not in ctx_text and "[Describe" not in ctx_text
    except Exception:
        ctx_ready = False

    return {
        "providers": [
            {"id": "anthropic", "label": "Anthropic (Claude)", "models": PROVIDER_MODELS["anthropic"]},
            {"id": "openai", "label": "OpenAI (GPT)", "models": PROVIDER_MODELS["openai"]},
        ],
        "audiences": [
            {"id": "CXO", "label": "CXO (CEO/CTO/CDO)"},
            {"id": "CFO", "label": "CFO"},
            {"id": "CTO", "label": "CTO"},
            {"id": "CEO", "label": "CEO"},
        ],
        "company_context_ready": ctx_ready,
    }


def _run_generation_in_thread(req: GenerateRequest, queue: Queue) -> None:
    """Worker thread — runs the orchestrator and pushes progress events to the queue."""
    try:
        config = load_config(provider=req.provider, model=req.model)

        # Validate
        if not config.api_key:
            env = "ANTHROPIC_API_KEY" if req.provider == "anthropic" else "OPENAI_API_KEY"
            queue.put(("error", f"{env} not set in .env"))
            return
        if not config.tavily_api_key:
            queue.put(("error", "TAVILY_API_KEY not set in .env"))
            return

        def progress(msg: str) -> None:
            queue.put(("progress", msg))

        result = run_orchestrator(
            topic=req.topic,
            audience=req.audience,
            config=config,
            skip_research=req.skip_research,
            progress_callback=progress,
        )

        queue.put(("result", {
            "run_id": result.run_id,
            "output_dir": str(result.output_dir),
            "research_brief": result.research_brief,
            "content_plan": result.content_plan,
            "article": result.article,
            "cold_email": result.cold_email,
            "linkedin_post": result.linkedin_post,
        }))
    except Exception as e:
        import traceback
        queue.put(("error", f"{type(e).__name__}: {e}\n\n{traceback.format_exc()}"))
    finally:
        queue.put(("done", None))


async def _sse_stream(req: GenerateRequest) -> AsyncIterator[str]:
    """Convert thread queue events into SSE messages."""
    queue: Queue = Queue()
    worker = threading.Thread(target=_run_generation_in_thread, args=(req, queue), daemon=True)
    worker.start()

    yield _sse_event("start", {"topic": req.topic, "provider": req.provider, "model": req.model or "default"})

    while True:
        try:
            event_type, payload = queue.get(timeout=0.5)
        except Empty:
            # Heartbeat to keep connection alive
            yield ": heartbeat\n\n"
            await asyncio.sleep(0)
            continue

        if event_type == "done":
            yield _sse_event("done", {})
            break
        elif event_type == "result":
            yield _sse_event("result", payload)
        else:
            yield _sse_event(event_type, {"message": payload} if isinstance(payload, str) else payload)

        await asyncio.sleep(0)


def _sse_event(event_type: str, data: dict) -> str:
    return f"event: {event_type}\ndata: {json.dumps(data)}\n\n"


@app.post("/api/generate")
async def generate(req: GenerateRequest):
    """Kick off generation, streaming progress as SSE."""
    if not req.topic.strip():
        raise HTTPException(status_code=400, detail="topic is required")
    if req.provider not in ("anthropic", "openai"):
        raise HTTPException(status_code=400, detail="provider must be 'anthropic' or 'openai'")

    return StreamingResponse(
        _sse_stream(req),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
