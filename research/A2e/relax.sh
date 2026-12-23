#!/bin/sh
set -eu
{
  sed '/^int slot(/,$d' research/A2b/residual.h
  cat research/A2e/seed.h
  sed -n '/^struct State/,$p' research/A2b/residual.h
} >/tmp/slots.h
clang++ "$@" -std=c++17 -Wall -Wextra -O3 -DREENTRY -I/tmp research/A2e/road.cpp -o /tmp/road
