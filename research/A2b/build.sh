#!/bin/sh
set -eu
clang++ -std=c++17 -Wall -Wextra -O3 research/A2b/window.cpp -o /tmp/window
clang++ -std=c++17 -Wall -Wextra -O3 research/A2b/head.cpp -o /tmp/head
