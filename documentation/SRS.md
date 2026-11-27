# P3: Software Requirements Specification

## 1. Introduction

This SRS describes an academic personal expense analytics project. It accepts CSV inputs, flags data quality issues, computes budget and spending summaries, and provides database and dashboard assets.

## 2. Overall Description

### Intended users

Students evaluating the workflow and an individual reviewing household-style records.

### User characteristics

Users should know basic CSV/Excel use. Developers should know introductory Python and SQL; Oracle/Power BI setup is documented.

### Assumptions

Data represents one currency and a single household; dates are parseable; expense/refund magnitudes are positive; refunds reduce net expense; categories map to monthly budgets.

### Constraints

Oracle and Power BI Desktop may not be installed. Synthetic data is not evidence about real behavior. Desktop report authoring is a manual step.

## 3. Functional Requirements

| Requirement ID | Requirement Description | Priority |
|---|---|---|
| FR1 | Ingest expense, income, and budget CSV files and validate required columns. | High |
| FR2 | Categorise expenses using documented description rules and flag unresolved rows. | High |
| FR3 | Clean text, dates, amounts, and missing values while preserving raw inputs. | High |
| FR4 | Detect duplicate transaction IDs/records and retain traceable decisions. | High |
| FR5 | Handle refunds as positive refund magnitudes that reduce net expense. | High |
| FR6 | Validate actual monthly category spending against allocated budgets. | High |
| FR7 | Load dimensions and facts into Oracle with bind variables and transaction control. | Medium |
| FR8 | Provide analytical SQL views for monthly, category, and budget analysis. | Medium |
| FR9 | Support Power BI reporting through clean CSVs and documented measures. | Medium |
| FR10 | Reconcile Python and Oracle aggregate totals. | High |
| FR11 | Produce a data-quality log with issue, rule, and affected row count. | High |

## 4. Non-Functional Requirements

| Requirement ID | Requirement | Measurement / Verification |
|---|---|---|
| NFR1 | Reliability | Re-running the fixed-seed generator yields identical CSV contents. |
| NFR2 | Accuracy | Independent aggregate checks agree to INR 0.01. |
| NFR3 | Maintainability | Separate generator, cleaning, analysis, and database modules. |
| NFR4 | Usability | README gives a five-step setup and user-facing guides. |
| NFR5 | Performance | Process 1,500 expenses locally in under 30 seconds on evaluation hardware (target to measure). |
| NFR6 | Security | No credentials committed; loader reads environment variables and uses binds. |
| NFR7 | Reproducibility | Fixed random seed and documented assumptions/version requirements. |

## 5. Data Requirements

Expense columns: transaction ID/date, description, merchant, positive amount, transaction type, category, payment method, notes. Income columns: ID/date/source/positive amount/type. Budgets: ID/month/year/category/allocated amount. Raw examples include explicitly marked invalid cases; these cannot enter valid totals.

## 6. Acceptance Criteria

- All three raw CSVs have the documented headers and at least 12 months of records.
- Each raw row is either in clean output or reject output with source row lineage.
- All rejected/duplicate/missing/categorisation decisions are summarized in a quality log.
- Expense and refund sign convention is consistent in Python, Oracle, and DAX.
- Budget status matches expected outcomes in budget test cases.
- Monthly Python/Oracle totals match within INR 0.01 when Oracle is available.
- Power BI report provides the three specified pages and slicers when manually authored.
- Tests report actual pass/fail only when executed.
