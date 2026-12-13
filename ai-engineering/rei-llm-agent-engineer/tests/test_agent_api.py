"""Agent loop (allowlist, guardrail, safety net) and the HTTP API, with a scripted LLM."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from conftest import DOC_TEXT, GOOD, reply
from rei_agent import api
from rei_agent.agent import AgentSpec, load_spec, run_agent
from rei_agent.extract import Tier
from rei_agent.llm import ScriptedClient

TIERS = [Tier("small", 0.02, 0.04)]
BAD = {**GOOD, "total": 12800.0}


def scripted_agent(plan: list[list[dict]], extraction_by_doc: dict[str, dict]) -> ScriptedClient:
    """Agent model follows `plan` (one list of tool calls per step); extraction calls get per-doc JSON."""
    steps = iter(plan)

    def handler(model, messages, tools):
        if tools is None:  # extraction call
            text = messages[1]["content"]
            doc = next(d for d in extraction_by_doc if d in text)
            return reply(extraction_by_doc[doc])
        calls = next(steps, [])
        return reply("done", tool_calls=calls)

    return ScriptedClient(handler)


def call(name, **args):
    return {"name": name, "arguments": args}


SPEC = AgentSpec(name="t", model="agent", instructions="x",
                 tools=["extract_invoice", "approve_invoice", "route_to_review"], max_steps=6)


def test_agent_approves_good_and_routes_bad():
    client = scripted_agent(
        [[call("extract_invoice", document_id="a"), call("extract_invoice", document_id="b")],
         [call("approve_invoice", document_id="a"), call("route_to_review", document_id="b", reason="math")]],
        {"DOC-A": GOOD, "DOC-B": BAD})
    run = run_agent(SPEC, {"a": f"DOC-A {DOC_TEXT}", "b": f"DOC-B {DOC_TEXT}"}, client, TIERS)
    assert run.approved == ["a"]
    assert run.review_queue == [{"document_id": "b", "reason": "math"}]
    assert run.unhandled == [] and run.final_message == "done"


def test_guardrail_blocks_approving_a_rejected_invoice():
    client = scripted_agent(
        [[call("extract_invoice", document_id="b")], [call("approve_invoice", document_id="b")]],
        {"DOC-B": BAD})
    run = run_agent(SPEC, {"b": f"DOC-B {DOC_TEXT}"}, client, TIERS)
    assert run.approved == []
    assert run.steps[1]["output"]["approved"] is False
    assert run.review_queue == [{"document_id": "b", "reason": "agent did not decide"}]


def test_tool_outside_allowlist_is_refused_and_not_offered():
    client = scripted_agent([[call("verify_gstin", gstin="X")]], {})
    run = run_agent(SPEC, {"a": f"DOC-A {DOC_TEXT}"}, client, TIERS)
    assert "not allowed" in run.steps[0]["output"]["error"]
    offered = {t["function"]["name"] for t in client.calls[0]["tools"]}
    assert offered == set(SPEC.tools)


def test_step_budget_stops_runaway_loop():
    looping = ScriptedClient(lambda m, msgs, tools: reply("", tool_calls=[call("route_to_review",
                                                                               document_id="zz", reason="")]))
    run = run_agent(SPEC, {"a": f"DOC-A {DOC_TEXT}"}, looping, TIERS)
    assert len(run.steps) == SPEC.max_steps and run.final_message.startswith("stopped")
    assert run.unhandled == ["a"]


def test_spec_with_unknown_tool_is_rejected(tmp_path: Path):
    p = tmp_path / "s.json"
    p.write_text(AgentSpec(name="s", model="m", instructions="i", tools=["delete_ledger"]).model_dump_json())
    with pytest.raises(ValueError, match="unknown tools"):
        load_spec(p)


def test_shipped_spec_loads():
    assert load_spec(api.AGENTS_DIR / "invoice_triage.json").name == "invoice_triage"


def test_api_extract_and_agent():
    api.set_client(scripted_agent([[call("extract_invoice", document_id="a")],
                                   [call("approve_invoice", document_id="a")]], {"DOC-A": GOOD, "Invoice": GOOD}))
    with TestClient(api.app) as http:
        assert http.get("/health").json() == {"status": "ok"}
        r = http.post("/extract", json={"document_text": f"Invoice DOC-A {DOC_TEXT}"}).json()
        assert r["decision"] == "accepted" and len(r["trace_id"]) == 32 and r["routing"]
        r = http.post("/agents/run", json={"documents": [{"id": "a", "text": f"DOC-A {DOC_TEXT}"}]}).json()
        assert r["approved"] == ["a"]
        assert http.post("/agents/run", json={"agent": "nope", "documents": [
            {"id": "a", "text": f"DOC-A {DOC_TEXT}"}]}).status_code == 404
