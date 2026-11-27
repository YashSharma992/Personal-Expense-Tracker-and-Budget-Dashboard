"""Reusable aggregate reconciliation helpers."""
import pandas as pd

def monthly_expense_totals(expenses: pd.DataFrame) -> pd.DataFrame:
    x=expenses.copy(); x["transaction_date"]=pd.to_datetime(x.transaction_date)
    x["signed_amount"]=x.apply(lambda r: r.amount if r.transaction_type=="Expense" else -r.amount,axis=1)
    x["month"]=x.transaction_date.dt.to_period("M").astype(str)
    return x.groupby("month",as_index=False).signed_amount.sum().rename(columns={"signed_amount":"net_expenses"})

def totals_match(left, right, tolerance=0.01) -> bool:
    return abs(float(left)-float(right)) <= tolerance
