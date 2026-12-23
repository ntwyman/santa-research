#!/bin/sh
# A4 full-data driver: repeated compute/run.sh jobs, each resuming the saved frontier.
# Usage (repo root): sh research/A4/run_full.sh OUTDIR TAG [cert args...]
# OUTDIR must contain cert.cpp (copied from research/A4) and the input TAG.txt.
set -u
OUT=$1; TAG=$2; shift 2
CPUS=1 compute/run.sh "$PWD" "$OUT" "cd /out && clang++ -std=c++17 -O3 -Wall -Wextra cert.cpp -o cert-$TAG" || exit 1
while :; do
  CPUS=1 compute/run.sh "$PWD" "$OUT" "/out/cert-$TAG --input /out/$TAG.txt --ckpt /out/$TAG.ckpt --csv /out/$TAG.csv --cpu-limit 240 $*" >> "$OUT/$TAG.log" 2>&1
  rc=$?
  tail -1 "$OUT/$TAG.log"
  [ $rc -eq 3 ] && continue
  exit $rc
done
