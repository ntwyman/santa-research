#!/bin/sh
set -eu
out=experiments/E-A2e/local
i=1
jobs=$1
while [ "$jobs" -gt 0 ]; do
    if [ -s "$out/cross.csv" ]; then
        if [ "$(tail -1 "$out/cross.csv" | cut -d, -f2)" -eq 0 ]; then break; fi
        awk -F, 'NR>1 && ($7+$8)>0 {exit 1}' "$out/cross.csv"
    fi
    while [ -e "$out/cross-$i.log" ]; do i=$((i+1)); done
    checks=""
    if [ "$i" -eq 1 ]; then checks="python research/A2e/pairs_test.py --relax &&"; fi
    sh research/A2e/run.sh "cross-$i" "sh research/A2e/relax.sh -DPAIRS=0 -DPRESSURE && $checks python research/A2e/cross.py"
    jobs=$((jobs-1))
done
