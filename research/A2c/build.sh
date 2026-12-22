#!/bin/sh
# Leave the A2b implementation in place. Recompile the identical main
# function with the alternative cost-to-go estimate for full windows.
set -eu
{
  echo '#include "residual.h"'
  cat research/A2c/future.h
  sed -n '/^int main()/,$p' research/A2b/window.cpp
} > /tmp/window.cpp
clang++ -O3 -Wall -Wextra -std=c++17 -I research/A2b /tmp/window.cpp -o /tmp/window
clang++ -O3 -Wall -Wextra -std=c++17 research/A2b/head.cpp -o /tmp/head
