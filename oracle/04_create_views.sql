CREATE OR REPLACE VIEW vw_monthly_expenses AS
SELECT d.calendar_year, d.calendar_month,
       SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE 0 END) gross_expenses,
       SUM(CASE WHEN e.transaction_type='Refund' THEN e.amount ELSE 0 END) total_refunds,
       SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END) net_expenses
FROM fact_expenses e JOIN dim_date d ON d.date_key=e.date_key
GROUP BY d.calendar_year,d.calendar_month;

CREATE OR REPLACE VIEW vw_budget_vs_actual AS
SELECT d.calendar_year,d.calendar_month,c.category_name,b.budget_id,b.allocated_budget,
       NVL(SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END),0) actual_net,
       NVL(SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END),0)-b.allocated_budget variance,
       CASE WHEN NVL(SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END),0)>b.allocated_budget THEN 'BREACH' ELSE 'WITHIN_BUDGET' END budget_status
FROM dim_budget b JOIN dim_date d ON d.date_key=b.date_key JOIN dim_category c ON c.category_id=b.category_id
LEFT JOIN fact_expenses e ON e.category_id=b.category_id AND e.date_key IN
 (SELECT date_key FROM dim_date dd WHERE dd.calendar_year=d.calendar_year AND dd.calendar_month=d.calendar_month)
GROUP BY d.calendar_year,d.calendar_month,c.category_name,b.budget_id,b.allocated_budget;
