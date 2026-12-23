#!/bin/sh
# usage: build.sh OUTBIN [extra -D flags...]  (run at repo root inside the container)
set -eu
out=$1; shift
{
  sed '/^int slot(/,$d' research/A2b/residual.h
  cat research/A2e/seed.h
  sed -n '/^struct State/,$p' research/A2b/residual.h
} >/tmp/slots.h
clang++ "$@" -std=c++17 -O2 -DREENTRY -DSPLIT -DPRESSURE -I/tmp research/A1e/code/road_attack.cpp -o "$out"
