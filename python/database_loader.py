"""Load cleaned CSVs into Oracle using python-oracledb and bind variables."""
from pathlib import Path
import os
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT/".env")
except ImportError:
    pass

def load():
    try: import oracledb
    except ImportError as exc: raise RuntimeError("Install python-oracledb and configure Oracle client/connectivity") from exc
    user=os.getenv("ORACLE_USER"); password=os.getenv("ORACLE_PASSWORD"); dsn=os.getenv("ORACLE_DSN")
    if not all((user,password,dsn)): raise RuntimeError("Set ORACLE_USER, ORACLE_PASSWORD, and ORACLE_DSN in environment")
    e=pd.read_csv(ROOT/"data/clean/cleaned_expenses.csv",keep_default_na=False)
    i=pd.read_csv(ROOT/"data/clean/cleaned_income.csv",keep_default_na=False)
    b=pd.read_csv(ROOT/"data/clean/cleaned_budgets.csv",keep_default_na=False)
    with oracledb.connect(user=user,password=password,dsn=dsn) as conn:
      with conn.cursor() as cur:
        # Build date dimension for every transaction date and budget month-start date.
        dates=set(pd.to_datetime(e.transaction_date).dt.date)|set(pd.to_datetime(i.income_date).dt.date)|{pd.Timestamp(year=int(r.year),month=int(r.month),day=1).date() for r in b.itertuples()}
        for d in sorted(dates):
          key=int(d.strftime("%Y%m%d")); cur.execute("MERGE INTO dim_date x USING (SELECT :k k FROM dual) s ON (x.date_key=s.k) WHEN NOT MATCHED THEN INSERT(date_key,full_date,calendar_year,calendar_month,month_name,quarter_number) VALUES(:k,TO_DATE(:iso,'YYYY-MM-DD'),:y,:m,:mn,:q)",{"k":key,"iso":d.isoformat(),"y":d.year,"m":d.month,"mn":d.strftime("%B"),"q":(d.month-1)//3+1})
        for category in sorted(set(e.category)|set(b.category)):
          cur.execute("MERGE INTO dim_category x USING (SELECT :n n FROM dual) s ON (x.category_name=s.n) WHEN NOT MATCHED THEN INSERT(category_name) VALUES(s.n)",n=category)
        for method in sorted(set(e.payment_method)):
          cur.execute("MERGE INTO dim_payment_method x USING (SELECT :n n FROM dual) s ON (x.payment_method_name=s.n) WHEN NOT MATCHED THEN INSERT(payment_method_name) VALUES(s.n)",n=method)
        cur.execute("SELECT category_name,category_id FROM dim_category"); cats=dict(cur.fetchall())
        cur.execute("SELECT payment_method_name,payment_method_id FROM dim_payment_method"); methods=dict(cur.fetchall())
        exp_rows=[]
        for r in e.itertuples(): exp_rows.append({"id":r.transaction_id,"dk":int(pd.Timestamp(r.transaction_date).strftime('%Y%m%d')),"cat":cats[r.category],"pm":methods[r.payment_method],"desc":r.description[:250],"merchant":r.merchant[:120],"amt":float(r.amount),"typ":r.transaction_type,"src":r.source_file,"row":int(r.raw_row_number)})
        cur.executemany("INSERT INTO fact_expenses(transaction_id,date_key,category_id,payment_method_id,description,merchant,amount,transaction_type,source_file,raw_row_number) VALUES(:id,:dk,:cat,:pm,:desc,:merchant,:amt,:typ,:src,:row)",exp_rows)
        income_rows=[{"id":r.income_id,"dk":int(pd.Timestamp(r.income_date).strftime('%Y%m%d')),"src":r.source,"typ":r.income_type,"amt":float(r.amount),"file":r.source_file,"row":int(r.raw_row_number)} for r in i.itertuples()]
        cur.executemany("INSERT INTO fact_income(income_id,date_key,source_name,income_type,amount,source_file,raw_row_number) VALUES(:id,:dk,:src,:typ,:amt,:file,:row)",income_rows)
        budget_rows=[]
        for r in b.itertuples():
          d=pd.Timestamp(year=int(r.year),month=int(r.month),day=1); budget_rows.append({"id":r.budget_id,"dk":int(d.strftime('%Y%m%d')),"cat":cats[r.category],"amt":float(r.allocated_budget)})
        cur.executemany("INSERT INTO dim_budget(budget_id,date_key,category_id,allocated_budget) VALUES(:id,:dk,:cat,:amt)",budget_rows)
        conn.commit()
        cur.execute("SELECT COUNT(*) FROM fact_expenses"); ec=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM fact_income"); ic=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM dim_budget"); bc=cur.fetchone()[0]
        if ec!=len(e) or ic!=len(i) or bc!=len(b): raise RuntimeError(f"Count reconciliation failed: expenses {ec}/{len(e)}, income {ic}/{len(i)}, budgets {bc}/{len(b)}")
        # Export reproducible query evidence after successful load.
        queries={
          "sql_monthly_expenses":"SELECT * FROM vw_monthly_expenses ORDER BY calendar_year,calendar_month",
          "sql_category_expenses":"SELECT c.category_name,SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END) net_expense FROM fact_expenses e JOIN dim_category c ON c.category_id=e.category_id GROUP BY c.category_name ORDER BY net_expense DESC",
          "sql_budget_vs_actual":"SELECT * FROM vw_budget_vs_actual ORDER BY calendar_year,calendar_month,category_name",
          "sql_top_merchants":"SELECT merchant,SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE -amount END) net_spend FROM fact_expenses WHERE merchant IS NOT NULL GROUP BY merchant ORDER BY net_spend DESC FETCH FIRST 5 ROWS ONLY",
          "sql_income_vs_expenses":"WITH a AS (SELECT d.calendar_year y,d.calendar_month m,SUM(i.amount) income FROM fact_income i JOIN dim_date d ON d.date_key=i.date_key GROUP BY d.calendar_year,d.calendar_month), x AS (SELECT d.calendar_year y,d.calendar_month m,SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END) net_expenses FROM fact_expenses e JOIN dim_date d ON d.date_key=e.date_key GROUP BY d.calendar_year,d.calendar_month) SELECT a.y calendar_year,a.m calendar_month,a.income,x.net_expenses,a.income-x.net_expenses savings FROM a JOIN x ON x.y=a.y AND x.m=a.m ORDER BY 1,2",
          "sql_refunds":"SELECT c.category_name,COUNT(*) refund_count,SUM(e.amount) refund_amount FROM fact_expenses e JOIN dim_category c ON c.category_id=e.category_id WHERE e.transaction_type='Refund' GROUP BY c.category_name ORDER BY refund_amount DESC",
          "sql_budget_breaches":"SELECT * FROM vw_budget_vs_actual WHERE budget_status='BREACH' ORDER BY calendar_year,calendar_month,category_name"
        }
        report_dir=ROOT/"reports"; report_dir.mkdir(exist_ok=True)
        import csv
        for filename,sql in queries.items():
          cur.execute(sql); headers=[d[0].lower() for d in cur.description]
          with (report_dir/f"{filename}.csv").open("w",newline="",encoding="utf-8") as fp:
            writer=csv.writer(fp); writer.writerow(headers); writer.writerows(cur.fetchall())
        print(f"Oracle row counts verified: expenses={ec}, income={ic}, budgets={len(b)}")

if __name__=="__main__":
    try:
        load()
    except Exception as exc:
        raise SystemExit(f"Oracle load or verification failed; inspect database state before retrying: {exc}") from exc
