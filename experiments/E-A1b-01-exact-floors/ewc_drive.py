import subprocess, resource, time, sys, json
subprocess.run('clang++ -O3 -std=c++17 /work/exact_window.cpp -o /tmp/ew', shell=True, check=True)
for j in sys.argv[1:]:
    f, low, U, em, ul = j.split(',')
    t = time.time()
    p = subprocess.run(['/tmp/ew', low, U, em, ul], stdin=open(f'/work/{f}'), capture_output=True, text=True)
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    print(f, p.stdout.strip(), 'rc', p.returncode, p.stderr.strip()[-200:], 'wall', round(time.time()-t, 1), 'cumCPU', round(r.ru_utime+r.ru_stime, 1), 'maxrssMB', r.ru_maxrss//1024, flush=True)
