"""Golden-dataset evaluation runner that executes live extraction and checks accuracy."""

from __future__ import annotations

import time
from app import extract_invoice_from_text

GOLDEN_SET = [
    {
        "id": "inv-valid-1",
        "text": "Vendor GSTIN: 27AABCU9603R1ZM\nInvoice No: INV-2026-0042\nSubtotal: INR 10,000.00\nGST: INR 1,800.00\nTotal: INR 11,800.00",
        "should_pass": True,
        "expected": {
            "vendor_gstin": "27AABCU9603R1ZM",
            "invoice_number": "INV-2026-0042",
            "total_inr": 11800.0,
        },
    },
    {
        "id": "inv-valid-2",
        "text": "GSTIN 29ABCDE1234F1Z5 | Invoice #A-901 | Subtotal: Rs. 5000 | Tax: Rs. 900 | Total: Rs. 5900",
        "should_pass": True,
        "expected": {
            "vendor_gstin": "29ABCDE1234F1Z5",
            "invoice_number": "A-901",
            "total_inr": 5900.0,
        },
    },
    {
        "id": "inv-math-mismatch",
        "text": "GSTIN 29ABCDE1234F1Z5 | Invoice #BAD-1 | Subtotal: 5000 | GST: 900 | Total: 7000",
        "should_pass": False,
        "expected": None,
    },
]


def evaluate(cases: list[dict]) -> dict[str, float]:
    passed = 0
    start = time.perf_counter()

    for case in cases:
        try:
            rec = extract_invoice_from_text(case["text"])
            if case["should_pass"]:
                exp = case["expected"]
                if (
                    rec.vendor_gstin == exp["vendor_gstin"]
                    and rec.invoice_number == exp["invoice_number"]
                    and rec.total_inr == exp["total_inr"]
                ):
                    passed += 1
        except ValueError:
            if not case["should_pass"]:
                passed += 1

    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    accuracy = passed / len(cases) if cases else 0.0
    return {"total": len(cases), "passed": passed, "accuracy": accuracy, "latency_ms": latency_ms}


if __name__ == "__main__":
    report = evaluate(GOLDEN_SET)
    print(f"Eval Report: {report}")
    assert report["accuracy"] >= 0.95, "Release blocked: accuracy below threshold!"
