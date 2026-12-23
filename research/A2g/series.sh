#!/bin/sh
set -eu
name=$1
build=$2
count=$3
shift 3
out=experiments/E-A2g/local
i=1
while [ "$count" -gt 0 ]; do
    todo=''
    for spec in "$@"; do
        table="$out/cert-$spec.csv"
        if [ -s "$table" ]; then
            if [ "$(tail -1 "$table" | cut -d, -f11)" = 0 ]; then continue; fi
            awk -F, 'NR>1 && ($18+$19)>0 {exit 1}' "$table"
        fi
        todo="$todo $spec"
    done
    if [ -z "$todo" ]; then break; fi
    while [ -e "$out/$name-$i.log" ]; do i=$((i+1)); done
    sh research/A2g/run.sh "$name-$i" "sh research/A2g/build.sh $build && python research/A2g/cert.py$todo"
    count=$((count-1))
done
