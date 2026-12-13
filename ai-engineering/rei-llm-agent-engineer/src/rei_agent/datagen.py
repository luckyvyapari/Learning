"""Seeded generator for the golden invoice set (data/golden.jsonl).

Real invoices are private, so the set is synthetic, but it reproduces what
breaks extractors on real Indian invoices: lakh grouping (1,18,000), seller and
buyer GSTINs on the same page, CGST/SGST vs IGST, Hindi/Hinglish labels, OCR
noise, round-off lines, mixed-rate invoices, and documents that are wrong on
purpose (bad check digit, bad arithmetic, unequal CGST/SGST, missing number).

Run: python -m rei_agent.datagen  (rewrites data/golden.jsonl; seed is fixed)
"""

from __future__ import annotations

import json
import random
import string
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from .gstin import CHARSET, make_gstin

STATES = ["27", "29", "07", "33", "24", "09", "36", "19"]
VENDORS = ["Shree Ganesh Traders", "Kaveri Office Supplies", "Pune Steel Works", "Annapurna Caterers",
           "Bharat Logistics", "Sai Packaging Industries", "Nilgiri IT Services", "Delhi Paper Mart"]
BUYERS = ["Reliance Retail Ltd", "Acme Fintech Pvt Ltd", "Zenith Hospitals", "Orbit Telecom Pvt Ltd"]
ITEMS = ["A4 Paper Ream", "Corrugated Box", "Laptop Repair", "Steel Rod 12mm", "Annual AMC",
         "Freight Charges", "Office Chairs", "Printer Toner"]
GOOD_TEMPLATES = ["plain", "table_intra", "igst_buyer_first", "lakh_words", "hindi_labels",
                  "ocr_noise", "round_off", "mixed_rate"]
BAD_KINDS = ["bad_checksum", "bad_math", "unequal_split", "missing_number"]


def lakh(amount: float) -> str:
    """Format 118000.5 as 1,18,000.50 (Indian digit grouping)."""
    whole, frac = f"{amount:.2f}".split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups: list[str] = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join(groups + [tail])
    return f"{whole}.{frac}"


