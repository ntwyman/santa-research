#!/bin/sh
# Inside compute/run.sh. The name identifies an append-only checkpoint.
set -eu
if [ "$2" = a2b ]; then
  sh research/A2b/build.sh
else
  sh research/A2c/build.sh
fi
python research/A2c/sweep.py "$@"
