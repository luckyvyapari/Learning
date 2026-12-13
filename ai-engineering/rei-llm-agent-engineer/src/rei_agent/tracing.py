"""OpenTelemetry tracing setup.

Each request produces one trace. Spans carry the GenAI semantic-convention
attributes (gen_ai.request.model, gen_ai.usage.*) plus our own rei.* fields:
the decision, the validation errors, the cost. That answers "why did the
product produce this result" from the trace alone.

Exporters (REI_TRACE_EXPORTER): jsonl (default, traces/spans.jsonl), console,
otlp (needs the `otlp` extra; Jaeger, Tempo, Langfuse, MLflow all accept OTLP),
none.
"""

from __future__ import annotations

import json
import os
from collections.abc import Sequence
from pathlib import Path

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import (
    ConsoleSpanExporter,
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)

SERVICE_NAME = "rei-invoice-agent"
_configured = False


class JsonlSpanExporter(SpanExporter):
    """Append one JSON line per finished span. Cheap local audit trail; grep by trace_id."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        with self.path.open("a", encoding="utf-8") as fh:
            for span in spans:
                ctx = span.get_span_context()
                if ctx is None or span.start_time is None or span.end_time is None:
                    continue
                fh.write(json.dumps({
                    "trace_id": format(ctx.trace_id, "032x"),
                    "span_id": format(ctx.span_id, "016x"),
                    "parent_id": format(span.parent.span_id, "016x") if span.parent else None,
                    "name": span.name,
                    "duration_ms": round((span.end_time - span.start_time) / 1e6, 1),
                    "status": span.status.status_code.name,
                    "attributes": dict(span.attributes or {}),
                }, ensure_ascii=False) + "\n")
        return SpanExportResult.SUCCESS


def setup_tracing(exporter: SpanExporter | None = None) -> None:
    """Configure the global tracer provider once. Pass an exporter in tests."""
    global _configured
    if _configured:
        return
    provider = TracerProvider(resource=Resource.create({"service.name": SERVICE_NAME}))
    if exporter is None:
        kind = os.getenv("REI_TRACE_EXPORTER", "jsonl")
        if kind == "console":
            exporter = ConsoleSpanExporter()
        elif kind == "otlp":
            from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

            exporter = OTLPSpanExporter()  # reads OTEL_EXPORTER_OTLP_ENDPOINT
        elif kind == "jsonl":
            exporter = JsonlSpanExporter(os.getenv("REI_TRACE_FILE", "traces/spans.jsonl"))
    if exporter is not None:
        provider.add_span_processor(SimpleSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    _configured = True


def get_tracer() -> trace.Tracer:
    return trace.get_tracer(SERVICE_NAME)


def current_trace_id() -> str:
    return format(trace.get_current_span().get_span_context().trace_id, "032x")
