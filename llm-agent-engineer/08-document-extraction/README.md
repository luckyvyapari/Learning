# Document extraction: Indian invoices and financial statements

Files: [top 5 parsers](parsers.md) · [challenges and questions](challenges.md) · code in `extractor/`

```text
PDF -> has text layer? yes: read text / no: OCR -> find fields -> check in code -> accept, or send to review
```

## Run

Needs Python 3.11+ and, for scanned pages, [Tesseract](https://github.com/tesseract-ocr/tesseract).

```bash
uv venv && uv pip install -e '.[dev]'
```

```bash
.venv/bin/python -m pytest -q
```

```bash
.venv/bin/python make_samples.py
```

## Result on the synthetic samples

| Sample | Method | Result |
|---|---|---|
| Digital invoice | text | All fields read, no problems |
| Scanned copy | OCR | Amounts, number and date right. **Both GSTINs misread** (`Z` became `Z2`), reported as "no GSTIN found" |
| Two-page statement | table | 4 rows read, running balance checked |

Lesson: OCR makes small mistakes in IDs. Never trust an ID without its check digit, and send failures to a person or to a second reader.

## Limits

- Tested on clean synthetic files only. Real scans are much harder.
- Field rules fit this layout. Other layouts need a layout model or an LLM with the same code checks.
- The statement reader needs ruled tables with these column names.
