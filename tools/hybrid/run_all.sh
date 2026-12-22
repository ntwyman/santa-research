#!/bin/sh
# A3b container driver. Usage: compute/run.sh . OUT 'sh tools/hybrid/run_all.sh STEP'
set -eu
clang++ -O3 -std=c++17 tools/hybrid/wlevels.cpp -o /tmp/wl
clang++ -O3 -std=c++17 tools/hybrid/levels_orig.cpp -o /tmp/lo
sha256sum /tmp/wl /tmp/lo tools/hybrid/wlevels.cpp tools/hybrid/levels_orig.cpp
T="python tools/lp/timeit.py"
case "$1" in
repro)
  python - <<'P'
import json, subprocess
for name, path, n in (('sample', 'data/sample_data.json', 100), ('1k', 'data/santas_list_capacities.json', 1000)):
    c = json.load(open(path))['input']['capacities'][:n]; inp = ' '.join(map(str, [n, *c]))
    unit = ' '.join(map(str, [4] + [1] * (n - 1)))
    o = subprocess.run(['/tmp/lo', '2048', '4', '4'], input=inp, capture_output=True, text=True).stdout.strip()
    d = subprocess.run(['/tmp/wl', '2048', '4', '4'], input=inp, capture_output=True, text=True).stdout.strip()
    u = subprocess.run(['/tmp/wl', '2048', '4', '4'], input=inp + ' ' + unit, capture_output=True, text=True).stdout.strip()
    print(name, 'orig', o, 'weighted-default', d, 'weighted-unit', u)
P
  for f in sample:data/sample_data.json:100 1k:data/santas_list_capacities.json:1000; do
    set -- $(echo $f | tr ':' ' ')
    python -c "import json,hashlib,sys; raw=open('$2','rb').read(); n=$3; json.dump(dict(data_sha256=hashlib.sha256(raw).hexdigest(),n=n,W=100,L=3,D=1,pi=[0]*n,sigma=[4]+[1]*(n-1)),open('/out/unit_$1.cert.json','w'))"
    python -I tools/lpcert/check_hybrid.py $2 /out/unit_$1.cert.json /tmp/wl 2048 4 4 --strict
  done ;;
oracle)
  for K in 1 2 4 2048; do $T python tools/hybrid/wcheck.py /tmp/wl $K 4 4 --orig /tmp/lo --enum --seed $K; done
  $T python tools/hybrid/wcheck.py /tmp/wl 2 3 3 --orig /tmp/lo --seed 33
  $T python tools/hybrid/wcheck.py /tmp/wl 2 5 5 --orig /tmp/lo --seed 55 ;;
hybrid)
  for f in s100c:data/sample_data.json p1kc:data/santas_list_capacities.json; do
    set -- $(echo $f | tr ':' ' ')
    python tools/hybrid/mix.py experiments/E-A3-1-lp-prefixes/certs/$1.cert.json /out/$1 10 0 1 2 3 4 5 6 7 8 9 10
    for p in 0 1 2 3 4 5 6 7 8 9 10; do
      $T python -I tools/lpcert/check_hybrid.py $2 /out/$1.t${p}of10.cert.json /tmp/wl 2048 4 4 --strict
    done
  done ;;
esac
