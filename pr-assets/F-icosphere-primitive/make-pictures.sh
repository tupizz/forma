#!/bin/bash
# Rebuild the pictures for the icosphere design note from main's sculta.
# usage: ./make-pictures.sh <sculta built from main 739a894>
set -eu
MAIN="$1"
cd "$(dirname "$0")"
render() { "$MAIN" render --scene --camera camera.json --allow-import-dir . --out "$2" "$1" > /dev/null; }

# What main offers: a UV sphere (rings meet at two poles).
render uv-sphere.sculta uv-sphere.png

# What the scene asked for: a once-subdivided icosahedron, written by a picture-only Python script and loaded as OBJ.
python3 make_icosphere.py 1 1 icosphere-1.obj
render icosphere-import.sculta icosphere.png

# The call a Blender-style script reaches for.
{ echo '$ echo '\''c = icosphere(1)'\'' | sculta eval --strict - 2>&1 | cut -d '\'';'\'' -f 1'
  echo 'c = icosphere(1)' | "$MAIN" eval --strict - 2>&1 | cut -d ';' -f 1 || true; } > main-icosphere.txt
