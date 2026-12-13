# 05. Document Extraction: Indian Invoices & Statements (Long)

## Why Financial PDFs Are Hard
Indian invoices and bank statements vary wildly in layout—multi-page tables, rotated scans, regional stamps, GSTINs, HSN codes, CGST/SGST/IGST splits, and handwritten notes. Pure regex breaks on layout changes; pure LLM without validation hallucinates numbers.

## Production Extraction Pipeline
1. **Ingest & OCR:** Detect digital vs scanned PDF; run layout-aware OCR/parser (preserving table coordinates and reading order).
2. **Structured LLM Extraction:** Prompt the model with a strict **Pydantic** schema (`vendor_gstin`, `invoice_number`, `line_items`, `tax_breakup`, `total_inr`).
3. **Code-Based Verification (Crucial):** Never trust LLM arithmetic—recompute `sum(line_items) + taxes == total_inr` in Python, validate GSTIN regex (`15` chars), and route mismatches to a human-in-the-loop exception inbox.

## Real-World Use Case
Automating GST reconciliation and accounts-payable processing by extracting structured line items from thousands of vendor PDFs daily with deterministic math checks.
