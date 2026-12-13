# 05. Document Extraction: Indian Invoices & Statements (Hinglish Long)

## Financial PDFs Mushkil Kyun Hote Hain
Indian invoices aur bank statements ke layouts alag-alag hote hain — multi-page tables, tedhe scans, stamps, GSTINs, HSN codes, CGST/SGST/IGST splits, aur handwritten notes. Sirf regex layout badalne par toot jaata hai, aur bina validation ke LLM numbers hallucinate kar sakta hai.

## Production Extraction Pipeline
1. **Ingest & OCR:** Check karo PDF digital hai ya scanned; layout-aware OCR chalao jo table structure aur reading order preserve kare.
2. **Structured LLM Extraction:** Model se strict **Pydantic** schema (`vendor_gstin`, `invoice_number`, `line_items`, `tax_breakup`, `total_inr`) mein output lo.
3. **Code-Based Verification (Sabse Zaroori):** LLM ke math pe bharosa mat karo — Python mein `sum(line_items) + taxes == total_inr` verify karo, 15-char GSTIN check karo, aur mismatch hone par human review inbox mein bhejo.

## Real-World Use Case
Rozana hazaaron vendor PDFs se structured line items nikal kar deterministic math checks ke saath GST reconciliation aur accounts-payable automate karna.
