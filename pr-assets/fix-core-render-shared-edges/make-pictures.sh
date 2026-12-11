#!/bin/bash
# Before and after pictures for fix/core-render-shared-edges.
# usage: make-pictures.sh <sculta on main> <sculta on the branch> <sculta-cad>
# Writes the pictures and the text output next to this script; scratch files go to a temporary folder.
set -eu
MAIN="$1"; BRANCH="$2"; CAD="$3"
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
cp "$HERE"/box-and-ball.sculta "$HERE"/plate.sculta "$HERE"/plate.camera.json "$HERE"/load-plate.sculta "$T"/
cd "$T"
"$MAIN" eval --strict --scene --out plate.step plate.sculta > /dev/null
"$CAD" import-step plate.step --out plate-from-step.glb > /dev/null
for side in main branch; do
  if [ $side = main ]; then B="$MAIN"; else B="$BRANCH"; fi
  "$B" render --scene --out box-$side.png box-and-ball.sculta > /dev/null
  "$B" render --scene --camera plate.camera.json --allow-import-dir . --out plate-$side.png load-plate.sculta > /dev/null
  # The right view (top right quadrant) at 2x, and the face diagonal near the box corner at 8x.
  magick box-$side.png -crop 256x256+256+0 +repage -filter point -resize 200% -strip "$HERE/box-right-view-$side.png"
  magick box-$side.png -crop 48x48+452+24 +repage -filter point -resize 800% -strip "$HERE/box-diagonal-zoom-$side.png"
  # The plate's top face around the pixel left open on main, at 8x.
  magick plate-$side.png -crop 48x40+479+383 +repage -filter point -resize 800% -strip "$HERE/plate-zoom-$side.png"
  magick plate-$side.png -strip "$HERE/plate-$side.png"
done
rm -rf "$T"
