#!/bin/sh
# One stream of sequential short runs, with a bounded number of restarts.
set -eu
phase=$1
jobs=$2
out=${OUT:-"$PWD/experiments/E-A2d/local"}
case "$phase" in
  controls) rows=6;;
  shift1) rows=301;;
  aligned2) rows=150;;
  shift2) rows=151;;
  aligned4) rows=75;;
  shift4) rows=76;;
  *) exit 2;;
esac
if [ -n "${3:-}" ]; then
  [ "$3" -ge 1 ] && [ "$3" -le "$rows" ] || exit 2
  rows=$3
fi
if [ "$phase" != shift1 ] && [ "$phase" != controls ]; then
  gate=controls
  if [ "${ENGINE:-a2c}" = five ]; then gate=control5; fi
  python3 - "$out/$gate.csv" <<'PY'
import csv,json,sys
rows=list(csv.DictReader(open(sys.argv[1])))
known=json.load(open("experiments/E-A2b-window/audit.json"))["changes"]
assert len(rows)==len(known)==6
for r,c in zip(rows,known):
    assert [int(r["a"]),int(r["b"])]==c["window"] and int(r["gain"])>=c["gain"]
    assert (r["D"],r["E"]) == (("9","2") if int(r["slack"]) else ("15","4"))
PY
fi
before=0
if [ -f "$out/$phase.csv" ]; then before=$(wc -l < "$out/$phase.csv"); fi
i=1
while [ "$before" -le "$rows" ] && [ "$jobs" -gt 0 ]; do
  while [ -e "$out/$phase-$i.log" ]; do i=$((i+1)); done
  sh research/A2d/run.sh "$phase-$i" "$phase" --seconds 145 --stop "$rows"
  after=$(wc -l < "$out/$phase.csv")
  [ "$after" -gt "$before" ] || exit 1
  before=$after
  jobs=$((jobs-1))
done
echo "$phase: $((before-1)) of $rows"
