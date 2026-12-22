import subprocess, resource, time, sys, os
subprocess.run('clang++ -O3 -std=c++17 /work/levels_sel.cpp -o /tmp/ls', shell=True, check=True)
def run(j):
    s,K,stop,per=j.split(',')
    return j, time.time(), subprocess.Popen(['/tmp/ls',K,'4','4',stop,per],stdin=open('/work/full.txt'),
        stdout=open(f"/out/s{s.replace(':','L')}_K{K}_{stop}.txt",'w'),env=dict(os.environ,R7_SEL=s.split(':')[0],R7_LAMBDA=(s.split(':')+['1'])[1]))
jobs=sys.argv[1:]; active=[]
while jobs or active:
    while jobs and len(active)<2: active.append(run(jobs.pop(0)))
    for a in list(active):
        if a[2].poll() is not None:
            # per-job CPU via os.wait4 is unavailable after poll; record wall only
            print(a[0],'rc',a[2].returncode,'wall',round(time.time()-a[1],2),flush=True); active.remove(a)
    time.sleep(0.05)
r=resource.getrusage(resource.RUSAGE_CHILDREN); print('cumCPU',round(r.ru_utime+r.ru_stime,1))
