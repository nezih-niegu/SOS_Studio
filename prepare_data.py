"""Fetch the demo snapshot when absent and rebuild participant means."""
import csv, hashlib, io, statistics, urllib.request
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parent
p=root/'data/cardiac_dataset_classified.csv'
url='https://raw.githubusercontent.com/JesusWor/HealtHeartPredictionSystem/main/'+p.name
if p.exists():
    raw=p.read_bytes()
else:
    with urllib.request.urlopen(url,timeout=45) as response:
        raw=response.read(2000000)
if hashlib.sha256(raw).hexdigest()!='7b753764734613e1b81bf3fe45022bc2ddee8f7571757972480b7d10fdb2506a':
    raise SystemExit('Snapshot mismatch. Restore the original CSV before continuing.')
p.parent.mkdir(exist_ok=True)
if not p.exists():p.write_bytes(raw)
groups=defaultdict(list)
for r in csv.DictReader(io.StringIO(raw.decode())):
    key=r['record_id'].split('_')[0]
    if r['source']=='MIT-BIH' and key=='202':key='201'
    groups[r['source'],key].append(r)
with (root/'analysis/units.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['source','unit','hr_mean','spo2_mean','recordings'])
    for (s,k),rs in sorted(groups.items()):
        w.writerow([s,k,*[statistics.mean(float(r[c]) for r in rs) for c in ('hr_mean','spo2_mean')],len(rs)])
print('Verified cardiac snapshot and prepared',len(groups),'participants.')
