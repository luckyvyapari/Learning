"""Regex extractor (the project's first version), kept as the baseline the LLM must beat."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from .schema import RawInvoice

GSTIN = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b")
INVOICE = re.compile(r"Invoice\s*(?:No|#|Number)\s*[:\-]?\s*([A-Z0-9][A-Z0-9\-/]*)", re.IGNORECASE)
NUM = r"(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d{1,2})?)"
AMOUNTS = {
    "subtotal": re.compile(rf"\b(?:Subtotal|Taxable Value)\s*[:\-]?\s*{NUM}", re.IGNORECASE),
    "cgst": re.compile(rf"\bCGST[^:\n]*:\s*{NUM}", re.IGNORECASE),
    "sgst": re.compile(rf"\bSGST[^:\n]*:\s*{NUM}", re.IGNORECASE),
    "igst": re.compile(rf"\bIGST[^:\n]*:\s*{NUM}", re.IGNORECASE),
    "total": re.compile(rf"\b(?:Grand\s+)?Total\s*[:\-]?\s*{NUM}", re.IGNORECASE),
}


DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2}|\d{2}[/.]\d{2}[/.]\d{4}|\d{2}-[A-Z][a-z]{2}-\d{4})\b")


def _iso(raw: str) -> str | None:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def regex_extract(text: str) -> RawInvoice:
    gstin = GSTIN.search(text)
    number = INVOICE.search(text)
    when = DATE.search(text)
    values: dict[str, Any] = {}
    for key, pattern in AMOUNTS.items():
        m = pattern.search(text)
        values[key] = float(m.group(1).replace(",", "")) if m else None
    return RawInvoice(
        vendor_gstin=gstin.group(0) if gstin else None,
        invoice_number=number.group(1) if number else None,
        invoice_date=_iso(when.group(1)) if when else None,
        **values,
    )
