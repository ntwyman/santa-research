import subprocess, resource, time, sys, os
subprocess.run('clang++ -O3 -std=c++17 /work/exact_window.cpp -o /tmp/ew', shell=True, check=True)
for j in sys.argv[1:]:
    a, U, em = j.split(',')
    t = time.time()
    import os; e=dict(os.environ); e['EW_BEAM']=sys.argv[0] and os.environ.get('B','0'); p = subprocess.run(['/tmp/ew', a, U, em], stdin=open('/work/full.txt'), capture_output=True, text=True, env=e)
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    print(p.stdout.strip(), 'rc', p.returncode, p.stderr.strip()[-200:], 'wall', round(time.time()-t, 1), 'cumCPU', round(r.ru_utime+r.ru_stime, 1), 'maxrssMB', r.ru_maxrss//1024, flush=True)
