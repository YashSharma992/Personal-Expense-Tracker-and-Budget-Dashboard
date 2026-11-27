"""Pipeline checks. Run with: python -m unittest discover -s tests -v"""
import unittest
import os
from pathlib import Path
import pandas as pd
from python.expense_categorisation import categorise
from python.refund_handler import net_expense
from python.reconciliation import monthly_expense_totals, totals_match

class PipelineTests(unittest.TestCase):
    ROOT=Path(__file__).resolve().parents[1]
    CLEAN=ROOT/"data"/"clean"
    def report(self, name, ok):
        print(f"{'PASS' if ok else 'FAIL'}: {name}")

    def check(self, name, condition):
        self.report(name, bool(condition)); self.assertTrue(condition, name)

    def test_no_duplicate_transaction_ids(self):
        x=pd.read_csv(self.CLEAN/"cleaned_expenses.csv"); self.check("No duplicate transaction IDs",x.transaction_id.is_unique)

    def test_required_fields(self):
        x=pd.read_csv(self.CLEAN/"cleaned_expenses.csv"); required=["transaction_id","transaction_date","description","amount","transaction_type","category","payment_method"]
        self.check("Required valid fields present",x[required].notna().all().all() and (x[required].astype(str)!="").all().all())

    def test_valid_amount(self):
        x=pd.read_csv(self.CLEAN/"cleaned_expenses.csv"); i=pd.read_csv(self.CLEAN/"cleaned_income.csv")
        self.check("Valid positive amount range",pd.to_numeric(x.amount).gt(0).all() and pd.to_numeric(i.amount).gt(0).all())

    def test_date_handling(self):
        x=pd.read_csv(self.CLEAN/"cleaned_expenses.csv"); dates=pd.to_datetime(x.transaction_date,errors="coerce")
        self.check("Date parser accepts ISO and rejects invalid",dates.notna().all() and pd.isna(pd.to_datetime("bad",errors="coerce")))

    def test_refund_calculation(self): self.check("Refund reduces net expenses",net_expense(100,15)==85)

    def test_category_or_flag(self):
        x=pd.read_csv(self.CLEAN/"cleaned_expenses.csv")
        self.check("Expense categorised or explicit Uncategorised",x.category.notna().all() and x.category.ne("").all() and categorise("mystery xyz")=="Uncategorised" and categorise("grocery shopping")=="Groceries")

    def test_dimension_mapping(self):
        x=pd.read_csv(self.CLEAN/"cleaned_expenses.csv"); b=pd.read_csv(self.CLEAN/"cleaned_budgets.csv")
        categories=set(b.category)|{"Uncategorised"}; self.check("Fact category has dimension",set(x.category).issubset(categories))

    def test_python_oracle_tolerance(self):
        if not all(os.getenv(k) for k in ("ORACLE_USER","ORACLE_PASSWORD","ORACLE_DSN")): self.skipTest("Oracle credentials are not configured")
        try: import oracledb
        except ImportError: self.skipTest("python-oracledb is not installed")
        x=pd.read_csv(self.CLEAN/"cleaned_expenses.csv"); py=float(monthly_expense_totals(x).net_expenses.sum())
        with oracledb.connect(user=os.getenv("ORACLE_USER"),password=os.getenv("ORACLE_PASSWORD"),dsn=os.getenv("ORACLE_DSN")) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT NVL(SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE -amount END),0) FROM fact_expenses")
                oracle=float(cur.fetchone()[0])
        self.check("Python Oracle totals reconcile",totals_match(py,oracle))

    def test_monthly_reconciliation(self):
        x=pd.DataFrame({"transaction_date":["2025-01-02","2025-01-31","2025-02-01"],"amount":[100,10,50],"transaction_type":["Expense","Refund","Expense"]})
        y=monthly_expense_totals(x); self.check("Monthly gross/refund/net grouping",y.net_expenses.tolist()==[90,50])

    def test_budget_breach(self):
        budgets=pd.read_csv(self.CLEAN/"cleaned_budgets.csv"); x=pd.read_csv(self.CLEAN/"cleaned_expenses.csv")
        x["transaction_date"]=pd.to_datetime(x.transaction_date); x["year"]=x.transaction_date.dt.year; x["month"]=x.transaction_date.dt.month
        x["amount"]=pd.to_numeric(x.amount); x["signed"]=x.amount.where(x.transaction_type=="Expense",-x.amount)
        actual=x.groupby(["year","month","category"]).signed.sum().reset_index(name="actual")
        joined=budgets.merge(actual,on=["year","month","category"],how="left").fillna({"actual":0})
        breach_count=int((joined.actual>joined.allocated_budget).sum())
        self.check("Budget breach detected",breach_count>0 and breach_count==int(pd.read_json(self.ROOT/"reports/kpis.json",typ="series")["budget_breach_count"]))

if __name__=="__main__": unittest.main(verbosity=2)
