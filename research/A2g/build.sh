#!/bin/sh
set -eu
{
  sed '/^int slot(/,$d' research/A2b/residual.h
  cat research/A2e/seed.h
  sed -n '/^struct State/,$p' research/A2b/residual.h
} >/tmp/slots.h
if [ "$1" = beam ]; then
    clang++ -std=c++17 -O3 -Wall -Wextra -I/tmp research/A2g/beam.cpp -o /tmp/beam
elif [ "$1" = fixed ]; then
    sh research/A2e/relax.sh -DSPLIT -DPRESSURE -DTAIL
else
    python research/A2g/adapt.py
    clang++ -std=c++17 -O3 -Wall -Wextra -I/tmp -DREENTRY -DSPLIT -DPRESSURE -DTAIL /tmp/road.cpp -o /tmp/road
fi
