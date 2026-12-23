#!/bin/sh
# A2b's physical sorted-key storage, now 25 slots of 5 bits each.
set -eu
sed -e 's/7\*j/5*j/g' -e 's/>> 7/>> 5/g' -e 's/<< 7/<< 5/g' \
    -e 's/\& 127/\& 31/g' -e 's/x < 128/x < 32/g' research/A2b/residual.h > /tmp/slots.h
clang++ "$@" -std=c++17 -Wall -Wextra -O3 -I/tmp research/A2e/road.cpp -o /tmp/road
