"""Unit tests for invoice extraction, math verification, and model routing."""

import pytest
from app import extract_invoice_from_text, route_model


def test_extract_valid_indian_invoice():
    text = (
        "Vendor GSTIN: 27AABCU9603R1ZM\n"
        "Invoice No: INV-2026-0042\n"
        "Subtotal: INR 10,000.00\n"
        "GST: INR 1,800.00\n"
        "Total: INR 11,800.00"
    )
    record = extract_invoice_from_text(text)
    assert record.vendor_gstin == "27AABCU9603R1ZM"
    assert record.invoice_number == "INV-2026-0042"
    assert record.total_inr == 11800.00


def test_rejects_arithmetic_mismatch():
    text = "GSTIN: 27AABCU9603R1ZM Invoice No: INV-2 Subtotal: 1000 GST: 180 Total: 1500"
    with pytest.raises(ValueError, match="Arithmetic mismatch"):
        extract_invoice_from_text(text)


def test_rejects_missing_gstin():
    text = "Invoice No: INV-3 Subtotal: 1000 GST: 180 Total: 1180"
    with pytest.raises(ValueError, match="GSTIN"):
        extract_invoice_from_text(text)


def test_model_routing_and_escalation():
    assert route_model("simple") == "llama-3.1-8b-vllm"
    assert route_model("complex") == "llama-3.3-70b-vllm"
    assert route_model("simple", escalated=True) == "llama-3.3-70b-vllm"
