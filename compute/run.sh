#!/bin/sh
# Usage: compute/run.sh WORKDIR_RW OUTDIR 'command'   (defaults: 2 CPUs, 4 GiB, 300 s wall)
# Runs untrusted research computation in the pinned image: no network, no caps, read-only root.
# WORKDIR is mounted read-only at /work; OUTDIR read-write at /out.
set -eu
WORK=$(cd "$1" && pwd); OUT=$(mkdir -p "$2" && cd "$2" && pwd); CMD=$3
IMAGE=${IMAGE:-santa-research-compute:1}; CPUS=${CPUS:-2}; MEM=${MEM:-4g}; WALL=${WALL:-300}
NAME=sr-$$-$(date +%s)
exec docker run --rm --pull=never --name "$NAME" --network=none \
  --cpus="$CPUS" --memory="$MEM" --memory-swap="$MEM" --pids-limit=256 --read-only \
  --tmpfs /tmp:rw,exec,size=2g --cap-drop=ALL --security-opt=no-new-privileges --user=65534:65534 \
  -e HOME=/tmp -v "$WORK:/work:ro" -v "$OUT:/out:rw" -w /work "$IMAGE" timeout -s KILL "$WALL" sh -c "$CMD"
