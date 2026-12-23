# Financial documents: challenges and questions

| Challenge | What to do |
|---|---|
| Scanned, skewed or faint pages | Deskew, 300 dpi, OCR, confidence check |
| Stamps and signatures over text | Vision model or review |
| Lakh format `1,18,000.00` | Remove commas, use `Decimal` |
| Unit in heading, "₹ in crore" | Capture the unit and apply it to every number |
| Negative as `(1,200)`, `Dr`, `Cr` | Normalise the sign, test each form |
| Table across pages | Repeat-header detection, join, check totals |
| Merged cells, no borders | Layout model |
| Consolidated and standalone figures | Keep the label as metadata |
| Hindi or regional labels | OCR language pack, label synonyms |
| Password-protected statements | Ask for the password, never log or store it |
| Duplicate invoice | Key on supplier GSTIN, number, financial year |
| Text in a document that gives instructions | Treat as data; model cannot take actions from it |
| Personal and bank data | Mask in logs, encrypt, limit access, retention period |

## Checks that code can do

- GSTIN format and check digit; state code against CGST/SGST or IGST
- Line items add up; taxable plus tax equals total; amount in words matches
- Bank statement running balance; balance sheet: assets equal liabilities plus equity
- E-invoices carry a signed QR code and IRN: verify against it

## Small questions they may ask

**How do you know a PDF is scanned?** No or very little text layer on the page. A page can mix both.

**OCR or vision model?** OCR is cheaper and gives positions. A vision model handles layout but can invent text, so check it harder.

**How do you handle a 300-page annual report?** Split by page, find sections and tables first, process in parallel, keep page numbers for every value.

**Tables split in chunks?** Keep the table whole, or repeat the header in each part; store parent and child chunks; check totals.

**How do you measure accuracy?** Per field on a labelled set, plus the share of documents accepted wrongly. Wrong accepts matter most in finance.

**A total is wrong by ₹1?** Allow a rounding tolerance, and record it.

**New vendor layout?** Falls to review, gets labelled, joins the test set.

**1,000 files per second?** Upload to object storage, queue, workers, idempotent processing, dead-letter queue.
