"""KPI and chart generation from cleaned CSVs."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def signed_expenses(expenses):
    e=expenses.copy(); e["amount"]=pd.to_numeric(e.amount)
    e["signed_amount"]=e.apply(lambda r: r.amount if r.transaction_type=="Expense" else -r.amount,axis=1)
    return e

def analyse(clean_dir: Path, report_dir: Path):
    report_dir.mkdir(parents=True,exist_ok=True); chart_dir=report_dir/"charts"; chart_dir.mkdir(exist_ok=True)
    e=signed_expenses(pd.read_csv(clean_dir/"cleaned_expenses.csv")); e["transaction_date"]=pd.to_datetime(e.transaction_date)
    inc=pd.read_csv(clean_dir/"cleaned_income.csv"); inc["income_date"]=pd.to_datetime(inc.income_date); inc["amount"]=pd.to_numeric(inc.amount)
    b=pd.read_csv(clean_dir/"cleaned_budgets.csv"); b["allocated_budget"]=pd.to_numeric(b.allocated_budget)
    e["year_month"]=e.transaction_date.dt.to_period("M").astype(str); inc["year_month"]=inc.income_date.dt.to_period("M").astype(str)
    exp_only=e[e.transaction_type=="Expense"].amount.sum(); refunds=e[e.transaction_type=="Refund"].amount.sum()
    net_exp=exp_only-refunds; income=inc.amount.sum(); months=sorted(set(e.year_month)|set(inc.year_month))
    monthly=e.groupby("year_month").signed_amount.sum().reindex(months,fill_value=0)
    monthly_income=inc.groupby("year_month").amount.sum().reindex(months,fill_value=0)
    # Budget month keys are compared to each monthly category's net expense.
    e["year"]=e.transaction_date.dt.year; e["month"]=e.transaction_date.dt.month
    actual=e.groupby(["year","month","category"],as_index=False).signed_amount.sum().rename(columns={"signed_amount":"actual_net"})
    budget_actual=b.merge(actual,on=["year","month","category"],how="left").fillna({"actual_net":0})
    budget_actual["remaining"]=budget_actual.allocated_budget-budget_actual.actual_net
    budget_actual["breach"]=budget_actual.actual_net>budget_actual.allocated_budget
    cat=e.groupby("category").signed_amount.sum().sort_values(ascending=False)
    prev=monthly.shift(1); growth=((monthly-prev)/prev.replace(0,pd.NA)*100).replace([float("inf"),-float("inf")],pd.NA)
    kpis={"currency":"INR","total_income":round(float(income),2),"total_gross_expenses":round(float(exp_only),2),"total_refunds":round(float(refunds),2),"total_net_expenses":round(float(net_exp),2),"net_savings":round(float(income-net_exp),2),"average_monthly_expenses":round(float(monthly.mean()),2) if len(monthly) else 0,"highest_spending_category":str(cat.index[0]) if len(cat) else None,"budget_utilisation_percentage":round(float(net_exp/b.allocated_budget.sum()*100),2) if b.allocated_budget.sum() else None,"remaining_budget":round(float(budget_actual.remaining.sum()),2),"budget_breach_count":int(budget_actual.breach.sum()),"month_over_month_expense_growth_pct":{str(k):(None if pd.isna(v) else round(float(v),2)) for k,v in growth.items()},"uncategorised_transaction_count":int((e.category=="Uncategorised").sum()),"valid_expense_rows":int(len(e)),"valid_income_rows":int(len(inc)),"synthetic_period_start":str(e.transaction_date.min().date()),"synthetic_period_end":str(e.transaction_date.max().date())}
    (report_dir/"kpis.json").write_text(json.dumps(kpis,indent=2),encoding="utf-8")
    # Chart 1: monthly net expense trend.
    fig,ax=plt.subplots(figsize=(10,5)); monthly.plot(ax=ax,marker="o",color="#276FBF"); ax.set(title="Monthly Net Expenses",xlabel="Month",ylabel="Net expenses (INR)"); ax.grid(axis="y",alpha=.25); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(chart_dir/"monthly_expense_trend.png",dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5)); cat.sort_values().plot(kind="barh",ax=ax,color="#35A07F"); ax.set(title="Net Expenses by Category",xlabel="Net expenses (INR)",ylabel="Category"); fig.tight_layout(); fig.savefig(chart_dir/"category_expenses.png",dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,5)); monthly_income.plot(ax=ax,marker="o",label="Income",color="#35A07F"); monthly.plot(ax=ax,marker="o",label="Net expenses",color="#D95D39"); ax.set(title="Monthly Income vs Net Expenses",xlabel="Month",ylabel="Amount (INR)"); ax.legend(); ax.grid(axis="y",alpha=.25); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(chart_dir/"income_vs_expenses.png",dpi=160); plt.close(fig)
    budget_actual["year_month"]=budget_actual.year.astype(str)+"-"+budget_actual.month.astype(str).str.zfill(2)
    pivot=budget_actual.groupby("year_month")[["allocated_budget","actual_net"]].sum().sort_index()
    fig,ax=plt.subplots(figsize=(10,5)); pivot.plot(kind="bar",ax=ax,color=["#A0AEC0","#805AD5"]); ax.set(title="Monthly Budget vs Net Actual",xlabel="Month",ylabel="Amount (INR)"); ax.legend(["Allocated budget","Net actual"]); fig.tight_layout(); fig.savefig(chart_dir/"budget_vs_actual.png",dpi=160); plt.close(fig)
    # Evidence-oriented narrative: calculated numbers only, explicitly scoped to synthetic data.
    month_max=monthly.idxmax() if len(monthly) else "n/a"; month_min=monthly.idxmin() if len(monthly) else "n/a"
    (report_dir/"insights_summary.md").write_text("# Calculated sample summary\n\nAll values below describe only the generated synthetic sample; they are not real-world financial findings.\n\n"+f"- Total income: INR {income:,.2f}.\n- Gross expenses: INR {exp_only:,.2f}; refunds: INR {refunds:,.2f}; net expenses: INR {net_exp:,.2f}.\n- Net savings (income minus net expenses): INR {income-net_exp:,.2f}.\n- Highest net expense category: {kpis['highest_spending_category']}.\n- Highest/lowest net expense month: {month_max} / {month_min}.\n- Budget breaches in the generated month/category grid: {kpis['budget_breach_count']}.\n- Uncategorised valid transactions: {kpis['uncategorised_transaction_count']}.\n",encoding="utf-8")
    return kpis
