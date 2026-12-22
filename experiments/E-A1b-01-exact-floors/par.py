import subprocess, resource, time, os
subprocess.run('clang++ -O3 -std=c++17 /work/exact_window.cpp -o /tmp/ew && clang++ -O3 -std=c++17 /work/levels_partial.cpp -o /tmp/lp', shell=True, check=True)
t=time.time()
e=dict(os.environ, EW_BEAM='20000')
p1=subprocess.Popen(['/tmp/ew','290000','1521','11'],stdin=open('/work/full.txt'),stdout=subprocess.PIPE,text=True,env=e)
p2=subprocess.Popen(['/tmp/lp','32768','4','4','290000','1000'],stdin=open('/work/full.txt'),stdout=open('/out/w10k_K32768.txt','w'))
o1=p1.communicate()[0]; p2.wait()
r=resource.getrusage(resource.RUSAGE_CHILDREN)
print('beam20k', o1.strip(), 'rc', p1.returncode, p2.returncode, 'wall', round(time.time()-t,1), 'cumCPU', round(r.ru_utime+r.ru_stime,1))
