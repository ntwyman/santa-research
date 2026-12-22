#!/bin/sh
# Run from repository root. Stage exact pinned blobs inside a local scratch directory.
set -eu
stage=${1:?scratch directory}
refs=${REFS:-$HOME/agents/santa-research-refs}
santai=7faa387a614086a4bf81cc23319c506b53d26f85
santa=4a98808175106314e61b787cf946f55cba4b1dc8
mkdir -p "$stage"
for f in problem.py solvers/exact_small.py solvers/experiments/math/r7/levels.cpp solvers/experiments/lead/r6/audit.cpp; do
    git -C "$refs/santai" show "$santai:$f" > "$stage/${f##*/}"
done
for f in tools/solvers/exact_window.py tools/lb/fixtures-slices.json; do
    git -C "$refs/santa" show "$santa:$f" > "$stage/${f##*/}"
done