def words(n: int) -> str:
    ones = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven",
            "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]

    def two(x: int) -> str:
        return ones[x] if x < 20 else (tens[x // 10] + (" " + ones[x % 10] if x % 10 else ""))

    parts = []
    for div, name in ((10**7, "Crore"), (10**5, "Lakh"), (1000, "Thousand"), (100, "Hundred")):
        if n >= div:
            parts.append(f"{two(n // div) if div != 100 else ones[n // div]} {name}")
            n %= div
    if n:
        parts.append(two(n))
    return " ".join(parts) or "Zero"


@dataclass
class Invoice:
    vendor: str
    buyer: str
    vendor_gstin: str
    buyer_gstin: str
    number: str
    when: date
    items: list[tuple[str, int, float, float]]  # name, qty, rate, gst%
    intra: bool
    round_total: bool = False

    @property
    def subtotal(self) -> float:
        return round(sum(q * r for _, q, r, _ in self.items), 2)

    @property
    def tax(self) -> float:
        return round(sum(q * r * g / 100 for _, q, r, g in self.items), 2)

    def amounts(self) -> dict[str, float | None]:
        tax = self.tax
        half = round(tax / 2, 2)
        exact = round(self.subtotal + (half * 2 if self.intra else tax), 2)
        return {
            "subtotal": self.subtotal,
            "cgst": half if self.intra else None,
            "sgst": half if self.intra else None,
            "igst": None if self.intra else tax,
            "total": float(round(exact)) if self.round_total else exact,
        }


def _pan(rng: random.Random) -> str:
    letters = "".join(rng.choices(string.ascii_uppercase, k=3))
    return f"{letters}{rng.choice('CFP')}{rng.choice(string.ascii_uppercase)}{rng.randint(1000, 9999)}" \
           f"{rng.choice(string.ascii_uppercase)}"


def _invoice(rng: random.Random, intra: bool, mixed: bool = False) -> Invoice:
    v_state = rng.choice(STATES)
    b_state = v_state if intra else rng.choice([s for s in STATES if s != v_state])
    rate = rng.choice([5.0, 12.0, 18.0, 28.0])
    n_items = rng.randint(2, 4) if mixed else rng.randint(1, 3)
    items = []
    for i in range(n_items):
        item_rate = ([5.0, 18.0][i % 2]) if mixed else rate
        items.append((rng.choice(ITEMS), rng.randint(1, 40), round(rng.uniform(150, 25000), 2), item_rate))
    return Invoice(
        vendor=rng.choice(VENDORS), buyer=rng.choice(BUYERS),
        vendor_gstin=make_gstin(v_state, _pan(rng)), buyer_gstin=make_gstin(b_state, _pan(rng)),
        number=rng.choice(["INV", "TI", "GST", "SGT"]) + rng.choice(["-", "/"]) + f"{rng.randint(2025, 2026)}"
        + rng.choice(["-", "/"]) + f"{rng.randint(1, 9999):04d}",
        when=date(2026, 1, 1) + timedelta(days=rng.randint(0, 330)), items=items, intra=intra,
    )


def _date(rng: random.Random, d: date) -> str:
    return rng.choice([d.strftime("%d/%m/%Y"), d.strftime("%d-%b-%Y"), d.isoformat(), d.strftime("%d.%m.%Y")])


def _tax_lines(inv: Invoice, a: dict, money) -> list[str]:
    rates = {g for *_, g in inv.items}
    full = f" @{rates.pop():g}%" if len(rates) == 1 else ""
    half = f" @{float(full[2:-1]) / 2:g}%" if full else ""
    if inv.intra:
        return [f"CGST{half}: {money(a['cgst'])}", f"SGST{half}: {money(a['sgst'])}"]
    return [f"IGST{full}: {money(a['igst'])}"]


def render(rng: random.Random, inv: Invoice, template: str, a: dict, number: str | None) -> str:
    money = (lambda x: f"Rs. {lakh(x)}") if template in ("lakh_words", "table_intra") else (lambda x: f"{x:.2f}")
    when = _date(rng, inv.when)
    num_line = f"Invoice No: {number}" if number else "Invoice No:"
    lines_items = [f"{n:<18} {q:>3} x {r:>10.2f} = {q * r:>12.2f}  (GST {g:g}%)" for n, q, r, g in inv.items]

    if template == "igst_buyer_first":
        return "\n".join([
            "TAX INVOICE", f"Bill To: {inv.buyer}", f"Buyer GSTIN: {inv.buyer_gstin}", "",
            f"From: {inv.vendor}", f"GSTIN: {inv.vendor_gstin}", num_line, f"Date: {when}", "",
            *lines_items, f"Taxable Value: {money(a['subtotal'])}", *_tax_lines(inv, a, money),
            f"Grand Total: {money(a['total'])}",
        ])
    if template == "hindi_labels":
        return "\n".join([
            "कर बीजक / Tax Invoice", f"विक्रेता (Seller): {inv.vendor}", f"विक्रेता GSTIN: {inv.vendor_gstin}",
            f"क्रेता (Buyer): {inv.buyer}  GSTIN: {inv.buyer_gstin}",
            f"बीजक संख्या (Invoice No): {number or ''}", f"दिनांक: {when}",
            f"कर योग्य राशि (Taxable value): {money(a['subtotal'])}", *_tax_lines(inv, a, money),
            f"कुल देय राशि (Total): {money(a['total'])}",
        ])
    if template == "ocr_noise":
        text = "\n".join([
            f"{inv.vendor.upper()}   |  GSTIN :{inv.vendor_gstin}", f"l nvoice  No :  {number or ''}   Dt {when}",
            f"Customer  {inv.buyer}  GSTlN {inv.buyer_gstin}", "-" * 30, *lines_items,
            f"Sub   Total  {money(a['subtotal'])}", *_tax_lines(inv, a, money),
            f"TOTAL  AMOUNT   {money(a['total'])}", "Thank you for your bus iness",
        ])
        return text.replace("Invoice", "lnvoice")
    if template == "round_off":
        exact = round(a["subtotal"] + (a["cgst"] or 0) + (a["sgst"] or 0) + (a["igst"] or 0), 2)
        return "\n".join([
            inv.vendor, f"GSTIN: {inv.vendor_gstin}", num_line, f"Invoice Date: {when}",
            f"Buyer: {inv.buyer} ({inv.buyer_gstin})", *lines_items,
            f"Taxable Amount: {money(a['subtotal'])}", *_tax_lines(inv, a, money),
            f"Round Off: {a['total'] - exact:+.2f}", f"Net Payable: {money(a['total'])}",
        ])
    header = [inv.vendor, f"GSTIN: {inv.vendor_gstin}", num_line, f"Date: {when}",
              f"Billed to: {inv.buyer}, GSTIN {inv.buyer_gstin}"]
    body = lines_items if template != "plain" else []
    footer = [f"Subtotal: {money(a['subtotal'])}", *_tax_lines(inv, a, money), f"Total: {money(a['total'])}"]
    if template == "lakh_words":
        footer.append(f"Amount in words: Rupees {words(int(a['total']))} Only")
    return "\n".join([*header, *body, *footer])


def _case(case_id: str, text: str, inv: Invoice, a: dict, number: str | None, decision: str, kind: str) -> dict:
    return {
        "id": case_id, "kind": kind, "expected_decision": decision, "text": text,
        "expected": {
            "vendor_gstin": inv.vendor_gstin, "invoice_number": number, "invoice_date": inv.when.isoformat(),
            **a,
        },
    }


def generate(seed: int = 42, per_good: int = 5, per_bad: int = 5) -> list[dict]:
    rng = random.Random(seed)
    cases = []
    for template in GOOD_TEMPLATES:
        for i in range(per_good):
            intra = template not in ("igst_buyer_first",) and (template != "plain" or i % 2 == 0)
            inv = _invoice(rng, intra=intra, mixed=template == "mixed_rate")
            inv.round_total = template == "round_off"
            a = inv.amounts()
            decision = "needs_review" if template == "mixed_rate" else "accepted"
            tpl = "table_intra" if template == "mixed_rate" else template
            cases.append(_case(f"{template}-{i}", render(rng, inv, tpl, a, inv.number), inv, a, inv.number,
                               decision, template))
    for kind in BAD_KINDS:
        for i in range(per_bad):
            inv = _invoice(rng, intra=kind == "unequal_split" or i % 2 == 0)
            a = inv.amounts()
            number: str | None = inv.number
            if kind == "bad_checksum":
                wrong = [c for c in CHARSET if c != inv.vendor_gstin[-1]]
                inv.vendor_gstin = inv.vendor_gstin[:-1] + rng.choice(wrong)
            elif kind == "bad_math":
                a["total"] = round((a["total"] or 0) + rng.choice([100, 1000, 900, -500]), 2)
            elif kind == "unequal_split":
                a["sgst"] = round((a["sgst"] or 0) + rng.choice([50, 120, 300]), 2)
                a["total"] = round((a["subtotal"] or 0) + (a["cgst"] or 0) + (a["sgst"] or 0), 2)
            elif kind == "missing_number":
                number = None
            template = rng.choice(["plain", "table_intra", "ocr_noise"])
            cases.append(_case(f"{kind}-{i}", render(rng, inv, template, a, number), inv, a, number,
                               "rejected", kind))
    return cases


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "data" / "golden.jsonl"
    out.parent.mkdir(exist_ok=True)
    cases = generate()
    out.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
    print(f"wrote {len(cases)} cases to {out}")
