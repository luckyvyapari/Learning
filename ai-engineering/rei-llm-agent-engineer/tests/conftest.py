import json

import pytest
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from rei_agent.llm import LLMResponse, ScriptedClient
from rei_agent.tracing import setup_tracing

EXPORTER = InMemorySpanExporter()
setup_tracing(EXPORTER)

VENDOR = "27AAPFU0939F1ZV"  # real-format GSTIN with a valid check digit

GOOD = {
    "vendor_gstin": VENDOR, "buyer_gstin": None, "invoice_number": "INV-2026-0042",
    "invoice_date": "2026-03-12", "subtotal": 10000.0, "cgst": 900.0, "sgst": 900.0, "igst": None,
    "total": 11800.0,
}

# Text that contains the identifiers in GOOD, so the grounding check passes.
DOC_TEXT = f"Supplier GSTIN: {VENDOR} | Invoice No: INV-2026-0042"


@pytest.fixture(autouse=True)
def clear_spans():
    EXPORTER.clear()
    yield


@pytest.fixture
def spans():
    return EXPORTER


def reply(payload: dict | str, tokens: tuple[int, int] = (300, 80), tool_calls=None) -> LLMResponse:
    content = payload if isinstance(payload, str) else json.dumps(payload)
    return LLMResponse(content=content, model="x", input_tokens=tokens[0], output_tokens=tokens[1],
                       latency_ms=5.0, tool_calls=tool_calls or [])


def per_model(**by_model) -> ScriptedClient:
    """Client whose reply depends on which model is called."""
    return ScriptedClient(lambda model, messages, tools: reply(by_model[model]))
