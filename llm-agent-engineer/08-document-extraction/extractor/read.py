"""PDF to text. Digital pages are read directly; pages without text go to Tesseract OCR."""

import subprocess
import tempfile
from pathlib import Path

import pymupdf


def ocr_page(page: pymupdf.Page, languages: str = "eng", dpi: int = 300) -> str:
    with tempfile.TemporaryDirectory() as folder:
        image = Path(folder) / "page.png"
        page.get_pixmap(dpi=dpi).save(image)
        done = subprocess.run(["tesseract", str(image), "stdout", "-l", languages, "--psm", "6"],
                              capture_output=True, text=True, check=True, timeout=120)
        return done.stdout


def read_pdf(path: str | Path, password: str = "") -> list[tuple[str, str]]:
    """Return (method, text) for each page."""
    with pymupdf.open(path) as document:
        if document.needs_pass and not document.authenticate(password):
            raise ValueError("PDF is password protected and the password is wrong")
        pages = []
        for page in document:
            text = page.get_text(sort=True)
            pages.append(("text", text) if len(text.strip()) > 20 else ("ocr", ocr_page(page)))
        return pages
