# Project status and evidence

Updated during initial project build. Source files and deterministic outputs are present in this repository.

| Area | Status | Evidence / limitation |
|---|---|---|
| P1-P3 definition | Complete | problem statement, synopsis, SRS |
| P4-P5 dataset and dictionary | Complete | generator, raw CSVs, selection notes, dictionary |
| P6 processing | Complete | cleaning modules, clean CSVs, quality/reject outputs |
| P7-P8 Oracle | Scripts provided | Oracle not available/connected for execution; no load/reconciliation claim |
| P9 analysis | Generated | KPI JSON and four charts from synthetic sample |
| P10 notebook | Provided | Static notebook; use local Python environment to run cells |
| P11 Streamlit | Not implemented | Optional app requires explicit request in original specification |
| P12-P14 reporting | Guides provided | Power BI Desktop report and Excel pivots require manual setup |
| P15 tests | Executed: 9 passed, 1 skipped | `reports/test_results.csv`; Oracle reconciliation skipped because credentials are not configured |
| P16-P17 docs | Initial versions provided | Final verified results may be updated after external DB/dashboard runs |
| P18 viva | Questions included in final report | Interactive question-by-question practice happens in conversation |
| P20 evaluation | Evidence checklist included | Review against actual installed project state |

The workspace started without a Git repository. Milestone commits record the project definition, implementation, and refreshed synthetic results.
