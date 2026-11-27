# Personal Expense Tracker and Budget Dashboard

An educational analytics project that turns transaction files into traceable cleaned data, Oracle reporting tables, Python KPIs, and a Power BI dashboard plan. The included records are **synthetic** and must not be presented as evidence of real household behavior.

## Problem statement

Managing personal finances is difficult when income, expenses, refunds, and budgets are recorded across different transactions and categories. Reviewing these records manually makes it hard to spot spending patterns, compare expenses with budgets, and calculate savings consistently. Python will clean and analyse transaction data, Oracle will store it reliably, and Power BI will present the results in interactive reports.

## Objectives

- Categorise at least 95% of valid expense transactions automatically; explicitly flag the remainder.
- Reconcile monthly expense totals between Python and Oracle with zero unexplained difference.
- Detect every budget breach in defined test cases.
- Provide interactive monthly and category-wise analysis in Power BI.

These are proposed targets, not claims of achievement. See [tests](tests/test_pipeline.py) and [project status](documentation/project_status.md).

## Technology

Python, Pandas, NumPy, Matplotlib, Oracle SQL/PLSQL, Power BI Desktop, Excel, Git.

## Features and architecture

```text
fixed-seed generator -> data/raw -> validation/cleaning -> data/clean -> KPIs/charts/reports
                                                   \-> Oracle dimensions/facts/views/PLSQL
data/clean -> Power BI model and Excel cross-checks (manual Desktop setup)
```

Cleaning never deletes rejected records: each has its raw row number, source, and reason. Valid transaction amounts are stored as positive magnitudes; `transaction_type` distinguishes `Expense` from `Refund`; net expenses equal expense magnitudes less refunds. See [architecture](documentation/architecture.md), [data dictionary](documentation/data_dictionary.md), and [ER design](documentation/ER_diagram.md).

## Dataset source

No third-party personal data is bundled. A fixed-seed local generator creates a 12-month teaching dataset, including explicit quality edge cases. Candidate public sources and limitations are recorded in [dataset selection](documentation/dataset_selection.md). Synthetic records are for pipeline demonstration only.

## Folder structure

```text
data/raw/ data/clean/ python/ oracle/ notebooks/ powerbi/ app/ reports/ documentation/ tests/
```

## How to run in five steps

1. Create a virtual environment and install `requirements.txt`.
2. Run `python python/generate_dataset.py` to write reproducible inputs to `data/raw/`.
3. Run `python python/main.py` to clean, log quality issues, and produce KPI/chart outputs.
4. Configure Oracle credentials from `.env.example`; run SQL files in numeric order and optionally `python python/database_loader.py`.
5. Run `python tests/run_tests.py` to execute checks and record results; follow [Power BI setup](powerbi/dashboard_guide.md) to build the report in Power BI Desktop. A `.pbix` is not included because it must be authored in Desktop.

## KPIs, cleaning, and database

Definitions and sign conventions: [KPI definitions](documentation/KPI_definitions.md). Cleaning rules: [data processing guide](documentation/data_processing.md). Oracle uses two transaction facts, shared date/category dimensions, payment method for expenses, and monthly category budgets. SQL views/queries and a PL/SQL budget check are provided in `oracle/`.

## Power BI and Excel

Click-by-click model, DAX, visuals, and slicer guidance: [Power BI guide](powerbi/dashboard_guide.md), [DAX measures](powerbi/dax_measures.md). Excel Power Query/PivotTable route and reconciliation formulas: [Excel guide](documentation/excel_guide.md).

## Screenshots and results

Charts are generated at `reports/charts/`. Power BI screenshots should be added after a student creates the report. The current deterministic synthetic run produced INR 5,146,850.33 income, INR 803,367.02 net expenses, INR 4,343,483.31 net savings, and 12 monthly category budget breaches. These figures describe only generated sample records; see `reports/kpis.json`, `reports/data_quality_log.csv`, and `reports/insights_summary.md` for definitions/context.

## Testing

Automated test cases are in `tests/test_pipeline.py`; run them with `python tests/run_tests.py`. Oracle reconciliation requires an Oracle instance and credentials and is explicitly skipped when unavailable. Results are written to `reports/test_results.csv`.

## Assumptions and limitations

- One currency (INR) and one household; dates use ISO format.
- Synthetic data is not representative of actual financial behavior.
- Description matching is a transparent rule-based baseline, not a trained model.
- Power BI Desktop and Oracle are external dependencies; the guides/scripts are supplied, but no external application execution is claimed.
- Budget is monthly per category; expense and refund amounts are entered as positive magnitudes.

## AI use disclosure

AI assistance was used to draft project code and documentation. Dataset records are generated locally by the documented script. The student should review, understand, and adapt the work and disclose assistance according to college rules.

## Future enhancements

Add user-uploaded CSV mapping, multi-currency conversion, authentication, forecast models, and verified live Oracle/Power BI integration.
