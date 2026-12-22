#!/bin/sh
set -eu
out=experiments/E-A2e/local
k=$1
csv=$out/split$k.csv
i=1
jobs=$2
while [ "$jobs" -gt 0 ]; do
    if [ -s "$csv" ]; then
        if [ "$(tail -1 "$csv" | cut -d, -f2)" -eq 0 ]; then break; fi
        awk -F, 'NR>1 && ($7+$8)>0 {exit 1}' "$csv"
    fi
    while [ -e "$out/split$k-$i.log" ]; do i=$((i+1)); done
    sh research/A2e/run.sh "split$k-$i" "sh research/A2e/relax.sh -DSPLIT -DPRESSURE -DTAIL && LIMIT=$k python research/A2e/split.py"
    jobs=$((jobs-1))
done
