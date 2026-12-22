#!/bin/sh
# Run inside compute/run.sh with a fresh output directory, from repository root.
set -eu
sh research/A2b/build.sh
python research/A2b/test.py
set -- 0,1200,9,2 45800,47200,12,4 58800,60200,12,4 \
       110800,112200,12,4 124800,126200,12,4 201800,203200,15,3
python research/A2b/solve.py "$@"
python research/A2b/solve.py assemble "$@"
cmp /out/a2b.json candidates/a2b.json
python3 -I validation/check.py data/santas_list_capacities.json candidates/a2b.json
python research/A2b/audit.py > /out/audit.json
cmp /out/audit.json experiments/E-A2b-window/audit.json
