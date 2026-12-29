import studio,xml.etree.ElementTree as ET
from pathlib import Path
a=studio.analyse(studio.body)
assert len(a['table'])==31 and len(a['charts'])==4
charts=[ET.fromstring(c['svg']) for c in a['charts']]
def counts(chart):
    return sum(int(t.text.split(': ')[-1]) for t in chart.findall('.//{*}rect/{*}title'))
assert counts(charts[0])==counts(charts[3])==60
assert len(charts[1].findall('{*}circle'))==60
assert len(charts[2].findall('.//{*}rect/{*}title'))==2
series=studio.analyse('proc sgplot data=cardiac;series x=edad y=hr_mean / group=source;run;')
assert len(series['charts'])==1
for block in studio.body.strip().split('\n\n')[3:]:
    assert len(studio.analyse(block)['charts'])==1
print('PASS: cohort totals, scatter points, box groups, series and templates')
