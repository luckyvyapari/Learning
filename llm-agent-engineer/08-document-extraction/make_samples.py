"""Create synthetic PDFs: a digital invoice, a scanned copy, and a two-page statement."""

from pathlib import Path

import pymupdf

from extractor.invoice import check_digit

SELLER = "29ABCDE1234F1Z" + check_digit("29ABCDE1234F1Z")
BUYER = "29PQRSX5678K1Z" + check_digit("29PQRSX5678K1Z")
LINES = ["TAX INVOICE", f"Supplier GSTIN: {SELLER}", f"Buyer GSTIN: {BUYER}",
         "Invoice No: INV/2026/001", "Date: 12/12/2026", "",
         "Taxable Value        1,00,000.00", "CGST 9%                 9,000.00",
         "SGST 9%                 9,000.00", "Grand Total          1,18,000.00"]


def digital(path: Path) -> None:
    document = pymupdf.open()
    page = document.new_page()
    for i, line in enumerate(LINES):
        page.insert_text((72, 80 + i * 24), line, fontsize=12, fontname="cour")
    document.save(path)


def scanned(source: Path, path: Path) -> None:
    """Turn the page into a picture, so it has no text layer."""
    picture = pymupdf.open(source)[0].get_pixmap(dpi=200)
    document = pymupdf.open()
    page = document.new_page()
    page.insert_image(page.rect, pixmap=picture)
    document.save(path)


def statement(path: Path) -> None:
    header = ["Date", "Details", "Debit", "Credit", "Balance"]
    pages = [[["01/12/2026", "Opening", "", "", "50,000.00"], ["02/12/2026", "Rent", "20,000.00", "", "30,000.00"]],
             [["05/12/2026", "Receipt", "", "1,18,000.00", "1,48,000.00"], ["07/12/2026", "Fee", "500.00", "", "1,47,500.00"]]]
    widths = [80, 120, 80, 90, 90]
    document = pymupdf.open()
    for rows in pages:
        page = document.new_page()
        for r, row in enumerate([header, *rows]):
            x = 60
            for cell, width in zip(row, widths):
                box = pymupdf.Rect(x, 80 + r * 24, x + width, 104 + r * 24)
                page.draw_rect(box)
                page.insert_text((box.x0 + 4, box.y1 - 8), cell, fontsize=9)
                x += width
    document.save(path)


def make(folder: Path) -> None:
    folder.mkdir(exist_ok=True)
    digital(folder / "invoice.pdf")
    scanned(folder / "invoice.pdf", folder / "invoice_scanned.pdf")
    statement(folder / "statement.pdf")


if __name__ == "__main__":
    make(Path("samples"))
