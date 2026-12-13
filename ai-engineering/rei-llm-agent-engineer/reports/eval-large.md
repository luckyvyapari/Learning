# Eval report: large (phi4)

| Metric | Value |
|---|---|
| cases | 60 |
| decision_accuracy | 0.983 |
| false_accept_rate | 0.0 |
| false_reject_rate | 0.025 |
| escalation_rate | 0.0 |
| cost_usd_per_1k_docs | 0.0568 |
| tokens_per_doc | 454.6 |
| latency_ms_p50 | 5522.3 |
| latency_ms_p95 | 6149.4 |

| Field | Accuracy |
|---|---|
| vendor_gstin | 1.0 |
| invoice_number | 1.0 |
| invoice_date | 1.0 |
| subtotal | 0.975 |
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
| mixed_rate | 0.8 |
| ocr_noise | 1.0 |
| plain | 1.0 |
| round_off | 1.0 |
| table_intra | 1.0 |
| unequal_split | 1.0 |

| Failed case | Expected | Got | Model | First error |
|---|---|---|---|---|
| mixed_rate-3 | needs_review | rejected | phi4 | Arithmetic mismatch: 283332.3 + 21444.2 != 303776.5 |
