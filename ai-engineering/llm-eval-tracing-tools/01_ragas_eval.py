"""Ragas: score extraction quality with ready-made metrics.

Two kinds of metric, side by side:
  - Deterministic (no LLM): ExactMatch on invoice number, StringPresence of the GSTIN in the text.
  - LLM-as-judge: Faithfulness. A judge model splits our answer into claims and checks each claim
    against the invoice text. 1.0 = every extracted value is supported; < 1.0 = something invented.

Run:  uv run python 01_ragas_eval.py
"""

from __future__ import annotations

import asyncio
import json
import time

import instructor
from openai import AsyncOpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import ExactMatch, Faithfulness, StringPresence

from common import JUDGE_MODEL, OLLAMA_URL, OUTPUTS, as_sentence, predictions

# One event loop for the whole run: the async client must not outlive its loop.
# Ollama speaks the OpenAI API at /v1, so any OpenAI-based tool can use a local judge.
judge = llm_factory(
    JUDGE_MODEL,
    client=AsyncOpenAI(base_url=f"{OLLAMA_URL}/v1", api_key="ollama"),
    mode=instructor.Mode.JSON,
    temperature=0.0,
    max_tokens=2048,
)
faithfulness = Faithfulness(llm=judge)
exact = ExactMatch()
presence = StringPresence()


async def main() -> None:
    rows = predictions()
    results = []
    print(f"\nRagas on {len(rows)} invoices, judge = {JUDGE_MODEL}\n")
    print(f"{'case':<20} {'num exact':>9} {'gstin in text':>13} {'faithful':>9}  judge s")
    for r in rows:
        pred = r["predicted"] or {}
        num = (await exact.ascore(reference=str(r["expected"]["invoice_number"] or ""),
                          response=str(pred.get("invoice_number") or ""))).value
        gst = (await presence.ascore(reference=str(pred.get("vendor_gstin") or "<none>"), response=r["text"])).value
        start = time.perf_counter()
        faith = (await faithfulness.ascore(
            user_input="Extract the supplier GSTIN, invoice number, date, subtotal, taxes and total.",
            response=as_sentence(pred),
            retrieved_contexts=[r["text"]],
        )).value
        secs = time.perf_counter() - start
        results.append({"id": r["id"], "exact_invoice_number": num, "gstin_in_text": gst,
                        "faithfulness": faith})
        print(f"{r['id']:<20} {num:>9.0f} {gst:>13.0f} {faith:>9.2f}  {secs:6.1f}")

    def mean(key: str) -> float:
        return round(sum(x[key] for x in results) / len(results), 3)
    summary = {k: mean(k) for k in ("exact_invoice_number", "gstin_in_text", "faithfulness")}
    print("\nmean:", summary)
    (OUTPUTS / "ragas.json").write_text(json.dumps({"summary": summary, "rows": results}, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
