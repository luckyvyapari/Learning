"""Bank statement: read the table and check the running balance."""

from decimal import Decimal
from pathlib import Path

import pdfplumber


def number(cell: str | None) -> Decimal:
    return Decimal((cell or "").replace(",", "").strip() or "0")


def read_rows(path: str | Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    with pdfplumber.open(path) as pdf:
        header: list[str] | None = None
        for page in pdf.pages:
            for table in page.extract_tables():
                for cells in table:
                    cells = [(c or "").strip() for c in cells]
                    if "Balance" in cells:  # header, also when repeated on later pages
                        header = cells
                    elif header:
                        rows.append(dict(zip(header, cells)))
    return rows


def balance_errors(rows: list[dict[str, str]]) -> list[int]:
    """Row numbers where previous balance - debit + credit is not the new balance."""
    return [i for i in range(1, len(rows))
            if number(rows[i - 1]["Balance"]) - number(rows[i]["Debit"]) + number(rows[i]["Credit"])
            != number(rows[i]["Balance"])]
