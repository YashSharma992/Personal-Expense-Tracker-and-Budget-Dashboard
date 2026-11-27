# Final Project Report (Initial implementation)

## 1. Abstract

This project implements an educational workflow for synthetic personal finance records. Python/Pandas validates and cleans CSV inputs, retains rejected rows with reasons, calculates financial measures, and produces charts. Oracle SQL/PLSQL implementation files and Power BI/Excel setup instructions support downstream storage and reporting. Database and desktop report execution remain environment-dependent.

## 2. Introduction

Manual transaction review becomes difficult as rows, merchants, categories, and time periods grow. A reproducible data pipeline can organize these details and make totals easier to inspect. This project uses synthetic records so it can include known test cases without exposing personal information.

## 3. Problem Statement

Managing personal finances is difficult when income, expenses, refunds, and budgets are recorded across different transactions and categories. Reviewing these records manually makes it hard to spot spending patterns, compare expenses with budgets, and calculate savings consistently. Python will clean and analyse transaction data, Oracle will store it reliably, and Power BI will present the results in interactive reports.

## 4. Objectives

The project targets automated categorisation of at least 95% of valid expenses, exact Python/Oracle monthly reconciliation, detection of all defined budget breaches, and interactive monthly/category reporting. These are proposed targets requiring tests; Oracle and Power BI results are not claimed without execution.

## 5. Dataset Description

The fixed-seed generator creates one synthetic year (2025), with expense, income, and category/month budget CSVs. It adds explicit invalid examples, duplicates, refunds, unrecognised descriptions, and date boundary records. See `documentation/dataset_selection.md` and `data/raw/`.

## 6. Data Cleaning and Quality

Required columns are checked; dates and positive amounts are validated; text formatting is normalized; duplicate IDs are exported; missing categories use keyword matching and unresolved items get an explicit flag. Invalid rows go to `rejected_records.csv`. Detailed issue counts are in `data/clean/data_quality_log.csv`.

## 7. Database Design

The schema uses date, category, and payment dimensions with expense and income facts, monthly category budgets, and budget status snapshots. Constraints, indexes, joins, and grain are described in `documentation/ER_diagram.md` and implemented in `oracle/`.

## 8. Implementation

The generator and pipeline are in `python/`. The analysis module calculates KPIs and writes four charts. The loader uses `python-oracledb`, environment credentials, and bind variables. Data is synthetic, and database loading requires Oracle access.

## 9. SQL and PL/SQL

The Oracle query set demonstrates joins, aggregates, CASE, subqueries, window functions, and LAG. The PL/SQL procedure calculates a monthly category actual and records whether it exceeds the allocation. Execute and validate using an Oracle instance before asserting database totals.

## 10. Power BI Dashboard

The planned report has Financial Overview, Category and Spending Analysis, and Budget and Financial Health pages. DAX measures and model steps are in `powerbi/`. A `.pbix` must be created manually in Power BI Desktop.

## 11. Results

The seeded synthetic run contains 1,055 valid expenses/refunds and 156 valid income rows. Calculated totals are INR 694,412.82 income, INR 682,923.71 gross expenses, INR 1,215.40 refunds, INR 681,708.31 net expenses, and INR 12,704.51 net savings. Average monthly net expenses are INR 56,809.03; the highest net expense category is Rent; annual budget utilisation is 85.43%; remaining budget is INR 117,663.76; and 34 category-month budget breaches were identified. Five valid expenses remain explicitly `Uncategorised`. These are values from the generated sample, not real household results. Four charts are in `reports/charts/`.

## 12. Insights and Recommendations

For this generated sample, the project flags 34 category-month budget breaches, so a dashboard review should begin with those category/month rows. Rent is the largest net spending category, while five valid records remain uncategorised and should be reviewed before relying on category comparisons. These are prompts for inspecting the sample only; they are not recommendations for a real person's finances.

## 13. Testing

The suite in `tests/test_pipeline.py` was executed with `python tests/run_tests.py`: 9 tests passed and the Oracle reconciliation test was skipped because Oracle credentials were not configured. The actual outcomes are in `reports/test_results.csv`. Oracle reconciliation and dashboard acceptance still need their external environments.

## 14. Limitations

The data is synthetic, rule-based categorisation can miss novel descriptions, the model assumes one currency, and Oracle/Power BI require manual setup. It is not financial advice or a production banking integration.

## 15. Conclusion

The deliverable provides a reproducible foundation across data generation, cleaning, analysis, database design, and dashboard planning. Final verification should include actual test execution, Oracle loading/reconciliation, and a saved Power BI report.

## 16. References

- [Kaggle Mock Personal Finance Data listing](https://www.kaggle.com/datasets/ramyapintchy/personal-finance-data)
- [MoneyVis transaction data paper](https://diglib.eg.org/handle/10.2312/evs.20231052)
- [IBM AML-Data repository and data licensing note](https://github.com/IBM/AML-Data)
- Python, Pandas, NumPy, Matplotlib, Oracle SQL, and Microsoft Power BI official documentation.
