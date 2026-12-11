#!/bin/bash
# Rebuild the pictures for the GLB texture issue.
# usage: ./make-pictures.sh <sculta from main 739a894> <sculta from fix/core-glb-import-texcoord> [<sculta from #33>]
# Needs python3 and Blender (BLENDER=path/to/blender, default: blender on PATH).
# Set GLTF_VALIDATE to a command that validates GLB files (the Khronos glTF validator) to record its output.
set -eu
MAIN="$1"; BRANCH="$2"; PR33="${3:-}"
BLENDER="${BLENDER:-blender}"
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
cd "$T"
render() { "$BLENDER" -b --factory-startup -P "$HERE/render_glb.py" -- "$1" "$2" > /dev/null 2>&1; }

python3 "$HERE/make_textured_cube.py" cube.glb
printf '%s\n' 'cube = load("cube.glb")' > roundtrip.sculta

# The textured cube as written, and after one load() and export through each build.
render cube.glb "$HERE/original.png"
"$MAIN" eval --strict --allow-import-dir . --out cube-main.glb roundtrip.sculta > "$HERE/main-roundtrip.txt" 2>&1
render cube-main.glb "$HERE/main-roundtrip.png"
"$BRANCH" eval --strict --allow-import-dir . --out cube-branch.glb roundtrip.sculta > "$HERE/branch-roundtrip.txt" 2>&1

# UVs alone: put the original image back on each export. Main's has no TEXCOORD_0 to map it with.
python3 "$HERE/reattach_image.py" cube.glb cube-main.glb cube-main-image.glb
python3 "$HERE/reattach_image.py" cube.glb cube-branch.glb cube-branch-image.glb
render cube-main-image.glb "$HERE/main-image-back.png"
render cube-branch-image.glb "$HERE/branch-image-back.png"

if [ -n "$PR33" ]; then
  "$PR33" eval --strict --allow-import-dir . --out cube-pr33.glb roundtrip.sculta > "$HERE/pr33-roundtrip.txt" 2>&1
  render cube-pr33.glb "$HERE/pr33-roundtrip.png"
fi

# What each file carries.
python3 - cube.glb cube-main.glb cube-branch.glb ${PR33:+cube-pr33.glb} > "$HERE/attributes.txt" <<'PY'
import json, struct, sys
for name in sys.argv[1:]:
    d = open(name, "rb").read()
    j = json.loads(d[20:20 + struct.unpack_from("<I", d, 12)[0]])
    p = j["meshes"][0]["primitives"][0]
    print(f"{name}: images {len(j.get('images', []))}, textures {len(j.get('textures', []))}, attributes {sorted(p['attributes'])}")
PY
if [ -n "${GLTF_VALIDATE:-}" ]; then
  $GLTF_VALIDATE "$T"/*.glb | sed "s#$T/##g" > "$HERE/validator.txt" || true
fi
rm -rf "$T"
