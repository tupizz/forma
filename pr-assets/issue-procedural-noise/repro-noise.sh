#!/bin/bash
# Usage: repro-noise.sh <sculta command...>
# Runs the three terrain scripts beside this file and three one-line asks, in a temporary folder shown as <tmp>.
set -u
[ $# -ge 1 ] || { echo "usage: $0 <sculta command...>" >&2; exit 2; }
CMD=("$@")
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
here=$(cd "$(dirname "$0")" && pwd)
for c in terrain-rand terrain-sines terrain-noise; do cp "$here/$c.sculta" "$T/"; done
printf 'h = noise(0.3, 0.7, 0.2, seed=1)\nb = box(1, 1, h)\n' > "$T/noise-call.sculta"
printf 'rock = sphere(1, segs=16, rings=10) | jitter_vertices(amp=0.15, seed=4)\n' > "$T/jitter.sculta"
printf 'ground = box(10, 10, 0.2)\npts = scatter(ground, 40, seed=7, faces="top")\n' > "$T/scatter.sculta"
run() {
  echo "\$ sculta eval $1" | sed "s#$T/##g"
  "${CMD[@]}" eval "$T/$1" 2>&1 | sed "s#$T#<tmp>#g" | cut -c1-200 | head -2
  echo "exit=${PIPESTATUS[0]}"
  echo
}
for c in terrain-rand terrain-sines terrain-noise noise-call jitter scatter; do run "$c.sculta"; done
