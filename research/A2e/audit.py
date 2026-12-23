"""Check inputs, charge arithmetic, table coverage and CPU receipts independently.

This does not compute DP states. A replay and proof review remain necessary.
"""
import csv
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from compare import signature

root = Path('experiments/E-A2e')
a, n = 1173, 300000


def read(name, digest):
    raw = (Path('data')/name).read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


def rows(name):
    with (root/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


s = read('santas_list_capacities.json',
         '1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f')['input']['capacities']
u = read('ub_a2b.json', 'efd2339af17f74f3f326f7c6da53c34665ce0ec49683e6964cf617c331457ca4')
v = read('santa_v14.json', '92bcaac968e045c4e2ddec5e376a47f62c58e578a0965d3275742feb3c656a25')
assert len(s) == n and all(x == 2 or 0 < x <= 100 and x % 5 == 0 for x in s)
cost = 10245623436


def check(groups, expected):
    assert sorted(i for g in groups for i in g) == list(range(n))
    assert all(sum(s[i] for i in g) <= 100 for g in groups)
    heads = set(map(max, groups))
    assert sum(i+4 for i in heads) == expected
    b = [0]*n
    mass = count = volume = 0
    tight = {n}
    for i in range(n-1, -1, -1):
        mass += s[i]
        count += i in heads
        b[i] = count - (mass+99)//100
        assert b[i] >= 0
        if 100*count == mass:
            tight.add(i)
        volume += ((mass+99)//100)*(1 if i else 4)
    assert volume == 10245575846 and volume + sum(b) + 3*b[0] == expected
    return heads, b, tight


h, b, tight = check(u, cost)
prior, _, oldtight = check(v, cost+40)
assert min(tight) == a and max(b) == 4
assert len(u) == 68247 and len([i for i in h if i < a]) == 269
assert sum(i+4 for i in h if i < a) == 154103
assert sum(s[:a]) == 26838 and sum(s[a:]) == 6797800
assert sorted((max(g),sum(s[i] for i in g)) for g in u if sum(s[i] for i in g)<100) == [
    (2,45),(17,95),(196,99),(738,99)]
assert json.loads((root/'check.json').read_text()) == dict(
    plan_sha256=sha256(Path('data/ub_a2b.json').read_bytes()).hexdigest(),
    data_sha256=sha256(Path('data/santas_list_capacities.json').read_bytes()).hexdigest(),
    n=n,W=100,L=3,groups=len(u),cost=cost,volume_lb=10245575846,total_size=sum(s))
print('inputs and head/suffix verified', len(tight)-1, 'nonempty tight suffixes')

controls = rows('calibration')
assert len(controls) == 52
for x, y, gain, threshold in [(0,a,3,0), (46405,46951,4,21), (59247,60098,6,22),
                              (111626,112541,16,23), (125713,126046,8,22), (202208,202753,3,37)]:
    assert {x,y} <= (tight & oldtight) | {0}
    changes = [(i+4)*((i in prior)-(i in h)) for i in range(x,y)]
    assert sum(changes) == gain
    tests = {int(r['allowance']):int(r['recovered']) for r in controls
             if (int(r['a']),int(r['b'])) == (x,y)}
    assert tests[threshold] == gain and (not threshold or tests[threshold-1] == 0)
    assert all(val == (gain if k >= threshold else 0) for k,val in tests.items())

# Complete and partial runs. All values below describe recorded rows.
# A partial minimum is never used as a final price.
tables = {}
def trajectory(name, delta, hi=n, end=0, width=0, merged=0, final_c=None):
    blocks = rows(name)
    tables[name] = blocks
    last_c = cuts = 0
    for r in blocks:
        lo = int(r['lo'])
        assert int(r['hi']) == hi and 0 < hi-lo <= 1000
        assert lo <= int(r['at']) < hi and 0 < int(r['peak']) <= int(r['rows'])
        assert int(r['dropped_E']) == 0
        if 'ceiling' in r:
            c = int(r['ceiling'])
            assert int(r['cuts']) >= cuts and int(r['min_delta']) <= c+1
            if name.startswith('split'):
                # J may rise by one only at a multiple of eight.
                if hi < n:
                    assert c <= last_c + (hi+7)//8 - (lo+7)//8
                if lo == 0:
                    assert c <= 0
            else:
                assert c <= last_c
            last_c, cuts = c, int(r['cuts'])
        hi = lo
    assert hi == end and int(blocks[-1]['min_delta']) == delta
    assert sum(int(r['dropped_D']) for r in blocks) == width
    assert sum(int(r.get('merges',0)) for r in blocks) == merged
    if final_c is not None:
        assert last_c == final_c
    print(name, 'through', hi, 'delta', delta, 'omitted', width, 'merged', merged)


trajectory('v14_0', -3, a)
trajectory('v14_5', -3, a)
trajectory('ub_0', 0)
trajectory('ub_12', 0)
trajectory('ub_32', 0, width=24)
trajectory('pairs2_ub_40', 0, width=95)
trajectory('full_40', 0, n-a)
trajectory('head_24', 0, a)
trajectory('pressure_full_36', 0, n-a, merged=89)
trajectory('cross', 0, merged=89)
trajectory('seed_ub_0', -56, end=268781)
trajectory('bound_full_40', -24, n-a, 169433, width=14)
trajectory('pk50000_ub_0', -104, end=250000, final_c=-70)
trajectory('k200000_ub_0', -471, end=23650, width=59, final_c=-435)
trajectory('k2000_ub_0', -6265, final_c=-6253)
trajectory('k2000_g40_ub_0', -4461, final_c=-4417)
trajectory('k50000_ub_0', -1099, final_c=-1080)
trajectory('mk400000_ub_0', -332, merged=627, final_c=-293)
for name,j,excess,minimum,ceiling in [('k50000_ub_0',1459,39,-1102,-1080),
                                     ('mk400000_ub_0',1502,43,-333,-293)]:
    r = next(t for t in tables[name] if int(t['lo']) == j)
    assert (int(r['min_delta']),int(r['ceiling'])) == (minimum,ceiling)
    assert sum(b[a:j]) == excess and -(a+4)+excess < minimum <= ceiling

split = rows('split20000')
sig = signature(root/'split20000.csv')
print('split summary',sig)
assert sig == dict(rows=4662310653,peak=1412903,merges=89,cuts=22824,terminal=0,J=0)
assert any(int(r['lo']) == 16000 for r in split)
trajectory('split20000',0,merged=89,final_c=0)
assert set(tables) | {'runs','calibration'} == {p.stem for p in root.glob('*.csv')}

receipts = rows('runs')
assert len(set(r['run'] for r in receipts)) == len(receipts)
assert [(r['run'],r['rc']) for r in receipts if int(r['rc'])] == [('adaptive1','1'),('tests','1')]
assert all(0 < Decimal(r['wall_s']) <= 300 for r in receipts)
cpu = sum(Decimal(r['cpu_s']) for r in receipts)
assert len(receipts) == 65 and cpu == Decimal('9243.4364') < 28800
assert sum(Decimal(r['cpu_s']) for r in receipts if r['run'].startswith('split20000-')) == Decimal('792.1367')
print('receipts',len(receipts),'CPU seconds',cpu,'remaining',28800-cpu)
