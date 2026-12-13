"""Reference FastAPI service: model routing, invoice extraction, math verification, and tracing."""

from __future__ import annotations

import re
import time
import uuid
from dataclasses import asdict, dataclass, field

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, model_validator

GSTIN_PATTERN = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b")
INVOICE_PATTERN = re.compile(r"Invoice\s*(?:No|#|Number)\s*[:\-]?\s*([A-Z0-9\-\/]+)", re.IGNORECASE)
AMOUNT_PATTERN = {
    "subtotal": re.compile(r"\bSubtotal\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d{1,2})?)", re.IGNORECASE),
    "gst": re.compile(r"\b(?:GST|Tax)\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d{1,2})?)", re.IGNORECASE),
    "total": re.compile(r"\bTotal\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d{1,2})?)", re.IGNORECASE),
}

app = FastAPI(title="Enterprise Agent & Document Extraction API")


class ExtractRequest(BaseModel):
    document_text: str = Field(min_length=10)
    complexity: str = Field(default="simple", pattern="^(simple|complex)$")


class InvoiceRecord(BaseModel):
    vendor_gstin: str = Field(pattern=r"^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")
    invoice_number: str = Field(min_length=1)
    subtotal_inr: float = Field(gt=0)
    gst_inr: float = Field(ge=0)
    total_inr: float = Field(gt=0)

    @model_validator(mode="after")
    def verify_invoice_math(self) -> "InvoiceRecord":
        """Never trust LLM/OCR arithmetic blindly: enforce subtotal + gst == total in code."""
        expected_total = round(self.subtotal_inr + self.gst_inr, 2)
        if abs(expected_total - round(self.total_inr, 2)) > 0.01:
            raise ValueError(
                f"Arithmetic mismatch: {self.subtotal_inr} + {self.gst_inr} != {self.total_inr}"
            )
        return self


@dataclass
class TraceSpan:
    trace_id: str
    step: str
    model: str
    latency_ms: float
    status: str
    metadata: dict[str, str] = field(default_factory=dict)


def route_model(complexity: str, escalated: bool = False) -> str:
    """Route simple tasks to a small model; escalate to a larger model on complexity or retry."""
    if escalated or complexity == "complex":
        return "llama-3.3-70b-vllm"
    return "llama-3.1-8b-vllm"


def _parse_amount(text: str, key: str) -> float:
    match = AMOUNT_PATTERN[key].search(text)
    if not match:
        raise ValueError(f"Missing {key} amount in document")
    return float(match.group(1).replace(",", ""))


def extract_invoice_from_text(document_text: str) -> InvoiceRecord:
    """Extract structured invoice fields and enforce Pydantic + arithmetic validation."""
    gstin_match = GSTIN_PATTERN.search(document_text)
    inv_match = INVOICE_PATTERN.search(document_text)
    if not gstin_match:
        raise ValueError("Valid 15-character Indian GSTIN not found")
    if not inv_match:
        raise ValueError("Invoice number not found")

    return InvoiceRecord(
        vendor_gstin=gstin_match.group(0),
        invoice_number=inv_match.group(1),
        subtotal_inr=_parse_amount(document_text, "subtotal"),
        gst_inr=_parse_amount(document_text, "gst"),
        total_inr=_parse_amount(document_text, "total"),
    )


@app.post("/extract-invoice")
async def extract_invoice(req: ExtractRequest) -> dict:
    start = time.perf_counter()
    trace_id = str(uuid.uuid4())
    model = route_model(req.complexity)

    try:
        extracted = extract_invoice_from_text(req.document_text)
        status = "ok"
    except ValueError as exc:
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        span = TraceSpan(
            trace_id=trace_id,
            step="extract_invoice",
            model=model,
            latency_ms=latency_ms,
            status="validation_failed",
            metadata={"error": str(exc)},
        )
        raise HTTPException(status_code=422, detail={"error": str(exc), "trace": asdict(span)})

    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    span = TraceSpan(
        trace_id=trace_id,
        step="extract_invoice",
        model=model,
        latency_ms=latency_ms,
        status=status,
        metadata={"complexity": req.complexity},
    )
    return {"data": extracted.model_dump(), "trace": asdict(span)}
