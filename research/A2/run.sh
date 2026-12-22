#!/bin/sh
# From the project root. Use a new scratch directory, e.g. .a2-run.
set -eu
scratch=${1:-.a2-run}
mkdir "$scratch"
sh research/A2/stage.sh "$scratch/src"
mkdir "$scratch/out"
chmod 777 "$scratch/out"
compute/run.sh "$PWD" "$PWD/$scratch/out" "python research/A2/measure.py sh research/A2/inside.sh '$scratch/src'"
