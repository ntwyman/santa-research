#!/bin/sh
set -eu
label=r7-$1-$2-$3
dir=experiments/E-A2g/local
i=1
jobs=$4
while [ "$jobs" -gt 0 ]; do
    if test -s "$dir/$label.csv" && test "$(tail -1 "$dir/$label.csv" | cut -d, -f5)" = "$3"; then break; fi
    while [ -e "$dir/$label-$i.log" ]; do i=$((i+1)); done
    sh research/A2g/run.sh "$label-$i" "python research/A2g/r7.py build && clang++ -O3 -std=c++17 /tmp/r7.cpp -o /tmp/r7 && python research/A2g/r7.py $1 $2 $3"
    jobs=$((jobs-1))
done
