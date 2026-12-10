#!/bin/bash
# Usage: make-picture.sh <sculta from main> <forma from #209> <font file>
# Builds the label with #209, exports it to GLB, and renders main's closest label and #209's with main's renderer and one camera.
set -eu
MAIN=$1; PR=$2; FONT=$3
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
here=$(cd "$(dirname "$0")" && pwd)
cp "$FONT" "$T/font.ttf"
cd "$T"
printf 't = text3d("Angstrom 1-5", height=0.4, depth=0.05) | mat("label", color=(0.2, 0.35, 0.6))\n' > main.sculta
printf 't = text3d("Ångström 1,5 €", height=0.4, depth=0.05, font="font.ttf")\n' > pr.sculta
"$PR" eval --strict --out pr.glb pr.sculta
printf 't = load("pr.glb") | mat("label", color=(0.2, 0.35, 0.6))\n' > pr-view.sculta
"$MAIN" render --scene --camera "$here/camera.json" --out "$here/main.png" main.sculta
"$MAIN" render --scene --camera "$here/camera.json" --out "$here/pr209.png" pr-view.sculta
