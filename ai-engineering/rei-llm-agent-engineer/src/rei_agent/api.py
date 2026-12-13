"""FastAPI service: invoice extraction and the triage agent.

  uvicorn rei_agent.api:app --reload
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .agent import load_spec, run_agent
from .extract import extract_invoice
from .llm import LLMClient, default_client
from .tracing import current_trace_id, get_tracer, setup_tracing

AGENTS_DIR = Path(__file__).resolve().parents[2] / "agents"
_client: LLMClient | None = None


def get_client() -> LLMClient:
    global _client
    if _client is None:
        _client = default_client()
    return _client


def set_client(client: LLMClient) -> None:
    """Swap the LLM backend (tests use a scripted client)."""
    global _client
    _client = client


@asynccontextmanager
async def lifespan(_: FastAPI):
    setup_tracing()
    yield


app = FastAPI(title="REI Invoice Extraction & Agent API", lifespan=lifespan)


class ExtractRequest(BaseModel):
    document_text: str = Field(min_length=10, max_length=50_000)


class Document(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    text: str = Field(min_length=10, max_length=50_000)


class AgentRequest(BaseModel):
    agent: str = Field("invoice_triage", pattern=r"^[a-z_]+$")
    documents: list[Document] = Field(min_length=1, max_length=20)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/extract")
def extract(req: ExtractRequest) -> dict:
    with get_tracer().start_as_current_span("http.extract"):
        trace_id = current_trace_id()
        res = extract_invoice(req.document_text, get_client())
    return {
        "decision": res.decision,
        "reason": res.reason,
        "invoice": res.invoice.model_dump() if res.invoice else None,
        "errors": res.errors,
        "warnings": res.warnings,
        "routing": [{"model": a.model, "decision": a.decision, "latency_ms": a.latency_ms,
                     "cost_usd": round(a.cost_usd, 8)} for a in res.attempts],
        "trace_id": trace_id,
    }


@app.post("/agents/run")
def agents_run(req: AgentRequest) -> dict:
    spec_path = AGENTS_DIR / f"{req.agent}.json"
    if not spec_path.exists():
        raise HTTPException(404, f"no agent named {req.agent}")
    run = run_agent(load_spec(spec_path), {d.id: d.text for d in req.documents}, get_client())
    return {"summary": run.final_message, "approved": run.approved, "review_queue": run.review_queue,
            "unhandled": run.unhandled, "steps": run.steps, "trace_id": run.trace_id}
