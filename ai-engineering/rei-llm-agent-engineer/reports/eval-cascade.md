# Eval report: cascade (llama3.2, phi4)

| Metric | Value |
|---|---|
| cases | 60 |
| decision_accuracy | 0.967 |
| false_accept_rate | 0.0 |
| false_reject_rate | 0.05 |
| escalation_rate | 0.433 |
| cost_usd_per_1k_docs | 0.0379 |
| tokens_per_doc | 674.8 |
| latency_ms_p50 | 2447.4 |
| latency_ms_p95 | 8607.6 |

| Field | Accuracy |
|---|---|
| vendor_gstin | 1.0 |
| invoice_number | 1.0 |
| invoice_date | 1.0 |
| subtotal | 0.95 |
| cgst | 1.0 |
| sgst | 1.0 |
| igst | 1.0 |
| total | 0.975 |

| Case kind | Decision accuracy |
|---|---|
| bad_checksum | 1.0 |
| bad_math | 1.0 |
| hindi_labels | 1.0 |
| igst_buyer_first | 1.0 |
| lakh_words | 0.8 |
| missing_number | 1.0 |
| mixed_rate | 1.0 |
| ocr_noise | 1.0 |
| plain | 1.0 |
| round_off | 1.0 |
| table_intra | 0.8 |
| unequal_split | 1.0 |

| Failed case | Expected | Got | Model | First error |
|---|---|---|---|---|
| table_intra-0 | accepted | rejected | phi4 | Arithmetic mismatch: 13500064.45 + 162000.76 != 15120072.21 |
| lakh_words-3 | accepted | rejected | phi4 | Arithmetic mismatch: 12034912.26 + 144418.96 != 1347910.22 |
