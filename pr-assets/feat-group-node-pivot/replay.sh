#!/bin/bash
# Run beside the inputs with BASE, HEAD and BLENDER set to absolute executable paths.
set -euo pipefail
export LC_ALL=C
mkdir -p out
export_case() {
  local exe=$1 src=$2 name=$3
  for suffix in '' '-repeat'; do
    "$exe" eval --strict --scene --out "out/$name$suffix.glb" "$src.sculta"
  done
  cmp "out/$name.glb" "out/$name-repeat.glb"
  rm "out/$name-repeat.glb"
  shasum -a 256 "out/$name.glb"
}
for n in monitor corridor; do
  export_case "$BASE" "$n" "$n-main"
  export_case "$HEAD" "$n" "$n-default"
  cmp "out/$n-main.glb" "out/$n-default.glb"
done
export_case "$HEAD" base monitor-base
export_case "$HEAD" bay corridor-bay
export_case "$HEAD" hinge hinge
node validate.cjs kit24.glb out/*.glb > out/validation.json
"$BLENDER" --background --factory-startup --threads 2 --python-exit-code 1 -P verify.py
uv run --python 3.12 --with pillow python plates.py
