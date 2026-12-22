#!/bin/sh
set -eu
sh research/A2d/build.sh
clang++ -O3 -std=c++17 research/A2b/window.cpp -o /tmp/ref
python research/A2c/check.py
python research/A2d/scale.py controls --engine five --label control5
