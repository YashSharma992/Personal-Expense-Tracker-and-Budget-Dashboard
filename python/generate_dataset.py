"""Generate deterministic synthetic teaching data (no real personal data)."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261127
CATEGORIES = ["Food", "Groceries", "Transportation", "Shopping", "Education", "Healthcare", "Entertainment", "Utilities", "Rent", "Travel", "Other"]
PAYMENTS = ["UPI", "Cash", "Debit Card", "Credit Card", "Net Banking"]
MERCHANTS = {
    "Food": ["Cafe Metro", "Biryani House", "Fresh Bites"], "Groceries": ["Daily Mart", "Green Basket", "SuperMart"],
    "Transportation": ["City Metro", "RideNow", "Fuel Point"], "Shopping": ["Style Hub", "Electro World", "Market Square"],
    "Education": ["Campus Books", "Online Course Co", "Stationery Shop"], "Healthcare": ["Care Pharmacy", "City Clinic", "Health Plus"],
    "Entertainment": ["Cinema Square", "StreamFlix", "Game Zone"], "Utilities": ["Power Utility", "Water Board", "Internet Provider"],
    "Rent": ["Home Rent"], "Travel": ["Rail Connect", "Travel Desk", "Hotel Central"], "Other": ["General Store", "Local Services"]
}
DESCRIPTIONS = {"Food":"restaurant meal", "Groceries":"weekly grocery shopping", "Transportation":"metro commute", "Shopping":"clothing purchase", "Education":"course material", "Healthcare":"pharmacy purchase", "Entertainment":"movie ticket", "Utilities":"monthly electricity bill", "Rent":"monthly apartment rent", "Travel":"weekend trip booking", "Other":"general purchase"}

def generate(out_dir: Path = ROOT / "data" / "raw") -> None:
    rng = np.random.default_rng(SEED)
    out_dir.mkdir(parents=True, exist_ok=True)
    dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    expense_rows = []
    for i in range(1, 1041):
        category = str(rng.choice(CATEGORIES, p=[.13,.19,.12,.10,.06,.05,.08,.07,.05,.05,.10]))
        date = pd.Timestamp(rng.choice(dates))
        # Fixed explicit month-boundary rows are added below; ordinary rows are spread across the year.
        merchant = str(rng.choice(MERCHANTS[category]))
        amount = round(float(rng.lognormal(mean=4.1, sigma=.75)), 2)
        if category == "Rent": amount = round(float(rng.normal(14500, 450)), 2)
        tx_type = "Refund" if i in (79, 405, 812) else "Expense"
        desc = f"{DESCRIPTIONS[category]} - {merchant}"
        if i % 59 == 0: desc = f"unrecognized transaction ref {i}"
        cat_value = "" if i % 47 == 0 else category
        merchant_value = merchant.upper() if i % 73 == 0 else merchant
        expense_rows.append([f"E{i:05d}", date.strftime("%Y-%m-%d"), desc, merchant_value, amount, tx_type, cat_value, str(rng.choice(PAYMENTS)), "synthetic"])
    # Explicit boundary examples: first day and final day of the year.
    expense_rows.extend([
        ["E1041", "2025-02-01", "monthly grocery shopping", "Daily Mart", 850.00, "Expense", "Groceries", "UPI", "synthetic; first day of month"],
        ["E1042", "2025-03-31", "metro commute", "City Metro", 120.00, "Expense", "Transportation", "Cash", "synthetic; month end"],
        ["E1043", "2025-12-31", "restaurant meal", "Cafe Metro", 550.00, "Expense", "Food", "Credit Card", "synthetic; year end boundary"],
    ])
    # Intentional malformed examples. Every test row is marked so it cannot be mistaken for genuine activity.
    expense_rows.extend([
        ["E_BAD_MISSING_DESC", "2025-05-10", "", "Daily Mart", 120, "Expense", "Groceries", "UPI", "TEST_ERROR: missing description"],
        ["E_BAD_AMOUNT", "2025-05-11", "invalid amount test", "Care Pharmacy", -75, "Expense", "Healthcare", "Cash", "TEST_ERROR: negative amount"],
        ["E_BAD_DATE", "not-a-date", "invalid date test", "City Metro", 30, "Expense", "Transportation", "UPI", "TEST_ERROR: invalid date"],
        ["E_BAD_MISSING_AMOUNT", "2025-05-12", "missing amount test", "Cafe Metro", "", "Expense", "Food", "Cash", "TEST_ERROR: missing amount"],
        ["E_BAD_TYPE", "2025-05-13", "unknown transaction type", "Local Services", 40, "Transfer", "Other", "Cash", "TEST_ERROR: unsupported transaction type"],
    ])
    expenses = pd.DataFrame(expense_rows, columns=["transaction_id","transaction_date","description","merchant","amount","transaction_type","category","payment_method","notes"])
    # Exact duplicated record for duplicate handling demonstration.
    expenses = pd.concat([expenses, expenses.iloc[[9]]], ignore_index=True)
    expenses.loc[len(expenses)-1, "notes"] = "TEST_ERROR: intentional duplicate transaction_id E00010"
    expenses.to_csv(out_dir / "expenses.csv", index=False)

    income_rows=[]
    for i in range(1, 157):
        date = pd.Timestamp(rng.choice(dates))
        source, kind = ("Employer", "Salary") if i % 4 else ("Freelance Client", "Freelance")
        amount = round(float(rng.normal(42000 if kind == "Salary" else 6500, 5000 if kind == "Salary" else 2300)), 2)
        income_rows.append([f"I{i:04d}", date.strftime("%Y-%m-%d"), source, max(amount, 500), kind])
    income_rows.extend([
        ["I_BAD_DATE", "2025-14-02", "TEST_ERROR", 100, "Gift"],
        ["I_BAD_AMOUNT", "2025-06-14", "TEST_ERROR", -10, "Gift"],
    ])
    pd.DataFrame(income_rows, columns=["income_id","income_date","source","amount","income_type"]).to_csv(out_dir / "income.csv", index=False)

    budget_rows=[]
    monthly_base={"Food":5000,"Groceries":7000,"Transportation":3500,"Shopping":4500,"Education":3000,"Healthcare":2500,"Entertainment":2500,"Utilities":4000,"Rent":15000,"Travel":5000,"Other":3000}
    for month in range(1,13):
        for category in CATEGORIES:
            # Modest deterministic variation by month/category, rounded to whole INR.
            allocated = monthly_base[category] + ((month * 137 + CATEGORIES.index(category)*53) % 701) - 350
            budget_rows.append([f"B2025{month:02d}{CATEGORIES.index(category)+1:02d}", month, 2025, category, max(500, allocated)])
    pd.DataFrame(budget_rows, columns=["budget_id","month","year","category","allocated_budget"]).to_csv(out_dir / "budgets.csv", index=False)
    print(f"Wrote {len(expenses)} expenses, {len(income_rows)} income rows, and {len(budget_rows)} budgets to {out_dir}")

if __name__ == "__main__": generate()
