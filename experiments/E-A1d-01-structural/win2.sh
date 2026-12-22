set -e
clang++ -O3 -std=c++17 -DNSLOT=10 /work/levels_x.cpp -o /tmp/x10
clang++ -O3 -std=c++17 -DNSLOT=16 /work/levels_x.cpp -o /tmp/x16
python3 - <<'PY'
import subprocess,resource,time
jobs=[('W_n10_K32768_H6','/tmp/x10','32768','6'),('W_n10_K8192_H5','/tmp/x10','8192','5'),('W_n10_K8192_H6','/tmp/x10','8192','6')]
for tag,b,K,H in jobs:
    t=time.time(); p=subprocess.run([b,K,H,H,'290000','1000'],stdin=open('/work/full.txt'),stdout=open(f'/out/{tag}.txt','w'))
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    print(tag,'rc',p.returncode,'wall',round(time.time()-t,1),'cumcpu',round(r.ru_utime+r.ru_stime,1),flush=True)
PY
