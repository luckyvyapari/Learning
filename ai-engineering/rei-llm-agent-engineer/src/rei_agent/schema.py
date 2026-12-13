"""Invoice schemas and the business rules that decide accept / review / reject.

The LLM only reads numbers off the page. Every rule that decides whether the
invoice is trustworthy (check digit, arithmetic, tax split, rate) runs in code.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

from .gstin import validate_gstin

Decision = Literal["accepted", "needs_review", "rejected"]
STANDARD_GST_RATES = (0.0, 0.25, 3.0, 5.0, 12.0, 18.0, 28.0, 40.0)
AMOUNT_FIELDS = ("subtotal", "cgst", "sgst", "igst", "total")
KEY_FIELDS = ("vendor_gstin", "invoice_number", "invoice_date", *AMOUNT_FIELDS)


class RawInvoice(BaseModel):
    """What the model is asked to return. Permissive: validation happens afterwards."""

    vendor_gstin: str | None = Field(None, description="Supplier/seller GSTIN, 15 characters")
    buyer_gstin: str | None = Field(None, description="Buyer/recipient GSTIN if printed")
    invoice_number: str | None = None
    invoice_date: str | None = Field(None, description="YYYY-MM-DD")
    subtotal: float | None = Field(None, description="Taxable value before GST")
    cgst: float | None = None
    sgst: float | None = None
    igst: float | None = None
    total: float | None = Field(None, description="Grand total including GST")


def llm_schema() -> dict:
    """JSON schema sent to the model. Every key is REQUIRED (value may be null).

    With optional keys, constrained decoding lets the model stop early: phi4 returned only
    3 of 9 keys on buyer-first invoices. Required-but-nullable forces an explicit null.
    """
    schema = RawInvoice.model_json_schema()
    schema["required"] = list(schema["properties"])
    return schema


INVOICE_NUMBER_FORMAT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-/_.]{0,29}$")
DATE_LIKE = re.compile(r"^\d{1,4}[/.\-](\d{1,2}|[A-Za-z]{3})[/.\-]\d{2,4}$")


def grounding_errors(document: str, inv: RawInvoice) -> list[str]:
    """Identifiers must be copied from the page, not invented or taken from a label."""
    errors = []
    flat = re.sub(r"\s+", "", document).upper()
    for key in ("vendor_gstin", "invoice_number"):
        value = getattr(inv, key)
        if value and re.sub(r"\s+", "", value).upper() not in flat:
            errors.append(f"{key} '{value}' does not appear in the document (invented?)")
    if inv.invoice_number and not INVOICE_NUMBER_FORMAT.match(inv.invoice_number):
        errors.append(f"invoice_number '{inv.invoice_number}' looks like a label or text, not an ID")
    if inv.invoice_number and DATE_LIKE.match(inv.invoice_number):
        errors.append(f"invoice_number '{inv.invoice_number}' is a date, not an invoice number")
    return errors


class ValidationResult(BaseModel):
    decision: Decision
    errors: list[str] = []
    warnings: list[str] = []
    invoice: RawInvoice


def parse_amount(value: str | float | int | None) -> float | None:
    """Parse '1,18,000.50', 'Rs. 900', '₹ 5,000' into a float."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = re.sub(r"(?i)\b(?:rs|inr)\b\.?|₹", "", str(value)).replace(",", "")
    cleaned = re.sub(r"[^\d.\-]", "", text)
    return float(cleaned) if cleaned not in ("", ".", "-") else None


def normalise(raw: RawInvoice) -> RawInvoice:
    data = raw.model_dump()
    for key in ("vendor_gstin", "buyer_gstin", "invoice_number"):
        if data[key]:
            data[key] = str(data[key]).strip().upper() if "gstin" in key else str(data[key]).strip()
    for key in AMOUNT_FIELDS:
        amount = parse_amount(data[key])
        data[key] = round(amount, 2) if amount is not None else None
    return RawInvoice(**data)


def validate_invoice(raw: RawInvoice, document: str | None = None) -> ValidationResult:
    inv = normalise(raw)
    errors: list[str] = grounding_errors(document, inv) if document else []
    warnings: list[str] = []

    if not inv.vendor_gstin:
        errors.append("vendor_gstin missing")
    else:
        errors += validate_gstin(inv.vendor_gstin)
    if inv.buyer_gstin and inv.buyer_gstin == inv.vendor_gstin:
        errors.append("vendor_gstin equals buyer_gstin (seller/buyer confusion)")
    if not inv.invoice_number:
        errors.append("invoice_number missing")
    if inv.invoice_date:
        try:
            date.fromisoformat(inv.invoice_date)
        except ValueError:
            errors.append(f"invoice_date '{inv.invoice_date}' is not YYYY-MM-DD")
    else:
        warnings.append("invoice_date missing")

    if inv.subtotal is None or inv.total is None:
        errors.append("subtotal or total missing")
        return ValidationResult(decision="rejected", errors=errors, warnings=warnings, invoice=inv)

    cgst, sgst, igst = inv.cgst or 0.0, inv.sgst or 0.0, inv.igst or 0.0
    tax = cgst + sgst + igst
    if igst and (cgst or sgst):
        errors.append("IGST and CGST/SGST both present: a supply is either inter- or intra-state")
    if abs(cgst - sgst) > 0.01:
        errors.append(f"CGST {cgst} != SGST {sgst}: intra-state tax must split equally")
    if abs(inv.subtotal + tax - inv.total) > 1.0:  # ±1 rupee for round-off lines
        errors.append(f"Arithmetic mismatch: {inv.subtotal} + {round(tax, 2)} != {inv.total}")

    if inv.subtotal > 0:
        rate = round(100 * tax / inv.subtotal, 2)
        if not any(abs(rate - r) <= 0.1 for r in STANDARD_GST_RATES):
            warnings.append(f"Implied GST rate {rate}% is not a standard slab (mixed-rate invoice?)")
    if inv.vendor_gstin and inv.buyer_gstin and not errors:
        same_state = inv.vendor_gstin[:2] == inv.buyer_gstin[:2]
        if same_state and igst:
            warnings.append("IGST charged on an intra-state supply")
        if not same_state and (cgst or sgst):
            warnings.append("CGST/SGST charged on an inter-state supply")

    decision: Decision = "rejected" if errors else ("needs_review" if warnings else "accepted")
    return ValidationResult(decision=decision, errors=errors, warnings=warnings, invoice=inv)
