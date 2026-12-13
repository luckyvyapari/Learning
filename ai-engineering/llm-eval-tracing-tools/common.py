"""Shared helpers: golden cases, cached predictions from the REI extractor, Ollama settings.

Every example scores the SAME predictions, so the tools can be compared fairly.
Predictions are cached in outputs/predictions-<model>.jsonl; delete the file to re-run the extractor.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv

from rei_agent.extract import Tier, extract_invoice
from rei_agent.llm import OllamaClient

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")

GOLDEN = HERE.parent / "rei-llm-agent-engineer" / "data" / "golden.jsonl"
OUTPUTS = HERE / "outputs"
OUTPUTS.mkdir(exist_ok=True)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
EXTRACT_MODEL = os.getenv("EXTRACT_MODEL", "llama3.2")   # the model under test
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "phi4")           # a stronger model that grades it
N_CASES = int(os.getenv("N_CASES", "12"))

# A spread of easy, tricky and deliberately broken invoices.
CASE_IDS = ["plain-0", "plain-3", "table_intra-0", "table_intra-1", "igst_buyer_first-0", "hindi_labels-0",
            "ocr_noise-0", "lakh_words-0", "round_off-0", "mixed_rate-0", "bad_math-0", "bad_checksum-0",
            "unequal_split-0", "missing_number-0", "hindi_labels-1", "igst_buyer_first-1"]


def load_cases(n: int = N_CASES) -> list[dict]:
    by_id = {c["id"]: c for c in map(json.loads, GOLDEN.read_text(encoding="utf-8").splitlines())}
    return [by_id[i] for i in CASE_IDS[:n]]


def predictions(model: str = EXTRACT_MODEL, n: int = N_CASES) -> list[dict]:
    """Run the extractor once per case (single tier = `model`) and cache the results."""
    path = OUTPUTS / f"predictions-{model.replace(':', '_')}.jsonl"
    cached = {}
    if path.exists():
        cached = {r["id"]: r for r in map(json.loads, path.read_text().splitlines())}
    client = OllamaClient(OLLAMA_URL)
    rows = []
    for case in load_cases(n):
        if case["id"] not in cached:
            r = extract_invoice(case["text"], client, [Tier(model, 0.02, 0.04)])
            cached[case["id"]] = {
                "id": case["id"], "kind": case["kind"], "model": model,
                "text": case["text"], "expected": case["expected"], "expected_decision": case["expected_decision"],
                "predicted": r.invoice.model_dump() if r.invoice else None,
                "decision": r.decision, "errors": r.errors,
                "latency_ms": r.latency_ms,
                "tokens": sum(a.input_tokens + a.output_tokens for a in r.attempts),
            }
            print(f"  extracted {case['id']:<20} -> {r.decision}", flush=True)
        rows.append(cached[case["id"]])
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in cached.values()))
    return rows


def as_sentence(pred: dict | None) -> str:
    """Turn extracted fields into plain claims, so a judge can check each one against the invoice."""
    if not pred:
        return "Nothing could be extracted."
    parts = [f"The supplier GSTIN is {pred['vendor_gstin']}." if pred.get("vendor_gstin") else "",
             f"The invoice number is {pred['invoice_number']}." if pred.get("invoice_number") else "",
             f"The invoice date is {pred['invoice_date']}." if pred.get("invoice_date") else "",
             f"The taxable subtotal is {pred['subtotal']}." if pred.get("subtotal") is not None else "",
             f"CGST is {pred['cgst']} and SGST is {pred['sgst']}." if pred.get("cgst") else "",
             f"IGST is {pred['igst']}." if pred.get("igst") else "",
             f"The grand total is {pred['total']}." if pred.get("total") is not None else ""]
    return " ".join(p for p in parts if p)


def field_accuracy(pred: dict | None, expected: dict) -> float:
    """Share of the 5 key fields the extractor got right (numbers within 1 paisa)."""
    fields = ["vendor_gstin", "invoice_number", "invoice_date", "subtotal", "total"]
    if not pred:
        return 0.0
    hits = 0
    for f in fields:
        got, want = pred.get(f), expected.get(f)
        if isinstance(want, float) and got is not None:
            hits += abs(float(got) - want) <= 0.01
        else:
            hits += str(got or "").upper() == str(want or "").upper()
    return hits / len(fields)
