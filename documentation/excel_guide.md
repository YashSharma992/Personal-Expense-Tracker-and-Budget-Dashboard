# P14: Excel route

1. In Excel choose **Data → Get Data → From Text/CSV** for each file under `data/clean/`; choose UTF-8 and load each as a separate table.
2. For Power Query cleaning, use **Transform Data**; trim/clean text, set dates to Date and amounts to Decimal Number, and inspect errors before replacing. Keep a copy of raw query and load rejected rows separately.
3. Use **Home → Remove Rows → Remove Duplicates** on ID only after retaining/exporting the duplicate rows and their reason.
4. Create PivotTables from cleaned data: month/category sums for expenses/refunds, month sums for income, and category/month budget comparison.
5. Insert PivotCharts; add Year, Month, Category, and Payment Method slicers; connect slicers to relevant pivots via **Report Connections**. Use a separate dashboard worksheet.

Example formulas (Excel table names `Expenses`, `Income`, `Budgets`):

```excel
=SUMIFS(Expenses[amount],Expenses[transaction_type],"Expense")
=SUMIFS(Expenses[amount],Expenses[transaction_type],"Refund")
=SUMIFS(Expenses[amount],Expenses[transaction_type],"Expense")-SUMIFS(Expenses[amount],Expenses[transaction_type],"Refund")
=SUMIFS(Expenses[amount],Expenses[transaction_date],">="&A2,Expenses[transaction_date],"<"&EDATE(A2,1),Expenses[transaction_type],"Expense")-SUMIFS(Expenses[amount],Expenses[transaction_date],">="&A2,Expenses[transaction_date],"<"&EDATE(A2,1),Expenses[transaction_type],"Refund")
=SUMIFS(Expenses[amount],Expenses[category],A2,Expenses[transaction_type],"Expense")-SUMIFS(Expenses[amount],Expenses[category],A2,Expenses[transaction_type],"Refund")
=SUMIFS(Expenses[amount],Expenses[category],A2,Expenses[transaction_date],">="&DATE(B2,C2,1),Expenses[transaction_date],"<"&EDATE(DATE(B2,C2,1),1),Expenses[transaction_type],"Expense")-SUMIFS(Expenses[amount],Expenses[category],A2,Expenses[transaction_date],">="&DATE(B2,C2,1),Expenses[transaction_date],"<"&EDATE(DATE(B2,C2,1),1),Expenses[transaction_type],"Refund")-SUMIFS(Budgets[allocated_budget],Budgets[category],A2,Budgets[year],B2,Budgets[month],C2)
```

The formulas compare positive expense/refund magnitudes consistently with the Python definitions.
