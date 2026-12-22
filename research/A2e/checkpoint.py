"""Archive finished run receipts and every flushed 1k progress line."""
from decimal import Decimal
import csv
from pathlib import Path
import re

p=Path('experiments/E-A2e')
d=p/'local'
runs=[]
for f in sorted(d.glob('*.log')):
    m=re.findall(r'^wall ([.\d]+) CPU ([.\d]+) rc (-?\d+)$', f.read_text(),re.M)
    if m:
        assert len(m)==1
        runs.append((f.stem,*m[0]))
    else:
        print('untimed or active',f.stem)
with (p/'runs.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['run','wall_s','cpu_s','rc'])
    w.writerows(runs)
s=sum(Decimal(r[2]) for r in runs)
print('recorded CPU seconds',s,'remaining',28800-s)
for f in sorted(d.glob('*.csv')):
    data=f.read_bytes()
    data=data[:data.rfind(b'\n')+1]
    if data:
        dest=p/f.name
        if dest.exists(): assert data.startswith(dest.read_bytes())
        dest.write_bytes(data)
        print(f.stem,len(data.splitlines())-1,data.splitlines()[-1][:32])
