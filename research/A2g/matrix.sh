#!/bin/sh
set -eu
label=$1
jobs=$2
case "$label" in
   grid) build=adapt;;
   rep*) build=fixed;;
   *) exit 2;;
esac
out=experiments/E-A2g/local
i=1
while [ "$jobs" -gt 0 ]; do
    if python3 -B - "$label" <<'PY'
from pathlib import Path
import sys,csv
sys.path.insert(0,'research/A2g')
from matrix import matrix,label
for args in matrix(sys.argv[1]):
    path=Path('experiments/E-A2g/local')/('cert-'+label(*args,384,4096,3000)+'.csv')
    if not path.exists():sys.exit(1)
    if list(csv.DictReader(path.open()))[-1]['end']!='0':sys.exit(1)
PY
    then break; fi
    while [ -e "$out/$label-$i.log" ]; do i=$((i+1)); done
    sh research/A2g/run.sh "$label-$i" "sh research/A2g/build.sh beam && sh research/A2g/build.sh $build && python research/A2g/matrix.py $label"
    jobs=$((jobs-1))
done
