"""Run cleaning and analysis; generator is a separate explicit step."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from python.data_cleaning import clean
from python.analysis import analyse

if __name__=="__main__":
    clean(ROOT/"data"/"raw",ROOT/"data"/"clean",ROOT/"reports")
    result=analyse(ROOT/"data"/"clean",ROOT/"reports")
    print(f"Pipeline complete. Valid expenses={result['valid_expense_rows']}; rejects are in data/clean/rejected_records.csv")
