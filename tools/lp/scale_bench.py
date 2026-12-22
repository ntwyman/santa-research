"""Scaling probe (Q3): time one float pricing pass (numpy, as in colgen.Pricer) on the full
instance, and write two full-instance certificates for the independent checker:
  vol.cert.json   pi = 0, sigma = (L+1, 1, 1, ...)  -> must reproduce the volume LB exactly
  dense.cert.json pi_i = c_i * D * 4.3 / W (all positive), sigma = 1 -> timing of a dense exact pass
                  (its bound is whatever the checker reports; repaired by the Lagrangian term).
"""
import json, sys, time
import numpy as np
sys.path.insert(0, '/work/tools/lp')
from colgen import load, Pricer

c, W, L, sha = load(sys.argv[1], 0, False); out = sys.argv[2]; n = len(c)
pr = Pricer(c, W, L)
pi = np.array(c, dtype=float) * 4.3 / W; nu = np.arange(1, n + 1, dtype=float)
t = time.process_time(); rc = pr.run(pi, nu); dt = time.process_time() - t
t = time.process_time(); col = pr.column(int(np.argmin(rc))); dt2 = time.process_time() - t
print(json.dumps({'n': n, 'numpy_pricing_pass_cpu_s': round(dt, 2), 'one_traceback_cpu_s': round(dt2, 3),
                  'neg_rc': int((rc < -1e-9).sum())}))
D = 1000
json.dump(dict(data_sha256=sha, n=n, W=W, L=L, D=1, pi=[0] * n, sigma=[L + 1] + [1] * (n - 1)),
          open(out + '/vol.cert.json', 'w'))
json.dump(dict(data_sha256=sha, n=n, W=W, L=L, D=D, pi=[x * D * 43 // (10 * W) for x in c],
               sigma=[D * (L + 1)] + [D] * (n - 1)), open(out + '/dense.cert.json', 'w'))
