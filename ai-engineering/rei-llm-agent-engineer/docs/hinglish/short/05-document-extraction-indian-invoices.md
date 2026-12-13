# 05. Document Extraction: Indian Invoices & Statements (Hinglish Short)

- **Goal:** Messy scanned ya digital financial PDFs se accurate, typed fields (GSTIN, line items, tax totals) nikalna.
- **Kaise:** Layout-aware OCR -> LLM structured output -> **Pydantic validation** + **Python math checks** (`subtotal + GST == total`), mismatch pe human review.
- **Real-world use case:** Indian GST invoices aur bank statements ki processing bina silent calculation errors ke automate karna.
