"""Collect compact records without changing an active output or checkpoint."""
from pathlib import Path
import csv
from decimal import Decimal
import re

root=Path('experiments/E-A2g')
local=root/'local'
def write(path,rows):
    if not rows:return
    with path.open('w') as f:
        out=csv.DictWriter(f,fieldnames=list(dict.fromkeys(key for row in rows for key in row)),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

ledger=[]
for p in sorted(local.glob('*.log')):
    run=re.findall(r'^wall ([.0-9]+) CPU ([.0-9]+) rc (-?\d+)$',p.read_text(),re.M)
    if not run:
        print('active or unfinished',p.stem)
        continue
    assert len(run)==1
    wall,cpu,rc=run[0]
    ledger.append(dict(job=p.stem,cpu_s=cpu,wall_s=wall,rc=rc))
write(root/'runs.csv',ledger)
print('CPU receipts',len(ledger),'seconds',sum(Decimal(r['cpu_s']) for r in ledger))
for key,pat in [('upper','ub-*'),('h9','cert-*'),('r7','r7-*'),('tiny','tiny'),('official','official'),('resume','resume'),('mixed','mixed'),('constant','constant-*'),('strong','strong-*')]:
    batches=[]
    results=[]
    for p in sorted(local.glob(pat+'.csv')):
        rows=list(csv.DictReader(p.read_text().splitlines()))
        if p.stem.endswith('-values'):results.extend(rows)
        else:batches.extend(rows)
    write(root/(key+'.csv'),batches)
    if results:write(root/(key+'_values.csv'),results)
    print(key,len(batches),len(results))
