#!/bin/sh
set -eu
out=experiments/E-A2e/local
i=1
remaining=$1
csv=$out/pairs2_ub_40.csv
while [ "$remaining" -gt 0 ]; do
    if [ -s "$csv" ]; then
        if [ "$(tail -1 "$csv" | cut -d, -f2)" -eq 0 ]; then break; fi
        [ "$(tail -1 "$csv" | cut -d, -f5)" -le 5000000 ] || exit 2
    fi
    while [ -e "$out/pair40-$i.log" ]; do i=$((i+1)); done
    testcmd=""
    if [ "$i" -eq 1 ]; then testcmd="python research/A2e/pairs_test.py &&"; fi
    sh research/A2e/run.sh "pair40-$i" "sh research/A2e/build.sh -DPAIRS=2 && $testcmd python research/A2e/grid.py 40 --pairs 2 --seconds 200"
    remaining=$((remaining-1))
done
