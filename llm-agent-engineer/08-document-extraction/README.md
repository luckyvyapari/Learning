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

## Real documents: what happened

29 real invoices (17 flat scans, 12 phone photos), labelled by hand. Every labelled GSTIN passes its
check digit, and 6 labels match the e-invoice QR code exactly.

| Value present in OCR text | Tesseract | PaddleOCR |
|---|---|---|
| 17 flat scans, all values | 58/85 | 83/85 |
| 12 phone photos, all values | 26/54 | 51/54 |
| Time per page on a laptop CPU | 1-2 s | 11-18 s |

| Picking the fields from PaddleOCR text | Fixed labels | llama3.2 | phi4 |
|---|---|---|---|
| Both GSTINs | 27/29 | 27/29 | 27/29 |
| Invoice number | 4/28 | 17/28 | 22/28 |
| Date | 7/28 | 28/28 | 28/28 |
| Total | 16/25 | 13/25 | 19/25 |
| All fields of a document right | 0/29 | 12/29 | 18/29 |

`extractor/llm_fields.py` lets the model only copy text, drops values that are not in the document, and
finds GSTINs by pattern and check digit. A value that is in the document but is the wrong one is **not**
caught, so these results still need a person to check them. 29 documents is a small sample.

## Sources of real documents used for testing

Downloaded to a local folder outside this repository. No image or extracted text is committed.

| Set | Count | Licence shown | Link |
|---|---|---|---|
| Indian Grocery Tax Invoice Image Dataset | 169 photos | CC BY 4.0 | https://www.kaggle.com/datasets/surajitsadhukhan/indian-grocery-tax-invoice-image-dataset |
| ashg59/invoices-images | 18 scans | Apache 2.0 | https://huggingface.co/datasets/ashg59/invoices-images |

OCR programs compared: Tesseract (Apache 2.0) and PaddleOCR (Apache 2.0).
