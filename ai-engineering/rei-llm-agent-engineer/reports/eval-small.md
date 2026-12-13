# Eval report: small (llama3.2)

| Metric | Value |
|---|---|
| cases | 60 |
| decision_accuracy | 0.9 |
| false_accept_rate | 0.0 |
| false_reject_rate | 0.15 |
| escalation_rate | 0.0 |
| cost_usd_per_1k_docs | 0.0115 |
| tokens_per_doc | 459.7 |
| latency_ms_p50 | 2370.0 |
| latency_ms_p95 | 2592.1 |

| Field | Accuracy |
|---|---|
| vendor_gstin | 1.0 |
| invoice_number | 1.0 |
| invoice_date | 1.0 |
| subtotal | 0.925 |
| cgst | 0.925 |
| sgst | 0.925 |
| igst | 1.0 |
| total | 0.9 |

| Case kind | Decision accuracy |
|---|---|
| bad_checksum | 1.0 |
| bad_math | 1.0 |
| hindi_labels | 1.0 |
| igst_buyer_first | 1.0 |
| lakh_words | 0.6 |
| missing_number | 1.0 |
| mixed_rate | 0.8 |
| ocr_noise | 1.0 |
| plain | 1.0 |
| round_off | 1.0 |
| table_intra | 0.4 |
| unequal_split | 1.0 |

| Failed case | Expected | Got | Model | First error |
|---|---|---|---|---|
| table_intra-0 | accepted | rejected | llama3.2 | Arithmetic mismatch: 13500064.45 + 162000.76 != 15120072.21 |
| table_intra-3 | accepted | rejected | llama3.2 | Arithmetic mismatch: 758893.41 + 3794546.0 != 7693838.07 |
| table_intra-4 | accepted | rejected | llama3.2 | Arithmetic mismatch: 69458.5 + 125025.4 != 81961.04 |
| lakh_words-1 | accepted | rejected | llama3.2 | Arithmetic mismatch: 11909292.22 + 3334618.18 != 15243890.0 |
| lakh_words-3 | accepted | rejected | llama3.2 | Arithmetic mismatch: 12034912.26 + 144418.96 != 1347910.22 |
| mixed_rate-2 | needs_review | rejected | llama3.2 | Arithmetic mismatch: 431565.12 + 58232.7 != 488979.82 |
