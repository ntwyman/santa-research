#!/bin/sh
# Called in Docker after staging. Keep both original executable paths intact.
set -eu
stage=$1
python research/A2/cover.py "$stage"
for engine in levels audit; do
    clang++ -O3 -std=c++17 "$stage/$engine.cpp" -o "/tmp/$engine"
    clang++ -O3 -std=c++17 "/tmp/$engine-trace.cpp" -o "/tmp/$engine-trace"
done
python research/A2/mutations.py "$stage"
for mutant in drop stay; do
    clang++ -O3 -std=c++17 "/tmp/$mutant.cpp" -o "/tmp/$mutant"
done
