"""Separate adaptive price ceiling once pair waste is positive."""
import csv
import os
import shutil
from grid import solve, inputs, FIELDS, OUT

s,g=inputs()
FIELDS.extend(['origin','merges','ceiling','cuts'])
name='split'+os.environ['LIMIT']
path=OUT/(name+'.csv')
start=len(s)
if path.exists():
    with path.open() as f:
        start=int(list(csv.DictReader(f))[-1]['lo'])
if start==16000:
    for file in [path,path.with_suffix('.bin')]:
        shutil.copyfile(file,str(file)+'.at16000')
solve(name,s,g,36,16000 if start>16000 else 0,205)
