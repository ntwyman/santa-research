"""Summarise A4b cert runs: per tag the final RESULT (or last CHECKPOINT), total
solver CPU (sum of the per-job csv cpu_s) and the maximum RSS over jobs.
Usage: python3 research/A4b/summarize.py OUT > table.csv"""
import csv, glob, os, re, sys
out = sys.argv[1]
w = csv.writer(sys.stdout)
w.writerow(['tag','status','min_delta','J0','M','cut','UB','LB','maxb','retained','peak','cutoffs','merges','dropped_E','dropped_big','seeds','jobs','cpu_s','max_rss_kib'])
for log in sorted(glob.glob(f'{out}/log/*.log')):
    tag = os.path.basename(log)[:-4]
    lines = [l for l in open(log) if l.startswith(('RESULT', 'CHECKPOINT'))]
    if not lines: continue
    last = lines[-1]
    f = dict(m.groups() for m in re.finditer(r'(\w+)=(\S+)', last))
    rss = max(int(m) for m in re.findall(r'rss_kib=(\d+)', ''.join(lines)) or [0])
    cpu = jobs = 0
    c = f'{out}/csv/{tag}.csv'
    if os.path.exists(c):
        for r in csv.DictReader(open(c)): cpu += float(r['cpu_s']); jobs += 1
    done = last.startswith('RESULT')
    w.writerow([tag, 'done' if done else 'partial', f.get('min_delta',''), f.get('J0', f.get('J','')), f.get('M', f.get('min_price','')),
                0 if done else f.get('cut'), f.get('FU',''), f.get('LB',''), f.get('maxb',''), f.get('retained'),
                f.get('peak'), f.get('cutoffs'), f.get('merges'), f.get('dropped_E'), f.get('dropped_big'), f.get('seeds',''),
                jobs, round(cpu, 2), rss])
