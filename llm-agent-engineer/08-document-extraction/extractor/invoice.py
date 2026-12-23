"""Fields from an Indian GST invoice, then checks in code."""

import re
from decimal import Decimal

from pydantic import BaseModel

CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def check_digit(first14: str) -> str:
    total = 0
    for i, ch in enumerate(first14):
        product = CHARSET.index(ch) * (2 if i % 2 else 1)
        total += product // 36 + product % 36
    return CHARSET[(36 - total % 36) % 36]


class Invoice(BaseModel):
    gstins: list[str] = []
    number: str | None = None
    date: str | None = None
    taxable: Decimal | None = None
    cgst: Decimal | None = None
    sgst: Decimal | None = None
    igst: Decimal | None = None
    total: Decimal | None = None
    unread_gstins: int = 0


def amount(label: str, text: str) -> Decimal | None:
    """Last amount on the line that starts with the label. Handles 1,18,000.00."""
    match = re.search(rf"^\s*(?:{label})\b.*?([\d,]+\.\d{{2}})\s*$", text, re.I | re.M)
    return Decimal(match.group(1).replace(",", "")) if match else None


def first(pattern: str, text: str) -> str | None:
    match = re.search(pattern, text, re.I)
    return match.group(1) if match else None


def parse_invoice(text: str) -> Invoice:
    text = re.sub(r"(?<=\d),[ \t]+(?=\d)", ",", text)  # OCR puts spaces inside 18,88,583.00
    gstins = re.findall(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b", text)
    labels = len(re.findall(r"GSTIN\s*:", text, re.I))
    return Invoice(
        gstins=gstins,
        unread_gstins=max(labels - len(gstins), 0),
        number=first(r"(?:invoice|bill)\s*(?:no|number)\s*[.:]*\s*([A-Z0-9][A-Z0-9/\-]+)", text),
        date=first(r"date(?:d)?\s*[.:]*\s*(\d{2}[/-]\d{2}[/-]\d{4})", text),
        taxable=amount("taxable value|assessable value|sub ?total", text),
        cgst=amount("cgst", text), sgst=amount("sgst", text), igst=amount("igst", text),
        total=amount("grand total|total|amount payable", text),
    )


def problems(invoice: Invoice) -> list[str]:
    found = []
    if not invoice.gstins:
        found.append("no GSTIN found")
    for gstin in invoice.gstins:
        if check_digit(gstin[:14]) != gstin[14]:
            found.append(f"GSTIN {gstin} fails the check digit")
    if invoice.unread_gstins:
        found.append(f"{invoice.unread_gstins} GSTIN could not be read")
    if not invoice.number:
        found.append("no invoice number")
    if invoice.taxable is None or invoice.total is None:
        found.append("taxable value or total missing")
        return found
    taxes = [t for t in (invoice.cgst, invoice.sgst, invoice.igst) if t is not None]
    if abs(invoice.taxable + sum(taxes, Decimal(0)) - invoice.total) > 1:
        found.append("taxable value plus tax does not equal total")
    if invoice.cgst != invoice.sgst:
        found.append("CGST and SGST differ")
    if invoice.igst and invoice.cgst:
        found.append("IGST together with CGST/SGST")
    return found
