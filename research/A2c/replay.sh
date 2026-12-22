#!/bin/sh
# Replay from the repository root, serially, in a fresh checkpoint directory.
set -eu
mkdir -p experiments/E-A2c/local
out=$(mktemp -d "$PWD/experiments/E-A2c/local/replay.XXXXXXXX")
chmod 777 "$out"
echo "$out"
run_job() {
    MEM=2g compute/run.sh "$PWD" "$out" "python research/A2/measure.py $1"
}
run_job 'python research/A2c/rank.py'
run_job 'sh research/A2c/run.sh pilot a2b peak,2,5,1,200,300,12,4 peak,50,300,50,200,300,12,4'
run_job 'sh -ec "sh research/A2c/build.sh && clang++ -O3 -std=c++17 research/A2b/window.cpp -o /tmp/ref && python research/A2c/check.py && python research/A2c/sweep.py paired tight peak,2,5,1,200,300,12,4 peak,50,300,50,200,300,12,4"'
for name in odd even; do
    if [ "$name" = odd ]; then start=1; stop=299; else start=2; stop=300; fi
    while [ ! -f "$out/$name.csv" ] || [ "$(wc -l < "$out/$name.csv")" -lt 151 ]; do
        run_job "sh research/A2c/run.sh $name tight block,$start,$stop,2,0,1000,12,4 --seconds 155"
    done
done
run_job 'sh research/A2c/run.sh wide tight block,43,43,1,0,1000,15,4 block,2,2,1,0,1000,15,4 --seconds 165'
run_job 'sh -ec "sh research/A2c/build.sh && clang++ -O3 -std=c++17 research/A2b/window.cpp -o /tmp/ref && python research/A2c/control.py"'
run_job 'sh -ec "python research/A2c/combine.py pilot paired odd even wide && python3 -I validation/check.py data/santas_list_capacities.json data/ub_a2b.json && python research/A2c/verify.py /out"'
