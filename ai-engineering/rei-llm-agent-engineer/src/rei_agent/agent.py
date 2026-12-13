"""Tool-calling agent built from a declarative spec (the "prompt-to-agent" idea).

A spec (agents/*.json) names the model, the instructions, the step budget and
the tools the agent may call. The runtime enforces the spec: tools outside the
allowlist are never sent to the model, and a call to one is refused.

Guardrail: `approve_invoice` checks the stored extraction decision in code.
The model can ask to approve; it cannot approve an invoice that failed validation.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from .extract import ExtractionResult, Tier, extract_invoice
from .gstin import STATE_CODES, validate_gstin
from .llm import LLMClient
from .schema import STANDARD_GST_RATES
from .tracing import current_trace_id, get_tracer


class AgentSpec(BaseModel):
    name: str
    model: str
    instructions: str
    tools: list[str]
    max_steps: int = Field(8, ge=1, le=20)


@dataclass
class AgentState:
    documents: dict[str, str]
    tiers: list[Tier] | None = None
    extractions: dict[str, ExtractionResult] = field(default_factory=dict)
    approved: list[str] = field(default_factory=list)
    review_queue: list[dict[str, str]] = field(default_factory=list)


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict[str, Any]
    run: Callable[[AgentState, LLMClient, dict[str, Any]], dict[str, Any]]

    def schema(self) -> dict:
        return {"type": "function", "function": {
            "name": self.name, "description": self.description, "parameters": self.parameters}}


def _obj(**props: str) -> dict:
    return {"type": "object", "properties": {k: {"type": v} for k, v in props.items()},
            "required": list(props)}


def _extract(state: AgentState, client: LLMClient, args: dict) -> dict:
    doc_id = str(args.get("document_id", ""))
    if doc_id not in state.documents:
        return {"error": f"unknown document_id {doc_id!r}", "known": list(state.documents)}
    res = extract_invoice(state.documents[doc_id], client, state.tiers)
    state.extractions[doc_id] = res
    return {"document_id": doc_id, "decision": res.decision, "reason": res.reason,
            "errors": res.errors, "warnings": res.warnings,
            "invoice": res.invoice.model_dump() if res.invoice else None}


def _verify_gstin(state: AgentState, client: LLMClient, args: dict) -> dict:
    gstin = str(args.get("gstin", "")).upper()
    problems = validate_gstin(gstin)
    return {"gstin": gstin, "valid": not problems, "problems": problems,
            "state": STATE_CODES.get(gstin[:2])}


def _gst_rate(state: AgentState, client: LLMClient, args: dict) -> dict:
    subtotal, tax = float(args.get("subtotal") or 0), float(args.get("tax") or 0)
    if subtotal <= 0:
        return {"error": "subtotal must be > 0"}
    rate = round(100 * tax / subtotal, 2)
    return {"implied_rate_percent": rate,
            "standard_slab": any(abs(rate - r) <= 0.1 for r in STANDARD_GST_RATES)}


def _approve(state: AgentState, client: LLMClient, args: dict) -> dict:
    doc_id = str(args.get("document_id", ""))
    res = state.extractions.get(doc_id)
    if res is None:
        return {"approved": False, "error": "extract the invoice before approving it"}
    if res.decision != "accepted":
        return {"approved": False, "error": f"cannot approve: decision is {res.decision}",
                "hint": "send it to review with the reason"}
    if doc_id not in state.approved:
        state.approved.append(doc_id)
    return {"approved": True, "document_id": doc_id}


def _review(state: AgentState, client: LLMClient, args: dict) -> dict:
    doc_id, reason = str(args.get("document_id", "")), str(args.get("reason", ""))[:300]
    if doc_id not in state.documents:
        return {"error": f"unknown document_id {doc_id!r}"}
    if not any(r["document_id"] == doc_id for r in state.review_queue):
        state.review_queue.append({"document_id": doc_id, "reason": reason})
    return {"queued_for_review": True, "document_id": doc_id}


TOOLS: dict[str, Tool] = {t.name: t for t in [
    Tool("extract_invoice", "Read one invoice into validated fields. Returns decision accepted, "
         "needs_review or rejected, with errors and warnings.", _obj(document_id="string"), _extract),
    Tool("verify_gstin", "Check a GSTIN's format, state code and check digit.", _obj(gstin="string"), _verify_gstin),
    Tool("check_gst_rate", "Compute the implied GST rate from subtotal and total tax.",
         _obj(subtotal="number", tax="number"), _gst_rate),
    Tool("approve_invoice", "Approve an invoice for payment. Only works if its extraction was accepted.",
         _obj(document_id="string"), _approve),
    Tool("route_to_review", "Send an invoice to the human exception queue with a short reason.",
         _obj(document_id="string", reason="string"), _review),
]}


def load_spec(path: str | Path) -> AgentSpec:
    spec = AgentSpec.model_validate_json(Path(path).read_text())
    unknown = set(spec.tools) - set(TOOLS)
    if unknown:
        raise ValueError(f"spec {spec.name} names unknown tools: {sorted(unknown)}")
    return spec


@dataclass
class AgentRun:
    final_message: str
    steps: list[dict[str, Any]]
    approved: list[str]
    review_queue: list[dict[str, str]]
    unhandled: list[str]
    trace_id: str


def run_agent(spec: AgentSpec, documents: dict[str, str], client: LLMClient,
              tiers: list[Tier] | None = None) -> AgentRun:
    tracer = get_tracer()
    state = AgentState(documents=documents, tiers=tiers)
    allowed = {name: TOOLS[name] for name in spec.tools}
    tool_schemas = [t.schema() for t in allowed.values()]
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": spec.instructions},
        {"role": "user", "content": "Documents to process: " + ", ".join(documents)},
    ]
    steps: list[dict[str, Any]] = []
    final = ""

    with tracer.start_as_current_span(f"agent.{spec.name}") as root:
        root.set_attributes({"gen_ai.agent.name": spec.name, "gen_ai.request.model": spec.model,
                             "rei.documents": list(documents)})
        trace_id = current_trace_id()
        for step in range(spec.max_steps):
            with tracer.start_as_current_span("agent.step") as sspan:
                resp = client.chat(spec.model, messages, tools=tool_schemas)
                sspan.set_attributes({"rei.step": step, "gen_ai.usage.input_tokens": resp.input_tokens,
                                      "gen_ai.usage.output_tokens": resp.output_tokens,
                                      "rei.tool_calls": [c["name"] for c in resp.tool_calls]})
                messages.append({"role": "assistant", "content": resp.content,
                                 "tool_calls": [{"function": c} for c in resp.tool_calls]})
                if not resp.tool_calls:
                    final = resp.content
                    break
                for call in resp.tool_calls:
                    name, args = call["name"], call.get("arguments") or {}
                    if isinstance(args, str):
                        args = json.loads(args or "{}")
                    with tracer.start_as_current_span(f"tool.{name}") as tspan:
                        tspan.set_attribute("rei.tool_args", json.dumps(args))
                        tool = allowed.get(name)
                        output = (tool.run(state, client, args) if tool
                                  else {"error": f"tool {name!r} is not allowed for this agent"})
                        tspan.set_attribute("rei.tool_output", json.dumps(output)[:2000])
                    steps.append({"step": step, "tool": name, "args": args, "output": output})
                    messages.append({"role": "tool", "content": json.dumps(output), "tool_name": name})
        else:
            final = f"stopped: step budget of {spec.max_steps} used up"

        handled = set(state.approved) | {r["document_id"] for r in state.review_queue}
        unhandled = [d for d in documents if d not in handled]
        # Safety net: nothing leaves the agent silently. Unhandled docs go to humans.
        for doc_id in unhandled:
            state.review_queue.append({"document_id": doc_id, "reason": "agent did not decide"})
        root.set_attributes({"rei.approved": state.approved, "rei.unhandled": unhandled,
                             "rei.review_count": len(state.review_queue)})

    return AgentRun(final, steps, state.approved, state.review_queue, unhandled, trace_id)
