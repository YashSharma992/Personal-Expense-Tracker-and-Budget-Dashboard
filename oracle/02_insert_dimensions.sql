-- Seed canonical categories and payment methods; MERGE makes this safe to re-run.
MERGE INTO dim_category d USING (SELECT 'Food' n FROM dual UNION ALL SELECT 'Groceries' FROM dual UNION ALL SELECT 'Transportation' FROM dual UNION ALL SELECT 'Shopping' FROM dual UNION ALL SELECT 'Education' FROM dual UNION ALL SELECT 'Healthcare' FROM dual UNION ALL SELECT 'Entertainment' FROM dual UNION ALL SELECT 'Utilities' FROM dual UNION ALL SELECT 'Rent' FROM dual UNION ALL SELECT 'Travel' FROM dual UNION ALL SELECT 'Other' FROM dual UNION ALL SELECT 'Uncategorised' FROM dual) s
ON (d.category_name=s.n) WHEN NOT MATCHED THEN INSERT(category_name) VALUES(s.n);
MERGE INTO dim_payment_method d USING (SELECT 'UPI' n FROM dual UNION ALL SELECT 'Cash' FROM dual UNION ALL SELECT 'Debit Card' FROM dual UNION ALL SELECT 'Credit Card' FROM dual UNION ALL SELECT 'Net Banking' FROM dual) s
ON (d.payment_method_name=s.n) WHEN NOT MATCHED THEN INSERT(payment_method_name) VALUES(s.n);
COMMIT;
