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

## Benchmark: 150 synthetic documents

```bash
.venv/bin/python benchmark.py 99
```

120 invoices (4 label layouts, half turned into low-resolution tilted scans, some wrong on purpose) and 30 bank statements. The number is a random seed.

| Seed 99 | Before fixes | After fixes |
|---|---|---|
| Digital invoices, all fields right | 45/60 | 60/60 |
| Scanned invoices, all fields right | 6/60 | 7/60 |
| Good invoices accepted | 41/90 | 51/90 |
| Faulty invoices accepted | 0/30 | 0/30 |
| Accepted with a wrong or missing field | 6 | 0 |
| Broken statements caught, clean passed | 10/10, 20/20 | 10/10, 20/20 |

What was fixed: spaces inside numbers from OCR; a GSTIN that could not be read is now reported instead of silently dropped; more label names.

How to read this:

- **Scans are not solved.** The GSTIN is the main failure: only about half are read. Trying 200, 300 and 400 dpi did not fix it. A second reader (PaddleOCR or a vision model), still checked by the check digit, is the next thing to try.
- The new label names were added after seeing them fail, so 60/60 does not mean an unknown layout will work. It will go to review.
- All documents are made by this script, in two fonts. Real documents are harder.
- Statements are clean digital tables. Scanned statements are not tested.

## Limits

- Tested on synthetic files only.
- Field rules fit this layout. Other layouts need a layout model or an LLM with the same code checks.
- The statement reader needs ruled tables with these column names.
