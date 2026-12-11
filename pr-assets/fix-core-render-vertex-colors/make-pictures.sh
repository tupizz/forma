#!/bin/bash
# Before and after pictures for fix/core-render-vertex-colors.
# usage: make-pictures.sh <sculta on main> <sculta on the branch>
# Set GLTF_VALIDATE to a command that validates GLB files (the Khronos glTF validator) to record its output.
# Set BLENDER to a Blender executable to render the same GLB's vertex colours in Blender too.
set -eu
MAIN="$1"; BRANCH="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
cp "$HERE"/gradient.sculta "$HERE"/reload.sculta "$HERE"/camera.json "$HERE"/blender_vertex_colors.py "$HERE"/toon-bands.sculta "$T"/
cd "$T"
"$MAIN" eval --strict --scene --out gradient.glb gradient.sculta > /dev/null
for side in main branch; do
  if [ $side = main ]; then B="$MAIN"; else B="$BRANCH"; fi
  "$B" render --scene --camera camera.json --out script-$side.png gradient.sculta > /dev/null
  "$B" render --scene --camera camera.json --allow-import-dir . --out reload-$side.png reload.sculta > /dev/null
  "$B" render --scene --out toon-bands-$side.png toon-bands.sculta > /dev/null
  for v in script reload toon-bands; do magick $v-$side.png -strip "$HERE/$v-$side.png"; done
done
if [ -n "${BLENDER:-}" ]; then
  "$BLENDER" --background --factory-startup --python blender_vertex_colors.py -- "$T/gradient.glb" "$T/camera.json" "$T/blender.png" > /dev/null 2>&1
  magick "$T/blender.png" -strip "$HERE/blender.png"
fi
if [ -n "${GLTF_VALIDATE:-}" ]; then
  $GLTF_VALIDATE "$T"/gradient.glb | sed "s#$T/##g" > "$HERE/validator.txt" || true
fi
rm -rf "$T"
