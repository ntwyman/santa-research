#!/bin/sh
set -eu
out=experiments/E-A2e/local
csv=$out/pressure_full_36.csv
i=1
jobs=$1
while [ "$jobs" -gt 0 ]; do
    if [ -s "$csv" ]; then
        if [ "$(tail -1 "$csv" | cut -d, -f2)" -eq 0 ]; then break; fi
        awk -F, 'NR>1 && ($7+$8)>0 {exit 1}' "$csv"
    fi
    while [ -e "$out/pressure-$i.log" ]; do i=$((i+1)); done
    checks=""
    if [ "$i" -eq 1 ]; then checks="python research/A2e/full.py test --seed --pressure > /out/pressuretests.txt && cat /out/pressuretests.txt &&"; fi
    sh research/A2e/run.sh "pressure-$i" "sh research/A2e/relax.sh -DFULL -DPRESSURE && $checks python research/A2e/full.py 36 0 185 --seed --pressure"
    jobs=$((jobs-1))
done
