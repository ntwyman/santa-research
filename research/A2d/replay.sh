#!/bin/sh
# Fresh serial replay. Run at the worktree root with the pinned Docker image.
set -eu
mkdir -p experiments/E-A2d/local
OUT=$(mktemp -d "$PWD/experiments/E-A2d/local/replay.XXXXXXXX")
ENGINE=a2c
export OUT ENGINE
chmod 777 "$OUT"
echo "$OUT"

sh research/A2d/jobs.sh shift1 301
sh research/A2d/run.sh retry1 shift1 --rooms 15 --only 139500 270500 --label retry1
sh research/A2d/jobs.sh controls 6
sh research/A2d/jobs.sh aligned2 28 28
sh research/A2d/jobs.sh shift2 13 13
ENGINE=five
MEM=2g compute/run.sh "$PWD" "$OUT" 'python research/A2/measure.py sh research/A2d/test.sh'
if [ "$(wc -l < "$OUT/control5.csv")" -lt 7 ]; then
    sh research/A2d/run.sh continue5 controls --label control5
fi
sh research/A2d/jobs.sh aligned2 122
sh research/A2d/jobs.sh shift2 138
MEM=2g compute/run.sh "$PWD" "$OUT" \
    'python research/A2/measure.py sh -ec "python research/A2d/assemble.py --compare && python3 -I validation/check.py data/santas_list_capacities.json data/ub_a2b.json"'
