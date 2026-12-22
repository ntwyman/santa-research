#!/bin/sh
set -eu
stage=$1
export PYTHONPATH="tools/oracle:$stage"
python -m unittest discover -s tools/oracle -v
sh research/A2/build.sh "$stage"
python research/A2/replay.py "$stage"
sha256sum /out/*.json*
