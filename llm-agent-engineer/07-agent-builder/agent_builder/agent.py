"""Agent spec, the run loop with guardrails, and the trace."""

import json
import re
import time
import uuid
from decimal import Decimal
from typing import Any, Protocol

from pydantic import BaseModel, Field, field_validator

from .tools import TOOLS


class AgentSpec(BaseModel):
    name: str = Field(min_length=1)
    instructions: str
    tools: list[str] = Field(min_length=1)
    max_steps: int = Field(default=3, ge=1, le=10)

    @field_validator("tools")
    @classmethod
    def known_tools(cls, names: list[str]) -> list[str]:
        unknown = [n for n in names if n not in TOOLS]
        if unknown:
            raise ValueError(f"unknown tools: {unknown}")
        return names


class Planner(Protocol):
    def next_action(self, spec: AgentSpec, task: str, history: list[dict[str, Any]]) -> dict[str, Any]:
        """Return {"tool": name, "args": {...}} or {"done": true}."""


class Trace(BaseModel):
    trace_id: str
    agent: str
    task: str
    status: str = "needs_review"
    result: list[str] = []
    steps: list[dict[str, Any]] = []
    seconds: float = 0


def ungrounded(args: Any, task: str) -> list[str]:
    """Numbers and IDs sent to a tool must appear in the task."""
    seen = {Decimal(n) for n in re.findall(r"\d+(?:\.\d+)?", task.replace(",", ""))}
    missing: list[str] = []

    def walk(key: str, value: Any) -> None:
        if isinstance(value, dict):
            for k, v in value.items():
                walk(k, v)
        elif isinstance(value, list):
            for v in value:
                walk(key, v)
        elif key == "supplier_gstin":
            if str(value).upper() not in task.upper():
                missing.append(f"{key}={value}")
        elif key == "buyer_state_code":  # the digits also occur inside a GSTIN, so require "state NN"
            if not re.search(rf"\bstate(?:\s+code)?\s*:?\s*{re.escape(str(value))}\b", task, re.I):
                missing.append(f"{key}={value}")
        elif key != "label":
            try:
                if Decimal(str(value).replace(",", "")) not in seen:
                    missing.append(f"{key}={value}")
            except ArithmeticError:
                missing.append(f"{key}={value}")

    walk("", args)
    return missing


def run_agent(spec: AgentSpec, task: str, planner: Planner) -> Trace:
    trace = Trace(trace_id=uuid.uuid4().hex, agent=spec.name, task=task)
    start = time.perf_counter()
    done_calls: set[str] = set()
    for number in range(1, spec.max_steps + 1):
        step: dict[str, Any] = {"step": number}
        trace.steps.append(step)
        try:
            action = planner.next_action(spec, task, trace.steps[:-1])
            step["action"] = action
            if action.get("done"):
                trace.status = "completed" if trace.result else "needs_review"
                break
            name, args = action.get("tool"), action.get("args", {})
            if name not in spec.tools:
                raise ValueError(f"tool {name!r} is not allowed for this agent")
            call = json.dumps([name, args], sort_keys=True, default=str)
            if call in done_calls:  # the model repeats itself: stop
                step["note"] = "repeated call ignored"
                trace.status = "completed"
                break
            missing = ungrounded(args, task)
            if missing:
                raise ValueError(f"values not found in the request: {missing}")
            tool = TOOLS[name]
            output = tool.run(tool.args.model_validate(args))
            step["output"] = output
            done_calls.add(call)
            trace.result.append(output)
            trace.status = "completed"
        except Exception as error:  # every failure is recorded and fed back to the planner
            step["error"] = str(error)
            trace.status = "needs_review"
    trace.seconds = round(time.perf_counter() - start, 2)
    return trace


def explain(trace: Trace) -> str:
    lines = [f"Trace {trace.trace_id[:8]} by agent '{trace.agent}'. Status: {trace.status}."]
    for step in trace.steps:
        if "output" in step:
            lines.append(f"Step {step['step']}: used {step['action']['tool']}. {step['output']}")
        elif "error" in step:
            lines.append(f"Step {step['step']}: stopped. Reason: {step['error']}")
    if trace.status != "completed":
        lines.append("A person must review this request.")
    return "\n".join(lines)
