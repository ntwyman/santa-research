#!/bin/sh
set -eu
k=$1
guard=$2
batches=$3
label=k$k
args="KEEP=$k"
if [ "$guard" != 0 ]; then label=${label}_g$guard; args="$args GUARD=$guard"; fi
out=experiments/E-A2e/local
csv="$out/${label}_ub_0.csv"
i=1
while [ "$batches" -gt 0 ]; do
    if [ -s "$csv" ]; then
        last=$(tail -1 "$csv" | cut -d, -f2)
        if [ "$last" -eq 0 ]; then break; fi
        awk -F, 'NR>1 && ($7+$8)>0 {exit 1}' "$csv"
    fi
    while [ -e "$out/$label-$i.log" ]; do i=$((i+1)); done
    sh research/A2e/run.sh "$label-$i" "sh research/A2e/relax.sh && $args python research/A2e/grid.py 0 --seed --seconds 220"
    batches=$((batches-1))
done
