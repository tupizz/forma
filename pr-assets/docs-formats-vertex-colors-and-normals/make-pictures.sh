#!/bin/bash
# Rebuild every picture for docs/formats-vertex-colors-and-normals from two sculta binaries.
# The branch (82a6db2) changes only docs/reference/language-and-formats.md, and no source file reads it,
# so its sculta is main's sculta: the pictures show what main does, which the corrected table rows describe.
# usage: ./make-pictures.sh <sculta built from main 739a894>
set -eu
MAIN="$1"
cd "$(dirname "$0")"
render() { "$1" render --scene --camera camera.json --allow-import-dir . --out "$3" "$2" > /dev/null; }

# Normals: the same 16x10 sphere with no shading call (the default) and with | flat().
render "$MAIN" sphere-default.sculta normals-default.png
render "$MAIN" sphere-flat.sculta normals-flat.png

# Vertex colours: a 48x32 sphere painted with vcolor(), then exported to GLB and read back with load_scene().
# The fine mesh is on purpose: sculta render shades each face with the average of its corner colours.
render "$MAIN" sphere-vcolor.sculta vcolor-built.png
"$MAIN" eval --scene --out sphere-vcolor.glb sphere-vcolor.sculta > /dev/null
echo 'load_scene("sphere-vcolor.glb")' > sphere-vcolor-reload.sculta
render "$MAIN" sphere-vcolor-reload.sculta vcolor-reloaded.png
"$MAIN" eval --scene --allow-import-dir . sphere-vcolor-reload.sculta > vcolor-reload-eval.txt

