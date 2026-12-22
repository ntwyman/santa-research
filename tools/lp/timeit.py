"""Run a command and report child CPU/wall (container has no /usr/bin/time)."""
import resource, subprocess, sys, time
t = time.time(); p = subprocess.run(sys.argv[1:]); r = resource.getrusage(resource.RUSAGE_CHILDREN)
print(f'[timeit] cpu_user_s={r.ru_utime:.1f} wall_s={time.time()-t:.1f} exit={p.returncode}', file=sys.stderr)
sys.exit(p.returncode)
