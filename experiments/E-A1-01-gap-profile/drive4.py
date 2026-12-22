import subprocess, resource, time, sys, os
os.chdir('/tmp')
subprocess.run('cp /work/*.cpp /tmp/ && clang++ -O3 -std=c++17 levels_coarse.cpp -o lq && clang++ -O3 -std=c++17 levels_orig.cpp -o lo', shell=True, check=True)
# regression: collapse mode == original on prefixes
c=open('/work/full.txt').read().split()[1:]
for m in (100,1000,3000):
    open(f'/tmp/p{m}.txt','w').write(f'{m}\n'+' '.join(c[:m])+'\n')
    a=subprocess.run(['./lo','512','4','4'],stdin=open(f'/tmp/p{m}.txt'),capture_output=True,text=True).stdout.split()[-1]
    b=subprocess.run(['./lq','512','4','4','0','100000'],stdin=open(f'/tmp/p{m}.txt'),capture_output=True,text=True).stdout.split()[-1]
    e=dict(os.environ,R7_COARSE='2',R7_K2='512')
    p=subprocess.run(['./lq','512','4','4','0','100000'],stdin=open(f'/tmp/p{m}.txt'),capture_output=True,text=True,env=e).stdout.split()[-1]
    print('prefix',m,'orig',a,'collapse',b,'coarse2',p,flush=True)
for j in sys.argv[1:]:
    K,H,C,stop,per,tag,par=j.split(',')
    e=dict(os.environ); 
    if par!='0': e['R7_COARSE'],e['R7_K2']=par.split(':')
    t=time.time()
    p=subprocess.run(['./lq',K,H,C,stop,per],stdin=open('/work/full.txt'),stdout=open(f'/out/{tag}.txt','w'),env=e)
    ru=resource.getrusage(resource.RUSAGE_CHILDREN)
    print(tag,'rc',p.returncode,'wall',round(time.time()-t,2),'cumCPU',round(ru.ru_utime+ru.ru_stime,2),flush=True)
