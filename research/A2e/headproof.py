"""Last-return bounds for the actual head. Stop at the first zero price."""
import sys
from grid import OUT, inputs, FIELDS, solve

s,g=inputs()
a=1173
head=[x for x in g if max(x)<a]
assert len(head)==269 and sum(max(x)+4 for x in head)==154103
assert sum(s[:a])==26838
FIELDS.extend(['origin','merges'])
for band in map(int,sys.argv[1:]):
    name=f'head_{band}'
    solve(name,s[:a],head,band,0,90)
    rows=(OUT/(name+'.csv')).read_text().splitlines()
    x=rows[-1].split(',')
    if int(x[1])!=0: break
    if int(x[2])==0 and all(r.split(',')[6:8]==['0','0'] for r in rows[1:]):
        print('head exact return test succeeded',band)
        break
