#!/bin/bash
# bash replay.sh /path/to/base/sculta /path/to/fixed/sculta
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
fixed=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
work=$(mktemp -d)
echo "Output directory $work"
cd "$work"
cp "$here"/{finial.sculta,replay.py,render.py,validate.cjs} .
npm install --no-fund --no-audit gltf-validator@2.0.0-dev.3.10
python3 replay.py "$base" "$fixed" | tee matrix.log
for model in fixed-0 main-8; do
    node validate.cjs "$model.glb" | tee "$model.json"
done
cmp fixed-0.glb main-8.glb
"${BLENDER:-blender}" -b --factory-startup -t 2 --python-exit-code 1 --python render.py
