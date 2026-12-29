"""Independent reference for the supplied snapshot and SOS.sas only."""
import csv, sys, math, statistics, hashlib
from collections import Counter
from pathlib import Path

def require(condition, message):
    if not condition:
        raise ValueError(message)

path = Path("data/cardiac_dataset_classified.csv")
require(hashlib.sha256(path.read_bytes()).hexdigest() ==
        "7b753764734613e1b81bf3fe45022bc2ddee8f7571757972480b7d10fdb2506a",
        "CSV changed. Review the snapshot before updating reference tests.")
with path.open(encoding="utf8", newline="") as f:
    data = list(csv.DictReader(f))
require(Counter(r["source"] for r in data) == {"PTB":30, "MIT-BIH":30}, "Unexpected cohort")
require(len({(r["source"],r["record_id"]) for r in data})==60,"Duplicate recording")
expected = {}
for g in ["ALL","PTB","MIT-BIH"]:
    for k in ["hr_mean","spo2_mean","num_problemas"]:
        x = [float(r[k]) for r in data if g=="ALL" or r["source"]==g]
        expected["means",g,k,""] = dict(n=len(x),nmiss=0,mean=statistics.mean(x),
            std=statistics.stdev(x),min=min(x),max=max(x))
for k in ("source problema_principal severidad_maxima num_problemas tiene_bradicardia "
          "tiene_taquicardia tiene_arritmia tiene_hipoxemia").split():
    for value,n in Counter(r[k] for r in data).items():
        expected["freq","ALL",k,value] = dict(n=n,percent=100*n/len(data))
count = len(expected)
with open(sys.argv[1], newline="") as f:
    for row in csv.DictReader(f):
        key = tuple(row[k] for k in ["procedure","group","variable","level"])
        for k,v in expected.pop(key).items():
            require(math.isclose(float(row[k]),v,abs_tol=1e-9,rel_tol=1e-9), (key,k))
require(not expected, "Missing results")
print(f"PASS | 60 recordings | {count} summary rows", file=sys.stderr)
