"""MLflow Tracing: record every step of the invoice-triage agent as a span tree.

The REI agent code is not changed. We wrap two seams:
  - the LLM client's chat() -> a CHAT_MODEL span (model, messages, tokens, latency)
  - each tool's run()       -> a TOOL span (arguments and result)
and put the whole agent run inside one AGENT span. The trace answers "why was invoice X
approved or sent to review?" step by step.

Run:  uv run python 04_mlflow_tracing.py
UI:   uv run mlflow ui --backend-store-uri sqlite:///outputs/mlflow.db   ->  Traces tab
"""

from __future__ import annotations

import os

os.environ.setdefault("MLFLOW_ENABLE_ASYNC_TRACE_LOGGING", "false")

import mlflow  # noqa: E402
from mlflow.entities import SpanType  # noqa: E402

from common import OLLAMA_URL, OUTPUTS, load_cases  # noqa: E402
from rei_agent import agent as rei_agent  # noqa: E402
from rei_agent.extract import Tier  # noqa: E402
from rei_agent.llm import LLMResponse, OllamaClient  # noqa: E402

TRACKING_URI = f"sqlite:///{OUTPUTS / 'mlflow.db'}"
AGENT_MODEL = os.getenv("AGENT_MODEL", "llama3.2")  # must support tool calling in Ollama
SPEC = rei_agent.load_spec(OUTPUTS.parent.parent / "rei-llm-agent-engineer" / "agents" / "invoice_triage.json")


class TracedOllama(OllamaClient):
    def chat(self, model, messages, *, schema=None, tools=None, temperature=0.0) -> LLMResponse:
        with mlflow.start_span(name=f"chat {model}", span_type=SpanType.CHAT_MODEL) as span:
            span.set_inputs({"model": model, "messages": messages, "tools": [t["function"]["name"]
                                                                               for t in tools or []]})
            resp = super().chat(model, messages, schema=schema, tools=tools, temperature=temperature)
            span.set_outputs({"content": resp.content, "tool_calls": resp.tool_calls})
            span.set_attributes({"input_tokens": resp.input_tokens, "output_tokens": resp.output_tokens,
                                 "latency_ms": resp.latency_ms})
            return resp


def trace_tools() -> None:
    for tool in rei_agent.TOOLS.values():
        original = tool.run

        def traced(state, client, args, _original=original, _name=tool.name):
            with mlflow.start_span(name=_name, span_type=SpanType.TOOL) as span:
                span.set_inputs(args)
                out = _original(state, client, args)
                span.set_outputs(out)
                return out

        tool.run = traced


@mlflow.trace(name="invoice_triage", span_type=SpanType.AGENT)
def triage(documents: dict[str, str]) -> dict:
    spec = SPEC.model_copy(update={"model": AGENT_MODEL})
    run = rei_agent.run_agent(spec, documents, TracedOllama(OLLAMA_URL), [Tier(AGENT_MODEL, 0.02, 0.04)])
    mlflow.update_current_trace(tags={"approved": ",".join(run.approved) or "-",
                                      "review": ",".join(r["document_id"] for r in run.review_queue)})
    return {"approved": run.approved, "review_queue": run.review_queue, "summary": run.final_message}


def print_tree(trace) -> None:
    spans = trace.data.spans
    children: dict[str | None, list] = {}
    for s in spans:
        children.setdefault(s.parent_id, []).append(s)

    def walk(parent_id, depth):
        for s in sorted(children.get(parent_id, []), key=lambda x: x.start_time_ns):
            ms = (s.end_time_ns - s.start_time_ns) / 1e6
            print(f"{'  ' * depth}- {s.name} [{s.span_type}] {ms:,.0f} ms")
            walk(s.span_id, depth + 1)

    walk(None, 0)


def main() -> None:
    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment("invoice-agent-traces")
    trace_tools()
    cases = {c["id"]: c for c in load_cases(16)}
    docs = {"INV-A": cases["plain-0"]["text"], "INV-B": cases["bad_math-0"]["text"]}
    result = triage(docs)
    trace = mlflow.get_trace(mlflow.get_last_active_trace_id())
    print("\nResult:", result)
    print(f"\nTrace {trace.info.trace_id} ({len(trace.data.spans)} spans):")
    print_tree(trace)
    print(f"\nOpen: uv run mlflow ui --backend-store-uri {TRACKING_URI}  -> experiment invoice-agent-traces")


if __name__ == "__main__":
    main()
