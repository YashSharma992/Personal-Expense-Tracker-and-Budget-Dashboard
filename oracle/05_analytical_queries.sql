-- Q1 Monthly gross/refund/net trend; demonstrates CASE and aggregates.
SELECT * FROM vw_monthly_expenses ORDER BY calendar_year,calendar_month;

-- Q2 Category-wise net spend, including refunds.
SELECT c.category_name,
 SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END) net_expense
FROM fact_expenses e JOIN dim_category c ON c.category_id=e.category_id
GROUP BY c.category_name ORDER BY net_expense DESC;

-- Q3 Budget vs actual and breach label.
SELECT * FROM vw_budget_vs_actual ORDER BY calendar_year,calendar_month,category_name;

-- Q4 Top five merchants by net spend; analytic ranking/window function.
SELECT merchant,net_spend FROM (
 SELECT merchant,SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE -amount END) net_spend,
        DENSE_RANK() OVER (ORDER BY SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE -amount END) DESC) rnk
 FROM fact_expenses WHERE merchant IS NOT NULL GROUP BY merchant
) WHERE rnk<=5 ORDER BY net_spend DESC;

-- Q5 Monthly income versus net expenses (aggregate subqueries prevent fact-to-fact multiplication).
WITH inc AS (SELECT d.calendar_year y,d.calendar_month m,SUM(i.amount) income FROM fact_income i JOIN dim_date d ON d.date_key=i.date_key GROUP BY d.calendar_year,d.calendar_month),
exp AS (SELECT d.calendar_year y,d.calendar_month m,SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END) expense FROM fact_expenses e JOIN dim_date d ON d.date_key=e.date_key GROUP BY d.calendar_year,d.calendar_month)
SELECT COALESCE(inc.y,exp.y) calendar_year,COALESCE(inc.m,exp.m) calendar_month,NVL(inc.income,0) income,NVL(exp.expense,0) net_expenses,NVL(inc.income,0)-NVL(exp.expense,0) savings
FROM inc FULL OUTER JOIN exp ON inc.y=exp.y AND inc.m=exp.m ORDER BY 1,2;

-- Q6 MoM change; LAG window function.
SELECT calendar_year,calendar_month,net_expenses,
       net_expenses-LAG(net_expenses) OVER (ORDER BY calendar_year,calendar_month) change_from_previous
FROM vw_monthly_expenses ORDER BY calendar_year,calendar_month;

-- Q7 Refund analysis by category.
SELECT c.category_name,COUNT(*) refund_count,SUM(e.amount) refund_amount
FROM fact_expenses e JOIN dim_category c ON c.category_id=e.category_id
WHERE e.transaction_type='Refund' GROUP BY c.category_name ORDER BY refund_amount DESC;

-- Q8 Budget breach history.
SELECT calendar_year,calendar_month,category_name,allocated_budget,actual_net,budget_status
FROM vw_budget_vs_actual WHERE budget_status='BREACH' ORDER BY calendar_year,calendar_month,category_name;

-- Q9 Monthly income totals, with a scalar subquery for annual benchmark.
SELECT d.calendar_year,d.calendar_month,SUM(i.amount) monthly_income,
       (SELECT AVG(month_income) FROM (SELECT SUM(i2.amount) month_income FROM fact_income i2 JOIN dim_date d2 ON d2.date_key=i2.date_key WHERE d2.calendar_year=d.calendar_year GROUP BY d2.calendar_month)) average_monthly_income
FROM fact_income i JOIN dim_date d ON d.date_key=i.date_key GROUP BY d.calendar_year,d.calendar_month ORDER BY 1,2;
