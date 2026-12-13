# 05. Document Extraction: Indian Invoices & Statements (Short)

- **Goal:** Extract reliable, typed fields (GSTIN, line items, tax totals) from messy scanned or digital financial PDFs.
- **How:** Layout-aware OCR -> LLM structured output -> **Pydantic validation** + **Python math checks** (`subtotal + GST == total`), routing mismatches to human review.
- **Real-world use case:** Automating Indian GST invoice ingestion and bank-statement reconciliation without silent arithmetic hallucinations.
