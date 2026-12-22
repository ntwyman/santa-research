#!/bin/sh
# Fresh or continued reproduction of the two-ceiling calculation.
# Pass an empty writable directory or this script's own prior output.
set -eu
out=$1
mkdir -p "$out"
if [ ! -f "$out/split20000.csv" ]; then
    [ -z "$(ls -A "$out")" ] || exit 2
fi
i=1
while :; do
    if [ -f "$out/split20000.csv" ]; then
        awk -F, 'NR>1 && ($7+$8)>0 {exit 1}' "$out/split20000.csv"
        if [ "$(tail -1 "$out/split20000.csv" | cut -d, -f2)" = 0 ]; then break; fi
    fi
    while [ -e "$out/replay-$i.log" ]; do i=$((i+1)); done
    MEM=2g CPUS=1 compute/run.sh "$PWD" "$out" \
        "python research/A2/measure.py sh -ec 'sh research/A2e/relax.sh -DSPLIT -DPRESSURE -DTAIL && LIMIT=20000 python research/A2e/split.py'" \
        2>"$out/replay-$i.log" || { cat "$out/replay-$i.log"; exit 1; }
    cat "$out/replay-$i.log"
done
python3 -B research/A2e/compare.py "$out/split20000.csv"
