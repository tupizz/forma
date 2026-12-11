#!/bin/bash
# Before and after pictures for fix/core-render-translucent-order.
# usage: make-pictures.sh <sculta on main> <sculta on the branch>
# Set GLTF_VALIDATE to a command that validates GLB files (the Khronos glTF validator) to record its output.
set -eu
MAIN="$1"; BRANCH="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
cp "$HERE"/three-boxes.sculta "$HERE"/reload.sculta "$HERE"/camera.json "$HERE"/crossing.sculta "$HERE"/crossing.camera.json "$T"/
cd "$T"
"$MAIN" eval --strict --scene --out three-boxes.glb three-boxes.sculta > /dev/null
for side in main branch; do
  if [ $side = main ]; then B="$MAIN"; else B="$BRANCH"; fi
  "$B" render --scene --camera camera.json --out script-$side.png three-boxes.sculta > /dev/null
  "$B" render --scene --camera camera.json --allow-import-dir . --out reload-$side.png reload.sculta > /dev/null
  "$B" render --scene --camera crossing.camera.json --out crossing-$side.png crossing.sculta > /dev/null
  for v in script reload crossing; do magick $v-$side.png -strip "$HERE/$v-$side.png"; done
  # Where the rod enters the ball, at 4x.
  magick crossing-$side.png -crop 120x50+260+95 +repage -filter point -resize 400% -strip "$HERE/crossing-zoom-$side.png"
done
if [ -n "${GLTF_VALIDATE:-}" ]; then
  $GLTF_VALIDATE "$T"/three-boxes.glb | sed "s#$T/##g" > "$HERE/validator.txt" || true
fi
rm -rf "$T"
