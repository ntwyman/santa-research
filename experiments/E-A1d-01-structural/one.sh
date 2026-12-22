# usage: one.sh TAG NSLOT K H STOP PERIOD
set -e
clang++ -O3 -std=c++17 -DNSLOT=$2 /work/levels_x.cpp -o /tmp/x
python3 - "$@" <<'PY'
import subprocess,resource,time,sys
tag,ns,K,H,stop,per=sys.argv[1:7]; t=time.time()
p=subprocess.run(['/tmp/x',K,H,H,stop,per],stdin=open('/work/full.txt'),stdout=open(f'/out/{tag}.txt','w'))
r=resource.getrusage(resource.RUSAGE_CHILDREN)
open(f'/out/{tag}.res','w').write(f"{tag} rc={p.returncode} wall={time.time()-t:.1f} cpu={r.ru_utime+r.ru_stime:.1f} maxrssMB={r.ru_maxrss//1024}\n")
PY
