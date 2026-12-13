# Eval report: cascade (llama3.2, phi4)

| Metric | Value |
|---|---|
| cases | 60 |
| decision_accuracy | 1.0 |
| false_accept_rate | 0.0 |
| false_reject_rate | 0.0 |
| escalation_rate | 0.433 |
| cost_usd_per_1k_docs | 0.0383 |
| tokens_per_doc | 679.2 |
| latency_ms_p50 | 2820.8 |
| latency_ms_p95 | 9080.6 |

| Field | Accuracy |
|---|---|
| vendor_gstin | 1.0 |
| invoice_number | 1.0 |
| invoice_date | 1.0 |
| subtotal | 1.0 |
| cgst | 1.0 |
| sgst | 1.0 |
| igst | 1.0 |
| total | 1.0 |

| Case kind | Decision accuracy |
|---|---|
| bad_checksum | 1.0 |
| bad_math | 1.0 |
| hindi_labels | 1.0 |
| igst_buyer_first | 1.0 |
| lakh_words | 1.0 |
| missing_number | 1.0 |
| mixed_rate | 1.0 |
| ocr_noise | 1.0 |
| plain | 1.0 |
| round_off | 1.0 |
| table_intra | 1.0 |
| unequal_split | 1.0 |
