"""DeepEval: LLM tests that look and run like pytest unit tests.

Three checks per invoice:
  1. FieldAccuracy   custom deterministic metric: share of key fields equal to the label (threshold 0.8)
  2. NoInventedValue GEval: a judge LLM reads the invoice and our output, scores 0-1 against criteria
                     written in plain English (threshold 0.7)
  3. Bad invoices must be rejected: a plain assert, because some checks need no metric at all

Run:  uv run pytest 02_deepeval_test.py -v
      (or: uv run deepeval test run 02_deepeval_test.py  for DeepEval's own report table)

Failures here are real: they are the small model's extraction mistakes, which is what the test is for.
"""

from __future__ import annotations

import json
import os

import pytest

os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "YES")

from deepeval import assert_test  # noqa: E402
from deepeval.metrics import BaseMetric, GEval  # noqa: E402
from deepeval.models import OllamaModel  # noqa: E402
from deepeval.test_case import LLMTestCase, SingleTurnParams  # noqa: E402

from common import JUDGE_MODEL, OLLAMA_URL, field_accuracy, predictions  # noqa: E402

ROWS = predictions()
GOOD = [r for r in ROWS if r["expected_decision"] != "rejected"]
BAD = [r for r in ROWS if r["expected_decision"] == "rejected"]

judge = OllamaModel(model=JUDGE_MODEL, base_url=OLLAMA_URL, temperature=0)


class FieldAccuracy(BaseMetric):
    """Custom metric: no LLM, exact comparison with the labelled fields."""

    def __init__(self, threshold: float = 0.8):
        self.threshold = threshold

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        expected = json.loads(test_case.expected_output or "{}")
        predicted = json.loads(test_case.actual_output or "null")
        self.score = field_accuracy(predicted, expected)
        wrong = [f for f in ("vendor_gstin", "invoice_number", "invoice_date", "subtotal", "total")
                 if field_accuracy({**expected, f: (predicted or {}).get(f)}, expected) < 1]
        self.reason = "all key fields correct" if not wrong else f"wrong or missing: {', '.join(wrong)}"
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return bool(self.success)

    @property
    def __name__(self):  # type: ignore[override]
        return "Field Accuracy"


no_invented_value = GEval(
    name="No invented value",
    criteria=(
        "The actual output is JSON extracted from the invoice in the input. Every non-null value in the "
        "actual output must appear in the invoice (numbers may differ only in commas or currency symbols). "
        "The supplier GSTIN must be the seller's, not the buyer's. Penalise any value that is not printed."
    ),
    evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
    model=judge,
    threshold=0.7,
    async_mode=False,
)


def make_case(row: dict) -> LLMTestCase:
    return LLMTestCase(
        input=row["text"],
        actual_output=json.dumps(row["predicted"]),
        expected_output=json.dumps(row["expected"]),
        name=row["id"],
    )


@pytest.mark.parametrize("row", GOOD, ids=[r["id"] for r in GOOD])
def test_good_invoice_is_extracted_correctly(row):
    assert_test(make_case(row), [FieldAccuracy(threshold=0.8), no_invented_value], run_async=False)


@pytest.mark.parametrize("row", BAD, ids=[r["id"] for r in BAD])
def test_bad_invoice_is_rejected(row):
    assert row["decision"] == "rejected", f"{row['id']} should be rejected, got {row['decision']}"
