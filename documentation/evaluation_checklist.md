# P20: Evidence-based evaluation checklist

| Requirement | Status | Evidence | Recommended correction / next verification |
|---|---|---|---|
| Problem statement | Complete | `problem_statement.md` | Review against final scope |
| Synopsis and six-week plan | Complete | `synopsis.md` | Update schedule to actual dates if required |
| SRS | Complete | `SRS.md` | Refine performance target after measuring target hardware |
| Dataset and dictionary | Complete | `dataset_selection.md`, `data_dictionary.md`, generator | Confirm external dataset licence before reuse |
| Data cleaning | Implemented | `python/data_cleaning.py`, clean/reject outputs | Inspect generated rejection reasons during review |
| Oracle schema | Scripts provided | `oracle/01_create_tables.sql` | Execute on Oracle and capture schema evidence |
| PL/SQL procedure | Script provided | `oracle/06_plsql_budget_check.sql` | Execute and compare to Python breach grid |
| Analytical queries | Scripts provided | `oracle/05_analytical_queries.sql` | Run and export actual Oracle results |
| Python analysis | Generated | `reports/kpis.json`, `reports/charts/` | Regenerate after any source data change |
| Notebook | Provided | `notebooks/expense_analysis.ipynb` | Run all cells from project root and capture outputs |
| Power BI dashboard | Needs implementation | Power BI guide and DAX files | Create/save PBIX and screenshots in Desktop |
| Excel cross-checks | Guide provided | `documentation/excel_guide.md` | Build workbook and compare pivot totals |
| Automated tests | Needs Improvement | `reports/test_results.csv`: 9 passed, 1 skipped (Oracle credentials unavailable) | Configure Oracle and rerun reconciliation checks |
| README | Complete initial draft | `README.md` | Add verified Oracle/PBI evidence after execution |
| Final report | Initial draft | `final_report.md` | Replace pending statements after all environments are verified |
| GitHub repository | Not configured | Workspace was not a Git repository initially | Initialize, review, commit meaningful milestones, then publish only if desired |

No overall quality score is assigned because the Oracle and Power BI deliverables have not been executed or independently reconciled.
