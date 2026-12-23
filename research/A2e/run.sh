#!/bin/sh
# All commands use a fresh timing label. Run at the repository root.
set -eu
out="$PWD/experiments/E-A2e/local"
mkdir -p "$out"
chmod 777 "$out"
log="$out/$1.log"
test ! -e "$log"
MEM=2g CPUS=1 compute/run.sh "$PWD" "$out" "python research/A2/measure.py sh -ec '$2'" 2>"$log" || { cat "$log"; exit 1; }
cat "$log"
