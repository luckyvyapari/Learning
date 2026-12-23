from typing import Any

import pytest
from pydantic import ValidationError

from agent_builder.agent import AgentSpec, explain, run_agent
from agent_builder.builder import build_agent
from agent_builder.tools import check_digit

GSTIN = "29ABCDE1234F1Z" + check_digit("29ABCDE1234F1Z")
TASK = f"Supplier {GSTIN} sells 100000 at 18 percent to state 29."
SPEC = AgentSpec(name="tax", instructions="x", tools=["gst_tax"])


class Script:
    def __init__(self, *actions: dict[str, Any]) -> None:
        self.actions = list(actions)

    def next_action(self, spec: AgentSpec, task: str, history: list[dict[str, Any]]) -> dict[str, Any]:
        return self.actions.pop(0) if self.actions else {"done": True}


def call(**changes: Any) -> dict[str, Any]:
    args = {"supplier_gstin": GSTIN, "buyer_state_code": "29", "taxable_value": 100000, "rate_percent": 18}
    return {"tool": "gst_tax", "args": args | changes}


def test_same_state_splits_tax() -> None:
    trace = run_agent(SPEC, TASK, Script(call()))
    assert trace.status == "completed"
    assert "CGST 9000.00, SGST 9000.00. Total 118000.00" in trace.result[0]


def test_other_state_uses_igst() -> None:
    trace = run_agent(SPEC, TASK.replace("state 29", "state 27"), Script(call(buyer_state_code="27")))
    assert "IGST 18000.00" in trace.result[0]


def test_invented_number_is_blocked() -> None:
    trace = run_agent(SPEC, TASK, Script(call(taxable_value=999999)))
    assert trace.status == "needs_review"
    assert "not found" in explain(trace)


def test_wrong_buyer_state_is_blocked() -> None:
    task = TASK.replace("state 29", "state 27")
    trace = run_agent(SPEC, task, Script(call(buyer_state_code="29")))
    assert trace.status == "needs_review"


def test_tool_outside_allowlist_is_blocked() -> None:
    trace = run_agent(SPEC, TASK, Script({"tool": "summarize", "args": {}}))
    assert "not allowed" in trace.steps[0]["error"]


def test_bad_gstin_goes_to_review() -> None:
    bad = GSTIN[:-1] + ("0" if GSTIN[-1] != "0" else "1")
    trace = run_agent(SPEC, TASK.replace(GSTIN, bad), Script(call(supplier_gstin=bad)))
    assert trace.status == "needs_review"


def test_builder_picks_tools() -> None:
    assert build_agent("Summary of budget performance").tools == ["performance", "summarize"]


def test_builder_rejects_unknown() -> None:
    with pytest.raises(ValueError):
        build_agent("Book a flight")
    with pytest.raises(ValidationError):
        AgentSpec(name="x", instructions="x", tools=["delete_database"])
