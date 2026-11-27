# P5: Data dictionary

Amounts use INR and are positive magnitudes. Refund rows are identified by `transaction_type=Refund` and reduce net expenses. `raw_row_number` and `source_file` are lineage columns added during cleaning.

## Raw tables

| Table | Column | Data Type | Description | Example / Validation Rule |
|---|---|---|---|---|
| Expenses | transaction_id | Text | Unique expense/refund ID | E00001; unique and non-empty |
| Expenses | transaction_date | ISO date text | Transaction date | 2025-04-18; valid calendar date |
| Expenses | description | Text | Short transaction description | weekly grocery shopping; may intentionally be missing in marked test row |
| Expenses | merchant | Text | Merchant/payee | Daily Mart; normalize whitespace/case |
| Expenses | amount | Decimal INR | Positive magnitude | 420.50; >0 for valid row |
| Expenses | transaction_type | Text | Expense or Refund | Expense; allowed set only |
| Expenses | category | Text | Expense category | Groceries; may be empty for categorisation |
| Expenses | payment_method | Text | Payment channel | UPI; one of five documented choices |
| Expenses | notes | Text | Provenance or test annotation | synthetic; TEST_ERROR rows are intentional |
| Income | income_id | Text | Unique income ID | I0001; unique/non-empty |
| Income | income_date | ISO date text | Date received | 2025-01-31 |
| Income | source | Text | Income source | Employer; non-empty |
| Income | amount | Decimal INR | Positive income amount | 45000.00; >0 |
| Income | income_type | Text | Salary/freelance/gift etc. | Salary |
| Budgets | budget_id | Text | Unique budget row ID | B20250101 |
| Budgets | month | Integer | Budget month | 1 through 12 |
| Budgets | year | Integer | Budget year | 2025 |
| Budgets | category | Text | Budgeted category | Food |
| Budgets | allocated_budget | Decimal INR | Budget amount | 5000; >0 |

## Clean output additions

| Table | Column | Data Type | Description | Example / Validation Rule |
|---|---|---|---|---|
| Cleaned facts | raw_row_number | Integer | Physical CSV line number including header offset | 2 or greater |
| Cleaned facts | source_file | Text | Raw source filename | expenses.csv |
| Rejected records | rejection_reason | Text | Explicit reason record was excluded | invalid_date; non-empty |
| Quality log | issue | Text | Quality issue label | Invalid income rows |
| Quality log | rule_applied | Text | Human-readable disposition | Rule statement |
| Quality log | rows_affected | Integer | Count of affected records | 0 or greater |
