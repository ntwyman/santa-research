#!/bin/sh
# Launch a single checkpointed run. stdout lists progress. Keep resource receipts.
set -eu
out="$PWD/experiments/E-A2c/local"
mkdir -p "$out"
chmod 777 "$out"
label=$1
shift
MEM=2g compute/run.sh "$PWD" "$out" "python research/A2/measure.py sh research/A2c/run.sh $*" 2>"$out/$label.log" || {
    cat "$out/$label.log"; exit 1;
}
cat "$out/$label.log"
