"""Minimal reference FastAPI service demonstrating model routing, structured extraction, and tracing."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Enterprise Agent & Document Extraction API")


class ExtractRequest(BaseModel):
    document_text: str = Field(min_length=10)
    complexity: str = Field(default="simple", pattern="^(simple|complex)$")


class InvoiceRecord(BaseModel):
    vendor_gstin: str = Field(min_length=15, max_length=15)
    invoice_number: str = Field(min_length=1)
    total_inr: float = Field(gt=0)


@dataclass
class TraceSpan:
    trace_id: str
    step: str
    model: str
    latency_ms: float
    metadata: dict[str, str] = field(default_factory=dict)


def route_model(complexity: str) -> str:
    """Route simple tasks to a small/cheap model and complex tasks to a larger model."""
    return "llama-3.1-8b-vllm" if complexity == "simple" else "llama-3.3-70b-vllm"


@app.post("/extract-invoice")
async def extract_invoice(req: ExtractRequest) -> dict:
    start = time.perf_counter()
    trace_id = str(uuid.uuid4())
    model = route_model(req.complexity)

    # Simulated structured output validated by Pydantic before returning
    extracted = InvoiceRecord(
        vendor_gstin="27AABCU9603R1ZM",
        invoice_number="INV-2026-0042",
        total_inr=14500.00,
    )
    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    span = TraceSpan(
        trace_id=trace_id,
        step="extract_invoice",
        model=model,
        latency_ms=latency_ms,
        metadata={"complexity": req.complexity},
    )
    return {"data": extracted.model_dump(), "trace": span.__dict__}
