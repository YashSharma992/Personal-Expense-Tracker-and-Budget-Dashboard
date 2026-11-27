# P2: Project synopsis

## 1. Problem

Manual tracking of income, purchases, refunds, and budgets makes it difficult to understand spending patterns and check whether category limits are exceeded. This project demonstrates a repeatable analytics workflow using synthetic transaction data.

## 2. Objectives

The project targets transparent expense categorisation, traceable data quality handling, reconciled Python and Oracle totals, reliable budget-breach checks, and interactive monthly/category reporting. Targets will be tested; they are not assumed achieved.

## 3. Scope (In Scope / Out of Scope)

**In Scope:** CSV ingestion, quality checks, categorisation, refunds, monthly category budgets, Oracle schema/queries, Python KPIs/charts, Power BI and Excel implementation instructions.

**Out of Scope:** Bank integration, financial advice, authentication, actual household data, production deployment, and a generated `.pbix` binary.

## 4. Data Source

Deterministic synthetic data generated locally with a fixed seed. Intentional invalid examples are labelled in `notes` and isolated to rejected output. See `documentation/dataset_selection.md`.

## 5. Tools

Python, Pandas, NumPy, Matplotlib, Oracle SQL/PLSQL, Power BI Desktop, Excel, Git.

## 6. Deliverables

Generator and CSV files, cleaning/analysis modules, quality logs, Oracle DDL/views/queries/procedure, notebook, DAX and Power BI guides, Excel guide, tests, reports, SRS, data dictionary, and final report.

## 7. Six-Week Plan

| Week | Activities | Expected deliverables |
|---|---|---|
| 1 | Define problem, objectives, questions, requirements | Problem statement, synopsis, SRS |
| 2 | Select and inspect data; generate reproducible records | Raw CSVs, dataset notes, dictionary |
| 3 | Implement validation, cleaning, categorisation, refund rules | Clean CSVs, rejects, quality log |
| 4 | Design Oracle model, load, build SQL and PL/SQL | DDL, loader, views, query outputs |
| 5 | Calculate KPIs, charts, notebook, validate totals | Analysis artifacts, reconciliation |
| 6 | Build Power BI/Excel report, test, document and evaluate | Dashboard, test evidence, final report |

## 8. Expected Outcome

A reproducible educational workflow that demonstrates how raw financial-like records can be validated, analysed, stored, and reported. Results are specific to synthetic data and should not be interpreted as real consumer insights.
