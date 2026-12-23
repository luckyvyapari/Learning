"""Run the four agents with a local model: python run_demo.py"""

from pathlib import Path

from agent_builder.agent import AgentSpec, explain, run_agent
from agent_builder.llm import OllamaPlanner
from agent_builder.tools import check_digit

GSTIN = "29ABCDE1234F1Z" + check_digit("29ABCDE1234F1Z")
FIGURES = "Sales actual 120000 budget 100000. Travel actual 45000 budget 50000."
TASKS = {
    "indirect-tax": f"Supplier {GSTIN} sells goods worth 100000 at 18 percent to a buyer in state 29.",
    "business-performance": FIGURES,
    "narration": FIGURES,
    "summary": FIGURES,
}

for name, task in TASKS.items():
    spec = AgentSpec.model_validate_json((Path(__file__).parent / "agents" / f"{name}.json").read_text())
    trace = run_agent(spec, task, OllamaPlanner())
    print(explain(trace), f"({trace.seconds}s)\n")
