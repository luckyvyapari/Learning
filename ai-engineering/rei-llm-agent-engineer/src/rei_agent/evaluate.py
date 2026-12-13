"""Release gate: run an extractor over the golden set, score it, write a report, fail on regressions.

  python -m rei_agent.evaluate --mode regex
  python -m rei_agent.evaluate --mode small      # cheapest model only
  python -m rei_agent.evaluate --mode large      # biggest model only
  python -m rei_agent.evaluate --mode cascade    # small first, escalate on failure

Metrics:
  decision_accuracy  accepted / needs_review / rejected matches the label
  false_accept_rate  bad invoices that were accepted or sent to review as valid (must stay 0)
  false_reject_rate  good invoices rejected (costs human time)
  field_accuracy     per field, on invoices that should be accepted
  cost and latency   per document, p50 / p95, escalation rate
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

from .baseline import regex_extract
from .extract import ExtractionResult, default_tiers, extract_invoice
from .llm import LLMClient, default_client
from .schema import KEY_FIELDS, RawInvoice, validate_invoice
from .tracing import setup_tracing

ROOT = Path(__file__).resolve().parents[2]


def load_cases(path: Path, limit: int | None = None) -> list[dict]:
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return cases[:limit] if limit else cases


def field_matches(field: str, got, want) -> bool:
    if want is None:
        return got in (None, "", 0, 0.0)
    if got is None:
        return False
    if isinstance(want, float):
        return abs(float(got) - want) <= 0.01
    return str(got).strip().upper() == str(want).strip().upper()


def pct(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(round(q * (len(ordered) - 1))))]


def run_case(case: dict, mode: str, client: LLMClient | None) -> dict:
    if mode == "regex":
        start = time.perf_counter()
        v = validate_invoice(regex_extract(case["text"]), case["text"])
        return {"decision": v.decision, "invoice": v.invoice, "errors": v.errors, "cost": 0.0,
                "latency_ms": (time.perf_counter() - start) * 1000, "escalated": False, "model": "regex",
                "tokens": 0, "reason": ""}
    assert client is not None, "LLM modes need a client"
    tiers = default_tiers()
    tiers = {"small": tiers[:1], "large": tiers[-1:], "cascade": tiers}[mode]
    r: ExtractionResult = extract_invoice(case["text"], client, tiers)
    return {"decision": r.decision, "invoice": r.invoice, "errors": r.errors, "cost": r.cost_usd,
            "latency_ms": r.latency_ms, "escalated": r.escalated, "model": r.final_model,
            "tokens": sum(a.input_tokens + a.output_tokens for a in r.attempts), "reason": r.reason}


def evaluate(cases: list[dict], mode: str, client: LLMClient | None = None, verbose: bool = True) -> dict:
    rows = []
    field_hits: dict[str, list[bool]] = defaultdict(list)
    for i, case in enumerate(cases, 1):
        out = run_case(case, mode, client)
        inv: RawInvoice | None = out["invoice"]
        if case["expected_decision"] != "rejected":
            for f in KEY_FIELDS:
                field_hits[f].append(field_matches(f, getattr(inv, f) if inv else None, case["expected"][f]))
        ok = out["decision"] == case["expected_decision"]
        rows.append({"id": case["id"], "kind": case["kind"], "expected": case["expected_decision"],
                     "got": out["decision"], "ok": ok, "model": out["model"], "escalated": out["escalated"],
                     "cost_usd": out["cost"], "latency_ms": round(out["latency_ms"], 1), "tokens": out["tokens"],
                     "errors": out["errors"], "reason": out["reason"]})
        if verbose:
            mark = "ok " if ok else "BAD"
            print(f"[{i:>3}/{len(cases)}] {mark} {case['id']:<22} want={case['expected_decision']:<12} "
                  f"got={out['decision']:<12} {out['model']:<10} {out['latency_ms']:>7.0f} ms", flush=True)

    bad = [r for r in rows if r["expected"] == "rejected"]
    good = [r for r in rows if r["expected"] != "rejected"]
    by_kind: dict[str, list[bool]] = defaultdict(list)
    for r in rows:
        by_kind[r["kind"]].append(r["ok"])
    latencies = [r["latency_ms"] for r in rows]
    summary = {
        "mode": mode,
        "models": sorted({r["model"] for r in rows}),
        "cases": len(rows),
        "decision_accuracy": round(sum(r["ok"] for r in rows) / len(rows), 3),
        "false_accept_rate": round(sum(r["got"] != "rejected" for r in bad) / len(bad), 3) if bad else 0.0,
        "false_reject_rate": round(sum(r["got"] == "rejected" for r in good) / len(good), 3) if good else 0.0,
        "field_accuracy": {f: round(sum(h) / len(h), 3) for f, h in field_hits.items()},
        "accuracy_by_kind": {k: round(sum(v) / len(v), 2) for k, v in sorted(by_kind.items())},
        "escalation_rate": round(sum(r["escalated"] for r in rows) / len(rows), 3),
        "cost_usd_per_1k_docs": round(1000 * sum(r["cost_usd"] for r in rows) / len(rows), 4),
        "tokens_per_doc": round(statistics.mean(r["tokens"] for r in rows), 1),
        "latency_ms_p50": round(pct(latencies, 0.5), 1),
        "latency_ms_p95": round(pct(latencies, 0.95), 1),
    }
    return {"summary": summary, "rows": rows}


def to_markdown(report: dict) -> str:
    s = report["summary"]
    lines = [f"# Eval report: {s['mode']} ({', '.join(s['models'])})", "",
             "| Metric | Value |", "|---|---|"]
    for key in ("cases", "decision_accuracy", "false_accept_rate", "false_reject_rate", "escalation_rate",
                "cost_usd_per_1k_docs", "tokens_per_doc", "latency_ms_p50", "latency_ms_p95"):
        lines.append(f"| {key} | {s[key]} |")
    lines += ["", "| Field | Accuracy |", "|---|---|"]
    lines += [f"| {f} | {v} |" for f, v in s["field_accuracy"].items()]
    lines += ["", "| Case kind | Decision accuracy |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in s["accuracy_by_kind"].items()]
    failures = [r for r in report["rows"] if not r["ok"]]
    if failures:
        lines += ["", "| Failed case | Expected | Got | Model | First error |", "|---|---|---|---|---|"]
        lines += [f"| {r['id']} | {r['expected']} | {r['got']} | {r['model']} | "
                  f"{(r['errors'] or [''])[0][:90]} |" for r in failures]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["regex", "small", "large", "cascade"], default="cascade")
    ap.add_argument("--data", type=Path, default=ROOT / "data" / "golden.jsonl")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", type=Path, default=ROOT / "reports")
    ap.add_argument("--min-decision-accuracy", type=float, default=0.90)
    ap.add_argument("--max-false-accept", type=float, default=0.0)
    args = ap.parse_args(argv)

    setup_tracing()
    report = evaluate(load_cases(args.data, args.limit), args.mode,
                      None if args.mode == "regex" else default_client())
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"eval-{args.mode}.json").write_text(json.dumps(report, indent=2, default=str))
    (args.out / f"eval-{args.mode}.md").write_text(to_markdown(report))
    s = report["summary"]
    print(json.dumps(s, indent=2))

    failed = []
    if s["decision_accuracy"] < args.min_decision_accuracy:
        failed.append(f"decision_accuracy {s['decision_accuracy']} < {args.min_decision_accuracy}")
    if s["false_accept_rate"] > args.max_false_accept:
        failed.append(f"false_accept_rate {s['false_accept_rate']} > {args.max_false_accept}")
    if failed:
        print("RELEASE BLOCKED: " + "; ".join(failed), file=sys.stderr)
        return 1
    print("Release gate passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
