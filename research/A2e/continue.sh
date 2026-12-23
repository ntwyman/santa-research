#!/bin/sh
# Bounded stream. Reads the last committed-to-disk row, never the minimum
# as a decision value. Guard against repeating a failed or oversized row.
set -eu
name=$1; band=$2; count=$3
out=experiments/E-A2e/local
case "$name" in
  band) opts=""; file=ub_; build=build;;
  seed) opts="--seed"; file=seed_ub_; build=relax;;
  *) exit 2;;
esac
csv="$out/$file$band.csv"
i=1
while [ "$count" -gt 0 ]; do
  if [ -s "$csv" ]; then
    cut=$(tail -1 "$csv" | cut -d, -f2)
    if [ "$cut" = 0 ]; then break; fi
    peak=$(tail -1 "$csv" | cut -d, -f5)
    [ "$peak" -le 5000000 ] || exit 2
  fi
  while [ -e "$out/$name$band-$i.log" ]; do i=$((i+1)); done
  sh research/A2e/run.sh "$name$band-$i" "sh research/A2e/$build.sh && python research/A2e/grid.py $band $opts --seconds 210"
  count=$((count-1))
done
