# Eval report: regex (regex)

| Metric | Value |
|---|---|
| cases | 60 |
| decision_accuracy | 0.7 |
| false_accept_rate | 0.15 |
| false_reject_rate | 0.375 |
| escalation_rate | 0.0 |
| cost_usd_per_1k_docs | 0.0 |
| tokens_per_doc | 0 |
| latency_ms_p50 | 0.0 |
| latency_ms_p95 | 0.1 |

| Field | Accuracy |
|---|---|
| vendor_gstin | 0.875 |
| invoice_number | 0.75 |
| invoice_date | 1.0 |
| subtotal | 0.625 |
| cgst | 1.0 |
| sgst | 1.0 |
| igst | 1.0 |
| total | 0.625 |

| Case kind | Decision accuracy |
|---|---|
| bad_checksum | 1.0 |
| bad_math | 1.0 |
| hindi_labels | 0.0 |
| igst_buyer_first | 1.0 |
| lakh_words | 1.0 |
| missing_number | 0.4 |
| mixed_rate | 1.0 |
| ocr_noise | 0.0 |
| plain | 1.0 |
| round_off | 0.0 |
| table_intra | 1.0 |
| unequal_split | 1.0 |

| Failed case | Expected | Got | Model | First error |
|---|---|---|---|---|
| hindi_labels-0 | accepted | rejected | regex | invoice_number missing |
| hindi_labels-1 | accepted | rejected | regex | invoice_number missing |
| hindi_labels-2 | accepted | rejected | regex | invoice_number missing |
| hindi_labels-3 | accepted | rejected | regex | invoice_number missing |
| hindi_labels-4 | accepted | rejected | regex | invoice_number missing |
| ocr_noise-0 | accepted | rejected | regex | invoice_number missing |
| ocr_noise-1 | accepted | rejected | regex | invoice_number missing |
| ocr_noise-2 | accepted | rejected | regex | invoice_number missing |
| ocr_noise-3 | accepted | rejected | regex | invoice_number missing |
| ocr_noise-4 | accepted | rejected | regex | invoice_number missing |
| round_off-0 | accepted | rejected | regex | subtotal or total missing |
| round_off-1 | accepted | rejected | regex | subtotal or total missing |
| round_off-2 | accepted | rejected | regex | subtotal or total missing |
| round_off-3 | accepted | rejected | regex | subtotal or total missing |
| round_off-4 | accepted | rejected | regex | subtotal or total missing |
| missing_number-1 | rejected | accepted | regex |  |
| missing_number-2 | rejected | accepted | regex |  |
| missing_number-3 | rejected | accepted | regex |  |
