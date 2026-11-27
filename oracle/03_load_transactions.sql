-- Preferred loading path is python/database_loader.py, which binds CSV values.
-- This file documents a SQL*Loader alternative; create control files locally if needed.
-- DIM_DATE rows must be loaded before facts. Use ISO date masks and numeric decimal point.
-- Do not concatenate untrusted CSV text into INSERT statements.
-- After load, verify source IDs and counts:
SELECT COUNT(*) AS expense_rows, COUNT(DISTINCT transaction_id) AS distinct_expense_ids FROM fact_expenses;
SELECT COUNT(*) AS income_rows, COUNT(DISTINCT income_id) AS distinct_income_ids FROM fact_income;
