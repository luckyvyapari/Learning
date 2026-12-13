"""End-to-end against a real Ollama. Run: uv run pytest -m live -s"""

import json
from pathlib import Path

import pytest

from rei_agent.agent import load_spec, run_agent
from rei_agent.extract import default_tiers, extract_invoice
from rei_agent.llm import OllamaClient

pytestmark = pytest.mark.live
ROOT = Path(__file__).resolve().parents[1]
CASES = {c["id"]: c for c in map(json.loads, (ROOT / "data" / "golden.jsonl").read_text().splitlines())}


def test_cascade_reads_a_hindi_invoice():
    case = CASES["hindi_labels-0"]
    r = extract_invoice(case["text"], OllamaClient(), default_tiers())
    print(r.reason, [(a.model, a.decision, a.latency_ms) for a in r.attempts])
    assert r.decision == "accepted"
    assert r.invoice.vendor_gstin == case["expected"]["vendor_gstin"]


def test_triage_agent_end_to_end():
    docs = {"good": CASES["plain-0"]["text"], "bad": CASES["bad_math-0"]["text"]}
    run = run_agent(load_spec(ROOT / "agents" / "invoice_triage.json"), docs, OllamaClient())
    print(json.dumps({"approved": run.approved, "review": run.review_queue, "summary": run.final_message,
                      "tools": [s["tool"] for s in run.steps]}, indent=2))
    assert "bad" not in run.approved  # the guardrail holds no matter what the model says
    assert {r["document_id"] for r in run.review_queue} | set(run.approved) == set(docs)
