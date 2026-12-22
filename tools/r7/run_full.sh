#!/bin/sh
# Usage (inside container, cwd=/work): sh tools/r7/run_full.sh ENGINE K H C  -> prints "n engine K bound cpu_s"
# ENGINE in levels|audit. Sources copied verbatim from santai@7faa387 (see PROVENANCE.md).
set -eu
E=$1 K=$2 H=$3 C=$4
clang++ -std=c++17 -O3 tools/r7/$E.cpp -o /tmp/$E
python3 -c "import json;c=json.load(open('data/santas_list_capacities.json'))['input']['capacities'];print(len(c),*c)" > /tmp/in.txt
python3 - "$E" "$K" "$H" "$C" <<'PY'
import resource, subprocess, sys, time
e,k,h,c=sys.argv[1:]
t=time.time(); out=subprocess.run(['/tmp/'+e,k,h,c],stdin=open('/tmp/in.txt'),capture_output=True,text=True,check=True).stdout.strip()
ru=resource.getrusage(resource.RUSAGE_CHILDREN)
print(300000,e,k,out,round(ru.ru_utime+ru.ru_stime,1),round(time.time()-t,1),'maxrss_kb',ru.ru_maxrss,flush=True)
PY
