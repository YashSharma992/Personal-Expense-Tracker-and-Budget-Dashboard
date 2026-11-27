# P12-P13: Power BI Desktop model and report guide

## Load and model

1. In Power BI Desktop choose **Home → Get data → Text/CSV**; load `cleaned_expenses.csv`, `cleaned_income.csv`, and `cleaned_budgets.csv` from `data/clean/`.
2. In Power Query set both transaction dates to **Date**, amounts to **Decimal Number**, month/year and raw row number to **Whole Number**, and IDs/categories to **Text**. Choose **Close & Apply**.
3. Choose **Modeling → New table** and create `DimDate` with a continuous date range, including the budget month starts:

   ```DAX
   DimDate =
   VAR AllDates = UNION(
       SELECTCOLUMNS(FactExpenses, "D", FactExpenses[transaction_date]),
       SELECTCOLUMNS(FactIncome, "D", FactIncome[income_date]),
       SELECTCOLUMNS(DimBudget, "D", DATE(DimBudget[year], DimBudget[month], 1))
   )
   RETURN ADDCOLUMNS(
       CALENDAR(MINX(AllDates, [D]), MAXX(AllDates, [D])),
       "Year", YEAR([Date]), "Month Number", MONTH([Date]),
       "Month Name", FORMAT([Date], "MMM"), "YearMonth", FORMAT([Date], "yyyy-MM")
   )
   ```

4. Choose **Modeling → New table** to create dimensions from the imported categories and payment methods:

   ```DAX
   DimCategory = DISTINCT(UNION(
       SELECTCOLUMNS(FactExpenses, "category_name", FactExpenses[category]),
       SELECTCOLUMNS(DimBudget, "category_name", DimBudget[category])
   ))
   DimPaymentMethod = DISTINCT(SELECTCOLUMNS(FactExpenses, "payment_method", FactExpenses[payment_method]))
   ```

   In **Model view**, create one-to-many, single-direction relationships: DimDate→FactExpenses, DimDate→FactIncome, DimDate→DimBudget; DimCategory→FactExpenses and DimCategory→DimBudget; DimPaymentMethod→FactExpenses. Keep income and expense facts separate.
5. Select DimDate and choose **Table tools → Mark as date table**, selecting its Date column. Confirm no duplicate or missing calendar days.
6. Select `DimDate[Month Name]`, choose **Column tools → Sort by column → Month Number**. Keep `YearMonth` in YYYY-MM format for chronological sorting.
7. Check relationships are active and dimension keys unique. A budget row's date is the first day of its month; use YearMonth/month context to compare a monthly allocation.
8. Add measures from `dax_measures.md`; validate totals against `reports/kpis.json` using the same date filters.

## Three-page report design

### Page 1 — Financial Overview

Cards: Total Income, Net Expenses, Net Savings, Remaining Budget. Line chart: monthly income and net expenses. Donut/bar: net expense category distribution. Add a monthly comparison visual.

### Page 2 — Category and Spending Analysis

Bar: net expense by category. Bar: top merchants by net amount. Column: payment method amount. Matrix/heatmap: month by category. Add category slicer.

### Page 3 — Budget and Financial Health

Clustered bars: allocation vs net actual by category and month. KPI/gauge: budget utilisation. Table with conditional formatting for breach and remaining budget. Include refund amount/count. Configure drill-through to a transaction-detail page/table using transaction ID, date, description, merchant, type, category, payment, and amount.

## Shared filters and visual style

Add Year, Month, Category, and Payment Method slicers; use **View → Sync slicers** across pages. Use one consistent palette (navy for income, teal for allocations, coral for expenses/breaches, violet for refunds), readable INR formatting, descriptive titles, and restrained gridlines. Avoid pie charts with many categories and avoid mixing gross and net without labels.

Power BI Desktop is required to create and save `dashboard.pbix`; this repository provides implementation guidance and DAX, not a falsely claimed binary.
