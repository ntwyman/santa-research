#!/bin/sh
# Identical physical DP. Change only the lower estimate's coarsening
# threshold from four slots to five, never the permitted physical widths.
set -eu
sh research/A2c/build.sh
sed -i 's/slot(opened,4)/slot(opened,5)/' /tmp/window.cpp
grep -q 'slot(opened,5)' /tmp/window.cpp
clang++ -std=c++17 -O3 -Wall -Wextra -I research/A2b /tmp/window.cpp -o /tmp/window
