#!/bin/sh
# A4b queue: for each TAG, run OUT/cert on OUT/in/TAG.in with checkpointed
# compute/run.sh jobs (CPUS=1, MEM=4g, 240 s CPU per job) until RESULT.
# Usage (repo root): sh research/A4b/queue.sh OUT "extra cert args" TAG...
# Per-tag cert args may be given in OUT/in/TAG.args (one line).
# Env: CERT (binary name in OUT, default cert), MAXJOBS (per tag, default unlimited).
set -u
OUT=$1; EXTRA=$2; shift 2
for TAG in "$@"; do
  A="$EXTRA"; [ -f "$OUT/in/$TAG.args" ] && A="$A $(cat "$OUT/in/$TAG.args")"
  n=0
  while :; do
    n=$((n+1))
    CPUS=1 compute/run.sh "$PWD" "$OUT" "/out/${CERT:-cert} --input /out/in/$TAG.in --ckpt /out/ck/$TAG.ckpt --csv /out/csv/$TAG.csv --cpu-limit 240 --wall-limit 200 $A" >> "$OUT/log/$TAG.log" 2>&1
    rc=$?
    if [ $rc -eq 3 ]; then
      [ "$n" -lt "${MAXJOBS:-1000}" ] && continue
      echo "$TAG STOPPED after $n jobs $(tail -1 "$OUT/log/$TAG.log")" >> "$OUT/results.txt"
      break
    fi
    echo "$TAG rc=$rc $(tail -1 "$OUT/log/$TAG.log")" >> "$OUT/results.txt"
    break
  done
done
