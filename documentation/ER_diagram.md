# P7: Oracle star schema and ER diagram

```mermaid
erDiagram
  DIM_DATE ||--o{ FACT_EXPENSES : occurs_on
  DIM_DATE ||--o{ FACT_INCOME : received_on
  DIM_DATE ||--o{ DIM_BUDGET : budget_month
  DIM_CATEGORY ||--o{ FACT_EXPENSES : classifies
  DIM_CATEGORY ||--o{ DIM_BUDGET : allocates
  DIM_PAYMENT_METHOD ||--o{ FACT_EXPENSES : paid_by
  DIM_BUDGET ||--o{ BUDGET_STATUS : evaluated_as
```

`DIM_DATE(date_key)` is shared by both transaction facts. `DIM_CATEGORY(category_id)` is referenced by expense and budget facts. Payment method applies to expenses only. Income source/type remain descriptive attributes in `FACT_INCOME`. `DIM_BUDGET` is at month/category grain; `BUDGET_STATUS` stores a budget check snapshot and links to a budget row.

PKs: each dimension surrogate ID; fact IDs for each transaction; `budget_id` for monthly category budget; generated `status_id` for checks. FKs: both facts to date; expense to category/payment; budget to category; status to budget. CHECK constraints enforce positive magnitude and month 1-12. Unique natural keys prevent duplicate source transaction IDs and duplicate year-month-category budgets. Oracle DDL is in `oracle/01_create_tables.sql`.

## Draw.io steps

1. Open diagrams.net and create a blank ER diagram.
2. Add entities `DIM_DATE`, `DIM_CATEGORY`, `DIM_PAYMENT_METHOD`, `DIM_BUDGET`, `FACT_EXPENSES`, `FACT_INCOME`, `BUDGET_STATUS`.
3. Add the primary and foreign key columns listed in `01_create_tables.sql`.
4. Connect date/category/payment dimensions to fact tables using one-to-many relationships; connect budget to category and status.
5. Label the month/category unique grain on `DIM_BUDGET`; mark nullable category/payment keys for explicit unresolved transactions.
6. Export as PNG/SVG into the report evidence folder after review.
