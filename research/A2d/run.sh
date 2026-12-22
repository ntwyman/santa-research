#!/bin/sh
# Run from the project root. Pass a distinct timing label for each invocation.
set -eu
out=${OUT:-"$PWD/experiments/E-A2d/local"}
mkdir -p "$out"
chmod 777 "$out"
log="$out/$1.log"
shift
test ! -e "$log"
MEM=2g compute/run.sh "$PWD" "$out" "python research/A2/measure.py sh -ec 'sh research/A2c/build.sh && python research/A2d/scale.py $*'" 2>"$log" || { cat "$log"; exit 1; }
cat "$log"
