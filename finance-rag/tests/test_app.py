"""Fast tests with a fake model and fake embeddings. No Ollama needed."""

import json
from pathlib import Path

import pymupdf
import pytest
from fastapi.testclient import TestClient
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models import FakeListChatModel

from app.server import create_app
from app.tables import facts


def make_pdf(path: Path, lines: list[str]) -> None:
    document = pymupdf.open()
    page = document.new_page()
    for i, line in enumerate(lines):
        page.insert_text((60, 80 + i * 20), line)
    document.save(path)


def client(tmp_path: Path, replies: list[dict]) -> TestClient:
    (tmp_path / "docs").mkdir(parents=True)
    make_pdf(tmp_path / "docs" / "report.pdf", ["Sample Annual Report", "Net profit for the year 4,52,000"])
    model = FakeListChatModel(responses=[json.dumps(r) for r in replies])
    return TestClient(create_app(model, DeterministicFakeEmbedding(size=32), tmp_path))


def ask(app: TestClient, question: str = "What is the net profit?") -> dict:
    with app as running:
        return running.post("/api/ask", json={"question": question}).json()


def test_answer_has_citation(tmp_path: Path) -> None:
    result = ask(client(tmp_path, [{"found": True, "answer": "Net profit is 452000.", "source": 1}]))
    assert result["status"] == "answered"
    assert result["citation"]["doc"] == "report.pdf"
    assert result["citation"]["page"] == 1


def test_invented_number_is_refused(tmp_path: Path) -> None:
    invented = {"found": True, "answer": "Net profit is 999999.", "source": 1}
    result = ask(client(tmp_path, [invented, invented]))
    assert result["status"] == "rejected"
    assert result["citation"] is None


def test_bad_model_output_is_refused(tmp_path: Path) -> None:
    assert ask(client(tmp_path, [{"found": False}, {"found": False}]))["status"] == "not_found"


@pytest.mark.parametrize("name,content,code", [("a.txt", b"hello", 415), ("a.pdf", b"not a pdf", 415),
                                               ("report.pdf", b"%PDF-1.4", 409)])
def test_upload_rules(tmp_path: Path, name: str, content: bytes, code: int) -> None:
    with client(tmp_path, [{"found": False}]) as running:
        assert running.post("/api/upload", files={"file": (name, content)}).status_code == code


def test_pages_load(tmp_path: Path) -> None:
    with client(tmp_path, [{"found": False}]) as running:
        for url in ("/", "/testing", "/static/style.css", "/api/documents", "/api/tests"):
            assert running.get(url).status_code == 200, url


def test_table_row_is_labelled_with_years() -> None:
    rows = ["2024-2025 2025-2026 2025-2026 2026-2027", "Actuals Budget Revised Budget", "7. Defence 450 491 567 594"]
    assert facts(rows) == ["Defence: 2024-25 Actuals 450; 2025-26 Budget Estimates 491; "
                           "2025-26 Revised Estimates 567; 2026-27 Budget Estimates 594"]


def test_value_from_the_wrong_year_is_refused(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir(parents=True)
    make_pdf(tmp_path / "docs" / "b.pdf", ["2024-2025 2025-2026 2026-2027", "Actuals Revised Budget",
                                           "Defence 450 567 594"])
    wrong = json.dumps({"found": True, "answer": "Defence is 450.", "source": 1})
    app = create_app(FakeListChatModel(responses=[wrong, wrong]), DeterministicFakeEmbedding(size=32), tmp_path)
    with TestClient(app) as running:
        result = running.post("/api/ask", json={"question": "Defence in 2026-27?"}).json()
    assert result["status"] == "rejected"
