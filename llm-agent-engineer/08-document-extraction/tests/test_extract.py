from decimal import Decimal
from pathlib import Path
import shutil

import pytest

from extractor import llm_fields
from extractor.invoice import parse_invoice, problems
from extractor.read import read_pdf
from extractor.statement import balance_errors, read_rows
from make_samples import make


@pytest.fixture(scope="module")
def samples(tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("samples")
    make(folder)
    return folder


def test_digital_invoice(samples: Path) -> None:
    method, text = read_pdf(samples / "invoice.pdf")[0]
    invoice = parse_invoice(text)
    assert method == "text"
    assert invoice.total == Decimal("118000.00")
    assert problems(invoice) == []


@pytest.mark.skipif(not shutil.which("tesseract"), reason="tesseract not installed")
def test_scanned_invoice_uses_ocr(samples: Path) -> None:
    method, text = read_pdf(samples / "invoice_scanned.pdf")[0]
    assert method == "ocr"
    assert parse_invoice(text).total == Decimal("118000.00")


def test_wrong_total_is_reported(samples: Path) -> None:
    text = read_pdf(samples / "invoice.pdf")[0][1].replace("1,18,000.00", "1,81,000.00")
    assert "taxable value plus tax does not equal total" in problems(parse_invoice(text))


def test_unreadable_gstin_is_not_silently_dropped(samples: Path) -> None:
    text = read_pdf(samples / "invoice.pdf")[0][1]
    broken = text.replace("F1Z", "F12Z", 1)
    assert "1 GSTIN could not be read" in problems(parse_invoice(broken))


def test_space_inside_amount(samples: Path) -> None:
    text = read_pdf(samples / "invoice.pdf")[0][1].replace("1,18,000.00", "1,18, 000.00")
    assert parse_invoice(text).total == Decimal("118000.00")


def test_statement_over_two_pages(samples: Path) -> None:
    rows = read_rows(samples / "statement.pdf")
    assert len(rows) == 4
    assert balance_errors(rows) == []
    rows[2]["Credit"] = "1,81,000.00"
    assert balance_errors(rows) == [2]


def test_model_value_not_in_document_is_dropped(monkeypatch) -> None:
    monkeypatch.setattr(llm_fields, "ask", lambda text, model: {"invoice_number": "A-1", "total_payable": "999"})
    fields = llm_fields.extract("Invoice A-1 total 1,000.00")
    assert fields["invoice_number"] == "A-1"
    assert fields["total_payable"] is None
    assert fields["dropped"]
