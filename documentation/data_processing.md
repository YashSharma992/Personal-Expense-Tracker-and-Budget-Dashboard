# P6: Python data processing

Run `python python/generate_dataset.py` then `python python/main.py`. The raw inputs are preserved. The cleaner validates headers, parses dates and amounts, normalizes whitespace/title casing, rejects malformed/incomplete rows, keeps the first duplicate ID while exporting later duplicates, infers missing categories using transparent keywords, and leaves unresolved descriptions as `Uncategorised`.

Every cleaner output carries raw row lineage. `rejected_records.csv` preserves raw text and reason; `uncategorised_transactions.csv` is a review queue; `data_quality_log.csv` counts rule applications. Refunds are retained with positive amounts and transaction type; net expenses are gross expense amounts less refunds.

| Operation | One-line rule |
|---|---|
| Header validation | Stop ingestion if required columns are absent. |
| Text normalization | Trim/collapse whitespace and normalize merchant/payment case. |
| Date validation | Parse strictly; reject dates that cannot be parsed. |
| Amount validation | Require positive numeric amount; reject missing, zero, or negative. |
| Duplicate handling | Keep first occurrence of each identifier; record every later occurrence as a rejection. |
| Missing category | Apply keyword rules; explicit unresolved label is `Uncategorised`. |
| Refund handling | Retain positive refund magnitude and subtract it from expenses in net measures. |
