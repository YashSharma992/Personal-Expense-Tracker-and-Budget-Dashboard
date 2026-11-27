# Power BI DAX measures

Import cleaned expenses and income as separate facts, and budgets separately. Relate a marked `DimDate` to each fact on date; relate `DimCategory` to expenses and budgets; relate `DimPaymentMethod` only to expenses. Do **not** append income to expense rows or join raw facts to each other, which would multiply amounts.

```DAX
Gross Expenses = CALCULATE(SUM(FactExpenses[amount]), FactExpenses[transaction_type] = "Expense")
Total Refunds = CALCULATE(SUM(FactExpenses[amount]), FactExpenses[transaction_type] = "Refund")
Net Expenses = [Gross Expenses] - [Total Refunds]
Total Income = SUM(FactIncome[amount])
Net Savings = [Total Income] - [Net Expenses]
Allocated Budget = SUM(DimBudget[allocated_budget])
Remaining Budget = [Allocated Budget] - [Net Expenses]
Budget Utilisation % = DIVIDE([Net Expenses], [Allocated Budget])
Monthly Average Expenses = AVERAGEX(VALUES(DimDate[YearMonth]), [Net Expenses])
Previous Month Expenses = CALCULATE([Net Expenses], DATEADD(DimDate[Date], -1, MONTH))
Month-over-Month Growth % = DIVIDE([Net Expenses] - [Previous Month Expenses], [Previous Month Expenses])
Budget Breach Count = SUMX(CROSSJOIN(VALUES(DimDate[YearMonth]), VALUES(DimCategory[category_name])), IF(CALCULATE([Net Expenses]) > CALCULATE([Allocated Budget]), 1, 0))
```

- `Gross Expenses`: sums expense rows only.
- `Total Refunds`: sums positive refund magnitudes.
- `Net Expenses`: subtracts refunds from gross expenses.
- `Total Income`: sums the separate income fact.
- `Net Savings`: income minus net expenses.
- `Allocated Budget`: sums category budgets in current date/category filters.
- `Remaining Budget`: allocation less net expenses; negative means over budget.
- `Budget Utilisation %`: returns blank when no budget is in context.
- `Monthly Average Expenses`: averages visible year-month values.
- `Previous Month Expenses`: shifts date filter one calendar month back.
- `Month-over-Month Growth %`: blank when previous month is zero/blank.
- `Budget Breach Count`: iterates visible month/category pairs so a card counts each breach separately.

Format currency measures as INR and percentage measures as percentage. `YearMonth` must be unique by year (for example `2025-01`) for month-level measures.
