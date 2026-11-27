CREATE OR REPLACE PROCEDURE refresh_budget_status AS
BEGIN
  FOR b IN (
    SELECT db.budget_id,db.allocated_budget,d.calendar_year,d.calendar_month,db.category_id
    FROM dim_budget db JOIN dim_date d ON d.date_key=db.date_key
  ) LOOP
    DECLARE v_actual NUMBER(12,2);
    BEGIN
      SELECT NVL(SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END),0)
      INTO v_actual FROM fact_expenses e JOIN dim_date d ON d.date_key=e.date_key
      WHERE e.category_id=b.category_id AND d.calendar_year=b.calendar_year AND d.calendar_month=b.calendar_month;
      INSERT INTO budget_status(budget_id,actual_net,allocated_budget,status)
      VALUES(b.budget_id,v_actual,b.allocated_budget,CASE WHEN v_actual>b.allocated_budget THEN 'BREACH' ELSE 'WITHIN_BUDGET' END);
    END;
  END LOOP;
  COMMIT;
EXCEPTION WHEN OTHERS THEN ROLLBACK; RAISE;
END;
/
-- Execute with: EXEC refresh_budget_status;
