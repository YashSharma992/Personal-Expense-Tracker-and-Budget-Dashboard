"""Traceable CSV cleaning. Every input row becomes valid output or a reject."""
from pathlib import Path
import pandas as pd
from python.data_ingestion import read_inputs
from python.expense_categorisation import categorise

def clean(raw_dir: Path, clean_dir: Path, report_dir: Path):
    clean_dir.mkdir(parents=True, exist_ok=True); report_dir.mkdir(parents=True, exist_ok=True)
    source=read_inputs(raw_dir); log=[]; rejects=[]; uncategorised=[]
    def record(issue, rule, rows):
        if rows: log.append({"issue":issue,"rule_applied":rule,"rows_affected":int(rows)})
    expenses=source["expenses"].copy(); expenses["raw_row_number"]=range(2,len(expenses)+2)
    expenses["transaction_date_parsed"]=pd.to_datetime(expenses.transaction_date, errors="coerce")
    expenses["amount_parsed"]=pd.to_numeric(expenses.amount, errors="coerce")
    expenses["merchant"]=expenses.merchant.str.strip().str.replace(r"\s+"," ",regex=True).str.title()
    expenses["description"]=expenses.description.str.strip().str.replace(r"\s+"," ",regex=True)
    expenses["payment_method"]=expenses.payment_method.str.strip().str.title().replace({"Upi":"UPI"})
    # Normalize text without altering category meaning.
    expenses["transaction_type"]=expenses.transaction_type.str.strip().str.title()
    reasons=[]
    for row in expenses.itertuples():
        errs=[]
        if not row.transaction_id.strip(): errs.append("missing_transaction_id")
        if not row.description.strip(): errs.append("missing_description")
        if pd.isna(row.transaction_date_parsed): errs.append("invalid_date")
        if pd.isna(row.amount_parsed) or row.amount_parsed <= 0: errs.append("invalid_amount")
        if row.transaction_type not in ("Expense","Refund"): errs.append("unsupported_transaction_type")
        reasons.append(";".join(errs))
    expenses["rejection_reason"]=reasons
    invalid_expense_count=(expenses.rejection_reason!="").sum()
    # Duplicate IDs are kept once as canonical and the later row is explicitly rejected.
    duplicate=expenses.duplicated("transaction_id",keep="first")
    expenses.loc[duplicate & (expenses.rejection_reason==""),"rejection_reason"]="duplicate_transaction_id"
    record("Invalid or incomplete expense rows","Reject when ID/description/date/positive amount/type is invalid; preserve row in rejected_records.csv",invalid_expense_count)
    record("Duplicate expense IDs","Keep first occurrence; reject later occurrence with duplicate reason",duplicate.sum())
    bad=expenses[expenses.rejection_reason!=""].copy()
    for row in bad.itertuples(): rejects.append({"source_file":"expenses.csv","raw_row_number":row.raw_row_number,"record_id":row.transaction_id,"rejection_reason":row.rejection_reason,"raw_record":" | ".join(str(getattr(row,c)) for c in ["transaction_date","description","merchant","amount","transaction_type","category","payment_method","notes"])})
    valid=expenses[expenses.rejection_reason==""].copy()
    valid["transaction_date"]=valid.transaction_date_parsed.dt.strftime("%Y-%m-%d")
    valid["amount"]=valid.amount_parsed.round(2)
    missing_category=valid.category.str.strip().eq("")
    valid.loc[missing_category,"category"]=[categorise(d,m) for d,m in zip(valid.loc[missing_category,"description"],valid.loc[missing_category,"merchant"])]
    record("Missing categories","Infer using documented description/merchant keyword rules; unresolved rows remain Uncategorised",missing_category.sum())
    unknown=valid.category.str.strip().eq("") | valid.category.eq("Uncategorised")
    for row in valid[unknown].itertuples(): uncategorised.append({"transaction_id":row.transaction_id,"transaction_date":row.transaction_date,"description":row.description,"merchant":row.merchant,"amount":row.amount,"raw_row_number":row.raw_row_number})
    record("Uncategorised transactions","Keep valid transaction with explicit Uncategorised category and export for review",unknown.sum())
    valid["source_file"]="expenses.csv"
    valid=valid[["transaction_id","transaction_date","description","merchant","amount","transaction_type","category","payment_method","notes","raw_row_number","source_file"]]
    valid.to_csv(clean_dir/"cleaned_expenses.csv",index=False)

    inc=source["income"].copy(); inc["raw_row_number"]=range(2,len(inc)+2)
    inc["date_parsed"]=pd.to_datetime(inc.income_date,errors="coerce"); inc["amount_parsed"]=pd.to_numeric(inc.amount,errors="coerce")
    inc["rejection_reason"]=""
    inc.loc[inc.income_id.str.strip().eq(""),"rejection_reason"]="missing_income_id"
    inc.loc[inc.source.str.strip().eq(""),"rejection_reason"]="missing_source"
    inc.loc[inc.date_parsed.isna(),"rejection_reason"]="invalid_date"
    inc.loc[inc.amount_parsed.isna() | (inc.amount_parsed<=0),"rejection_reason"]="invalid_amount"
    dupe=inc.duplicated("income_id",keep="first"); inc.loc[dupe & (inc.rejection_reason==""),"rejection_reason"]="duplicate_income_id"
    record("Invalid income rows","Reject rows without ID/source, valid date, or positive amount",(inc.rejection_reason!="").sum())
    for row in inc[inc.rejection_reason!=""].itertuples(): rejects.append({"source_file":"income.csv","raw_row_number":row.raw_row_number,"record_id":row.income_id,"rejection_reason":row.rejection_reason,"raw_record":" | ".join([row.income_date,row.source,row.amount,row.income_type])})
    inc=inc[inc.rejection_reason==""].copy(); inc["income_date"]=inc.date_parsed.dt.strftime("%Y-%m-%d"); inc["amount"]=inc.amount_parsed.round(2); inc["source_file"]="income.csv"
    inc[["income_id","income_date","source","amount","income_type","raw_row_number","source_file"]].to_csv(clean_dir/"cleaned_income.csv",index=False)

    budgets=source["budgets"].copy(); budgets["raw_row_number"]=range(2,len(budgets)+2)
    budgets["month_n"]=pd.to_numeric(budgets.month,errors="coerce"); budgets["year_n"]=pd.to_numeric(budgets.year,errors="coerce"); budgets["amount_n"]=pd.to_numeric(budgets.allocated_budget,errors="coerce")
    bad_budget=budgets.budget_id.str.strip().eq("") | budgets.month_n.isna() | ~budgets.month_n.between(1,12) | budgets.year_n.isna() | budgets.amount_n.isna() | (budgets.amount_n<=0) | budgets.category.str.strip().eq("")
    record("Invalid budget rows","Require ID, month 1-12, year, category, and positive allocated budget",bad_budget.sum())
    for row in budgets[bad_budget].itertuples(): rejects.append({"source_file":"budgets.csv","raw_row_number":row.raw_row_number,"record_id":row.budget_id,"rejection_reason":"invalid_budget_fields","raw_record":" | ".join([row.month,row.year,row.category,row.allocated_budget])})
    budgets=budgets[~bad_budget].copy(); budgets["month"]=budgets.month_n.astype(int); budgets["year"]=budgets.year_n.astype(int); budgets["allocated_budget"]=budgets.amount_n.round(2); budgets["source_file"]="budgets.csv"
    budgets[["budget_id","month","year","category","allocated_budget","raw_row_number","source_file"]].to_csv(clean_dir/"cleaned_budgets.csv",index=False)
    pd.DataFrame(rejects,columns=["source_file","raw_row_number","record_id","rejection_reason","raw_record"]).to_csv(clean_dir/"rejected_records.csv",index=False)
    pd.DataFrame(uncategorised,columns=["transaction_id","transaction_date","description","merchant","amount","raw_row_number"]).to_csv(clean_dir/"uncategorised_transactions.csv",index=False)
    pd.DataFrame(log,columns=["issue","rule_applied","rows_affected"]).to_csv(clean_dir/"data_quality_log.csv",index=False)
    pd.DataFrame(log,columns=["issue","rule_applied","rows_affected"]).to_csv(report_dir/"data_quality_log.csv",index=False)
    return {"expenses":valid,"income":inc,"budgets":budgets,"reject_count":len(rejects)}
