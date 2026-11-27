"""Read project CSVs and enforce headers before transformations."""
from pathlib import Path
import pandas as pd

SCHEMAS = {
    "expenses": ["transaction_id","transaction_date","description","merchant","amount","transaction_type","category","payment_method","notes"],
    "income": ["income_id","income_date","source","amount","income_type"],
    "budgets": ["budget_id","month","year","category","allocated_budget"],
}

def read_inputs(raw_dir: Path):
    frames={}
    for name, columns in SCHEMAS.items():
        path=raw_dir / f"{name}.csv"
        frame=pd.read_csv(path, dtype=str, keep_default_na=False)
        missing=sorted(set(columns)-set(frame.columns))
        if missing: raise ValueError(f"{path.name} missing required columns: {missing}")
        frames[name]=frame[columns].copy()
    return frames
