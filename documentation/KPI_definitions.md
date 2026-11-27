# KPI definitions

| KPI | Definition | Notes |
|---|---|---|
| Total Income | Sum of valid income amounts | All amounts positive |
| Gross Expenses | Sum of `Expense` amounts | Excludes refunds |
| Total Refunds | Sum of `Refund` amounts | Positive magnitudes |
| Net Expenses | Gross Expenses - Total Refunds | May be negative only if refunds exceed expense in filtered sample |
| Net Savings | Total Income - Net Expenses | Synthetic period total |
| Average Monthly Expenses | Mean monthly net expenses across observed months | Months with records; document filter context |
| Highest Spending Category | Category with largest net expense sum | Refunds subtract in category totals |
| Budget Utilisation % | Net expense / allocated budget × 100 | Blank if budget is zero/absent |
| Remaining Budget | Allocated budget - net expense | Negative means over budget |
| Budget Breaches | Count category-months where net expense > allocation | One breach per month/category |
| MoM Growth % | (Current month net - previous month net) / previous month net | Blank when prior month is zero/absent |
| Uncategorised Count | Count valid expense rows labelled `Uncategorised` | Excludes rejected records |
