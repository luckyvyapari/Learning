# Five PDF parsers

| Parser | Type | Good at | Weak at | Licence (verify before use) |
|---|---|---|---|---|
| **PyMuPDF / PyMuPDF4LLM** | Reads the text layer | Very fast, digital PDFs, Markdown output | Scans need OCR; complex tables | AGPL or paid |
| **pdfplumber** | Text and line positions | Simple ruled tables, full control, small | No OCR; borderless tables | MIT |
| **Docling** | Layout and table models | Table structure, many formats, local | Heavier, slower on CPU | MIT code; check model licences |
| **Marker** | Model pipeline to Markdown | Complex layouts, OCR built in | Heavy; GPU helps | GPL code, limits on model weights |
| **MinerU** | Model pipeline | Complex layouts, formulas, tables | Heavy set-up and memory | Own licence with conditions |

OCR engines for scans: **Tesseract** (Apache 2.0, CPU, needs a language pack for Hindi) and **PaddleOCR** (Apache 2.0, supports Devanagari). Cloud choices: Azure Document Intelligence, AWS Textract, Google Document AI (data leaves your system).

## Code

```python
# PyMuPDF
import pymupdf
text = pymupdf.open("file.pdf")[0].get_text(sort=True)

# pdfplumber
import pdfplumber
with pdfplumber.open("file.pdf") as pdf:
    tables = pdf.pages[0].extract_tables()

# Docling
from docling.document_converter import DocumentConverter
markdown = DocumentConverter().convert("file.pdf").document.export_to_markdown()

# Marker (command line)
#   marker_single file.pdf

# MinerU (command line)
#   mineru -p file.pdf -o out
```

PyMuPDF and pdfplumber were run here. Docling, Marker and MinerU were **not** run here; check their current documentation before using these lines.

## Performance, from public benchmarks

Results depend strongly on the documents and hardware. Vendor numbers favour the vendor.

- An independent test of local extractors on 27 documents reported MinerU and Docling ahead on retrieval (0.81, 0.80), with PyMuPDF4LLM close (0.79) and much faster with no failures; pdfplumber was weakest on tables. Source: [pdf-extraction-benchmark](https://github.com/hraju115/pdf-extraction-benchmark)
- Vendor and academic rankings disagree with each other. Test on your own documents.

## How to choose

1. Digital PDF with simple tables: PyMuPDF or pdfplumber.
2. Mixed layouts and tables: Docling.
3. Hard scans: OCR or a vision model, plus checks.
4. Measure field accuracy on 50 or more real documents before deciding.
