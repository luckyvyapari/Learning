"""150 synthetic documents with known answers: 120 invoices and 30 bank statements.

python benchmark.py
"""

import random
import sys
import tempfile
import time
from collections import Counter
from decimal import Decimal
from pathlib import Path

import pymupdf

from extractor.invoice import check_digit, parse_invoice, problems
from extractor.read import read_pdf
from extractor.statement import balance_errors, read_rows

FIELDS = ["gstins", "number", "date", "taxable", "cgst", "sgst", "igst", "total"]
LAYOUTS = {  # labels for: number, date, taxable, total
    "common": ("Invoice No:", "Date:", "Taxable Value", "Grand Total"),
    "subtotal": ("Invoice Number:", "Invoice Date:", "Sub Total", "Total"),
    "short": ("Invoice No.", "Date", "Taxable Value", "Total"),
    "unfamiliar": ("Bill No:", "Dated:", "Assessable Value", "Amount Payable"),
}


def indian(value: Decimal) -> str:
    whole, _, paise = f"{value:.2f}".partition(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return ",".join([*groups, tail]) + "." + paise


def gstin(rng: random.Random, state: str) -> str:
    letters = "".join(rng.choice("ABCDEFGHJKLMNPRSTUVWXYZ") for _ in range(5))
    first14 = f"{state}{letters}{rng.randrange(1000, 9999)}{rng.choice('ABCDEF')}1Z"
    return first14 + check_digit(first14)


def make_invoice(rng: random.Random, path: Path, layout: str, scanned: bool, fault: str) -> dict:
    inter = rng.random() < 0.4
    seller, buyer = gstin(rng, "29"), gstin(rng, "27" if inter else "29")
    taxable = Decimal(rng.randrange(500, 2_000_000)) + Decimal(rng.choice(["0.00", "0.50"]))
    rate = Decimal(rng.choice([5, 18, 40]))
    half = (taxable * rate / 200).quantize(Decimal("0.01"))
    cgst = sgst = igst = None
    if inter:
        igst = half * 2
    else:
        cgst = sgst = half
    total = taxable + (igst or half * 2)
    if fault == "wrong_total":
        total += 900
    if fault == "bad_gstin":
        seller = seller[:-1] + ("0" if seller[-1] != "0" else "1")
    number = f"INV/{rng.randrange(2025, 2027)}/{rng.randrange(1, 9999):04d}"
    date = f"{rng.randrange(1, 29):02d}/{rng.randrange(1, 13):02d}/2026"
    n, d, t, g = LAYOUTS[layout]
    lines = ["TAX INVOICE", f"Supplier GSTIN: {seller}", f"Buyer GSTIN: {buyer}", f"{n} {number}",
             f"{d} {date}", "", f"{t:<22}{indian(taxable):>16}"]
    for label, value in (("CGST", cgst), ("SGST", sgst), ("IGST", igst)):
        if value is not None:
            lines.append(f"{label:<22}{indian(value):>16}")
    lines.append(f"{g:<22}{indian(total):>16}")

    document = pymupdf.open()
    page = document.new_page()
    for i, line in enumerate(lines):
        page.insert_text((60, 80 + i * 22), line, fontsize=rng.choice([10, 11, 12]), fontname=rng.choice(["cour", "cobo"]))
    if scanned:  # picture only: random resolution, small tilt, JPEG noise
        matrix = pymupdf.Matrix(*(2 * [rng.choice([120, 150, 200]) / 72])).prerotate(rng.uniform(-1.5, 1.5))
        picture = page.get_pixmap(matrix=matrix).tobytes("jpg", jpg_quality=rng.choice([35, 60, 85]))
        document = pymupdf.open()
        page = document.new_page()
        page.insert_image(page.rect, stream=picture)
    document.save(path)
    return {"gstins": [seller, buyer], "number": number, "date": date, "taxable": taxable,
            "cgst": cgst, "sgst": sgst, "igst": igst, "total": total}


def make_statement(rng: random.Random, path: Path, broken: bool) -> int:
    balance = Decimal(rng.randrange(100_000, 900_000))
    rows = [["01/12/2026", "Opening", "", "", indian(balance)]]
    for i in range(rng.randrange(20, 60)):
        amount = Decimal(rng.randrange(1, 5000))
        debit = rng.random() < 0.5
        balance += -amount if debit else amount
        rows.append([f"{2 + i % 27:02d}/12/2026", f"Entry {i}", indian(amount) if debit else "",
                     "" if debit else indian(amount), indian(balance)])
    if broken:
        bad = rng.randrange(1, len(rows))
        rows[bad][4] = indian(Decimal(rows[bad][4].replace(",", "")) + 100)
    header, widths = ["Date", "Details", "Debit", "Credit", "Balance"], [80, 120, 80, 80, 100]
    document = pymupdf.open()
    for start in range(0, len(rows), 25):
        page = document.new_page()
        for r, row in enumerate([header, *rows[start:start + 25]]):
            x = 50
            for cell, width in zip(row, widths):
                box = pymupdf.Rect(x, 60 + r * 24, x + width, 84 + r * 24)
                page.draw_rect(box)
                page.insert_text((box.x0 + 4, box.y1 - 8), cell, fontsize=9)
                x += width
    document.save(path)
    return len(rows)


def main(seed: int = 7) -> None:
    rng = random.Random(seed)
    right: Counter = Counter()
    seen: Counter = Counter()
    groups: dict[str, Counter] = {}
    faults: Counter = Counter()
    started = time.perf_counter()
    with tempfile.TemporaryDirectory() as folder:
        for i in range(120):
            layout = list(LAYOUTS)[i % 4]
            scanned = (i // 4) % 2 == 1
            fault = ("wrong_total" if i % 12 in (2, 5) else "bad_gstin" if i % 12 == 9 else "none")
            path = Path(folder) / f"invoice{i}.pdf"
            truth = make_invoice(rng, path, layout, scanned, fault)
            invoice = parse_invoice("\n".join(text for _, text in read_pdf(path)))
            got = invoice.model_dump()
            kind = f"{'scan   ' if scanned else 'digital'} {layout}"
            group = groups.setdefault(kind, Counter())
            all_right = True
            for field in FIELDS:
                ok = got[field] == truth[field]
                right[field] += ok
                seen[field] += 1
                all_right &= ok
            accepted = not problems(invoice)
            group["docs"] += 1
            group["all_fields"] += all_right
            faults["faulty" if fault != "none" else "good"] += 1
            if accepted and fault != "none":
                faults["faulty_accepted"] += 1
            if accepted and fault == "none":
                faults["good_accepted"] += 1
            if accepted and not all_right:
                faults["accepted_with_wrong_field"] += 1
        caught = clean = rows_ok = 0
        for i in range(30):
            path = Path(folder) / f"statement{i}.pdf"
            broken = i % 3 == 0
            expected = make_statement(rng, path, broken)
            rows = read_rows(path)
            rows_ok += len(rows) == expected
            errors = balance_errors(rows)
            caught += broken and bool(errors)
            clean += not broken and not errors

    print("Invoices: field accuracy")
    for field in FIELDS:
        print(f"  {field:8} {right[field]}/{seen[field]}")
    print("All fields right, by group")
    for kind in sorted(groups):
        print(f"  {kind:20} {groups[kind]['all_fields']}/{groups[kind]['docs']}")
    print(f"Good invoices accepted   {faults['good_accepted']}/{faults['good']}")
    print(f"Faulty invoices accepted {faults['faulty_accepted']}/{faults['faulty']}")
    print(f"Accepted with a wrong or missing field: {faults['accepted_with_wrong_field']}")
    print(f"Statements: all rows read {rows_ok}/30, broken caught {caught}/10, clean passed {clean}/20")
    print(f"Time {time.perf_counter() - started:.0f}s")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
