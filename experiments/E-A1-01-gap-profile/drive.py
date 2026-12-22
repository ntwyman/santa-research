import subprocess, resource, time, sys, os
os.chdir('/tmp')
subprocess.run('cp /work/*.cpp /tmp/ && clang++ -O3 -std=c++17 levels_partial.cpp -o lp', shell=True, check=True)
n=300000
jobs=sys.argv[1:]
procs=[]
for j in jobs:
    K,H,C,stop,per,tag=j.split(',')
    t=time.time()
    out=open(f'/out/{tag}.txt','w')
    p=subprocess.run(['./lp',K,H,C,stop,per],stdin=open('/work/full.txt'),stdout=out)
    ru=resource.getrusage(resource.RUSAGE_CHILDREN)
    print(tag,'rc',p.returncode,'wall',round(time.time()-t,2),'cumCPU',round(ru.ru_utime+ru.ru_stime,2),flush=True)
