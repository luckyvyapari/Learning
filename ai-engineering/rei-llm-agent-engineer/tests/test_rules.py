"""GSTIN check digit, business rules, and the synthetic data generator."""

import pytest

from conftest import GOOD, VENDOR
from rei_agent.datagen import generate, lakh, words
from rei_agent.gstin import check_digit, make_gstin, validate_gstin
from rei_agent.schema import RawInvoice, llm_schema, parse_amount, validate_invoice


def test_known_valid_gstin_passes():
    assert validate_gstin(VENDOR) == []


def test_check_digit_catches_one_char_ocr_error():
    assert "check digit" in validate_gstin("27AAPFU0939F1ZW")[0]


def test_unknown_state_code():
    gstin = make_gstin("99", "AAPFU0939F")
    assert any("state code" in p for p in validate_gstin(gstin))


def test_make_gstin_round_trips():
    g = make_gstin("29", "ABCDE1234F")
    assert g[-1] == check_digit(g[:14]) and validate_gstin(g) == []


@pytest.mark.parametrize("raw,want", [("1,18,000.50", 118000.5), ("Rs. 900", 900.0), ("₹ 5,000", 5000.0),
                                      (None, None), (42, 42.0)])
def test_parse_amount(raw, want):
    assert parse_amount(raw) == want


def test_good_invoice_accepted():
    assert validate_invoice(RawInvoice(**GOOD)).decision == "accepted"


@pytest.mark.parametrize("change,needle", [
    ({"total": 12800.0}, "Arithmetic mismatch"),
    ({"sgst": 1000.0, "total": 11900.0}, "split equally"),
    ({"igst": 1800.0, "total": 13600.0}, "both present"),
    ({"invoice_number": None}, "invoice_number missing"),
    ({"vendor_gstin": "27AAPFU0939F1ZW"}, "check digit"),
    ({"buyer_gstin": VENDOR}, "seller/buyer"),
    ({"invoice_date": "12/03/2026"}, "YYYY-MM-DD"),
])
def test_rejections(change, needle):
    result = validate_invoice(RawInvoice(**{**GOOD, **change}))
    assert result.decision == "rejected"
    assert any(needle in e for e in result.errors), result.errors


def test_round_off_within_one_rupee_is_fine():
    assert validate_invoice(RawInvoice(**{**GOOD, "total": 11800.4})).decision == "accepted"


def test_non_standard_rate_goes_to_review():
    r = validate_invoice(RawInvoice(**{**GOOD, "cgst": 700.0, "sgst": 700.0, "total": 11400.0}))
    assert r.decision == "needs_review" and "standard slab" in r.warnings[0]


def test_igst_on_intra_state_supply_is_flagged():
    buyer = make_gstin("27", "ZZZPK1234K")
    r = validate_invoice(RawInvoice(**{**GOOD, "buyer_gstin": buyer, "cgst": None, "sgst": None,
                                       "igst": 1800.0}))
    assert r.decision == "needs_review"


def test_lakh_and_words():
    assert lakh(118000.5) == "1,18,000.50"
    assert lakh(12345678) == "1,23,45,678.00"
    assert words(118000) == "One Lakh Eighteen Thousand"


def test_golden_set_labels_agree_with_rules():
    """Every label in the generated golden set must follow from the rules applied to the true values."""
    for case in generate():
        exp = case["expected"]
        decision = validate_invoice(RawInvoice(**exp)).decision
        assert decision == case["expected_decision"], (case["id"], validate_invoice(RawInvoice(**exp)).errors)


def test_llm_schema_requires_every_key():
    schema = llm_schema()
    assert set(schema["required"]) == set(schema["properties"])


def test_invented_invoice_number_is_rejected():
    doc = f"GSTIN {VENDOR} Subtotal 10000 CGST 900 SGST 900 Total 11800"
    r = validate_invoice(RawInvoice(**GOOD), doc)
    assert r.decision == "rejected" and "does not appear" in r.errors[0]


def test_label_copied_as_invoice_number_is_rejected():
    doc = f"GSTIN :{VENDOR}\nl nvoice  No :     Dt 12-Mar-2026"
    r = validate_invoice(RawInvoice(**{**GOOD, "invoice_number": "l nvoice  No :"}), doc)
    assert any("looks like a label" in e for e in r.errors)


def test_grounded_values_pass():
    doc = f"GSTIN: {VENDOR}\nInvoice No: INV-2026-0042"
    assert validate_invoice(RawInvoice(**GOOD), doc).decision == "accepted"


@pytest.mark.parametrize("value", ["17/01/2026", "2026-01-17", "17-Jan-2026", "17.01.2026"])
def test_date_copied_as_invoice_number_is_rejected(value):
    doc = f"GSTIN :{VENDOR}\nl nvoice  No :     Dt {value}"
    r = validate_invoice(RawInvoice(**{**GOOD, "invoice_number": value}), doc)
    assert any("is a date" in e for e in r.errors)


def test_real_invoice_numbers_with_slashes_pass():
    for value in ("GST/2025/0054", "INV-2026-0042", "TI/2026/7"):
        doc = f"GSTIN: {VENDOR} Invoice No: {value}"
        assert validate_invoice(RawInvoice(**{**GOOD, "invoice_number": value}), doc).decision == "accepted"
