"""Run unittest cases, print per-case status, and persist actual results."""
import csv
import unittest
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))

class RecordingResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.records=[]
    def addSuccess(self,test):
        super().addSuccess(test); self.records.append((test.id(),"Assertions satisfied","PASS"))
    def addFailure(self,test,err):
        super().addFailure(test,err); self.records.append((test.id(),"Assertions satisfied","FAIL"))
    def addError(self,test,err):
        super().addError(test,err); self.records.append((test.id(),"Test execution completed without error","FAIL"))
    def addSkip(self,test,reason):
        super().addSkip(test,reason); self.records.append((test.id(),"External dependency available","SKIP: "+reason))

class RecordingRunner(unittest.TextTestRunner):
    resultclass=RecordingResult

if __name__=="__main__":
    suite=unittest.defaultTestLoader.discover(str(ROOT/"tests"),pattern="test_*.py")
    result=RecordingRunner(verbosity=2).run(suite)
    out=ROOT/"reports"/"test_results.csv"; out.parent.mkdir(exist_ok=True)
    with out.open("w",newline="",encoding="utf-8") as fp:
        writer=csv.writer(fp); writer.writerow(["test_case","expected_result","actual_result","status"])
        writer.writerows(result.records)
    print(f"Results saved to {out}")
    raise SystemExit(not result.wasSuccessful())
