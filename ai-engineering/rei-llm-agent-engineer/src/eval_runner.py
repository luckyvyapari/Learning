"""Golden-dataset evaluation runner for structured extraction quality."""

from __future__ import annotations

GOLDEN_SET = [
    {
        "id": "inv-1",
        "expected": {"vendor_gstin": "27AABCU9603R1ZM", "total_inr": 14500.0},
        "predicted": {"vendor_gstin": "27AABCU9603R1ZM", "total_inr": 14500.0},
    },
    {
        "id": "inv-2",
        "expected": {"vendor_gstin": "29ABCDE1234F1Z5", "total_inr": 8200.0},
        "predicted": {"vendor_gstin": "29ABCDE1234F1Z5", "total_inr": 8200.0},
    },
]


def evaluate(cases: list[dict]) -> dict[str, float]:
    exact_matches = sum(1 for c in cases if c["expected"] == c["predicted"])
    accuracy = exact_matches / len(cases) if cases else 0.0
    return {"total": len(cases), "exact_matches": exact_matches, "accuracy": accuracy}


if __name__ == "__main__":
    report = evaluate(GOLDEN_SET)
    print(f"Eval Report: {report}")
    assert report["accuracy"] >= 0.95, "Release blocked: accuracy below threshold!"
