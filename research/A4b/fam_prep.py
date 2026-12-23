"""Generate a family instance, run my beam, check the plan, write cert input + args.
Usage (repo root, container): python3 research/A4b/fam_prep.py BEAM OUT FAMILY N SEED K"""
import json, subprocess, sys, time
sys.path.insert(0, 'research/A4b')
from families import gen
from check_any import check
BEAM, OUT, fam, n, seed, K = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
s, W, L = gen(fam, n, seed)
tag = f'{fam}-{n}-{seed}'
inp = f"{n}\n{' '.join(map(str, s))}\n"
open(f'{OUT}/inst/{tag}.txt', 'w').write(inp)
pb = min(3000, n)
b = subprocess.run([BEAM, '--W', str(W), '--L', str(L), '--K', K, '--E', '250', '--D', '5000', '--pairs-below', str(pb)],
                   input=inp, capture_output=True, text=True, check=True)
g = json.loads(b.stdout)
json.dump(g, open(f'{OUT}/plans/{tag}.plan', 'w'), separators=(',', ':'))
c = check(s, g, W, L)
E = max(14, c['max_b'] + 4)
open(f'{OUT}/in/{tag}.in', 'w').write(inp + f"{len(g)}\n{' '.join(str(max(x)) for x in g)}\n")
open(f'{OUT}/in/{tag}.args', 'w').write(f'--W {W} --L {L} --E {E}\n')
print(json.dumps(dict(tag=tag, E=E, beam=b.stderr.strip(), **c)))
