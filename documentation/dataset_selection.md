# P4: Dataset investigation and selection

## Candidates

| Dataset | Source / direct link | Licence | Available fields | Advantages | Limitations / suitability |
|---|---|---|---|---|---|
| Mock Personal Finance Data | [Kaggle dataset listing](https://www.kaggle.com/datasets/ramyapintchy/personal-finance-data) | Listing reports MIT; verify the dataset page and included licence before redistribution | Date, transaction description, category, amount, type | Personal-finance framing and multi-year coverage | Publicly listed field names do not guarantee budgets, payment methods, or quality edge cases; useful for exploration, incomplete for this full brief |
| MoneyVis: Open Bank Transaction Data | [Paper](https://diglib.eg.org/handle/10.2312/evs.20231052); [read-only data link](https://tinyurl.com/y4e8yevn) | Paper is CC BY 4.0; verify terms for the separate data package before redistribution | Transaction date, transaction type, transaction description, debit or credit amount, remaining account balance; the paper describes over 6,500 transactions across seven years | Realistic transaction-level data with transaction categories described in the paper | Not organized as a household budget dataset; the data package's licence must be checked independently; category/budget fields may not match |
| IBM AML Data | [IBM AML-Data repository](https://github.com/IBM/AML-Data) | Data is CDLA-Sharing-1.0 (repository explicitly distinguishes it from code licence) | Transaction accounts, amounts, timestamps, transfer types and laundering labels | Structured and documented financial transactions | Designed for AML, not personal budgeting; labels and domain do not answer household budget questions |

## Selection

Use the local synthetic generator for this project. It directly provides the required transaction, income, and monthly budget schemas, deterministic repeatability, and clearly tagged test errors. No third-party records or private user records are included. Generator seed: `20261127`; period: 2025-01-01 through 2025-12-31. The project outputs are teaching data, not empirical evidence.

## Intentional test cases

The generator marks malformed expense/income inputs in `notes` or source fields; these include missing descriptions/amounts, invalid date, negative amount, unsupported type, and duplicate ID. Valid first-of-month/month-end records and refunds are separate valid transactions. The cleaning pipeline exports invalid/duplicate rows to `data/clean/rejected_records.csv` and retains valid refunds in cleaned expenses.
