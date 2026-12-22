import subprocess, resource, time, os
subprocess.run('clang++ -O3 -std=c++17 /work/ew_global.cpp -o /tmp/eg && clang++ -O3 -std=c++17 /work/levels_partial.cpp -o /tmp/lp', shell=True, check=True)
t=time.time()
p1=subprocess.Popen(['/tmp/eg','296000','611','11'],stdin=open('/work/full.txt'),stdout=subprocess.PIPE,text=True,env=dict(os.environ,EW_BEAM='50000'))
p2=subprocess.Popen('/tmp/lp 32768 4 4 296000 1000 < /work/full.txt > /out/w4k_K32768.txt; /tmp/lp 8192 4 4 296000 1000 < /work/full.txt > /out/w4k_K8192.txt; /tmp/lp 2048 4 4 296000 1000 < /work/full.txt > /out/w4k_K2048.txt',shell=True)
o1=p1.communicate()[0]; p2.wait()
r=resource.getrusage(resource.RUSAGE_CHILDREN)
print('beam50k', o1.strip(), 'rc', p1.returncode, p2.returncode, 'wall', round(time.time()-t,1), 'cumCPU', round(r.ru_utime+r.ru_stime,1))
