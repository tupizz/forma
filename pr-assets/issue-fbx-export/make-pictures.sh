#!/bin/bash
# What `--out x.fbx` answers, and the GLB-to-FBX route through Blender, checked by reading the FBX back.
# usage: BLENDER=<blender 5.2> ./make-pictures.sh <sculta>
set -eu
SCULTA="$1"; BL="${BLENDER:-blender}"
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
cd "$T"
cp "$HERE/desk.sculta" .
{
  echo '$ sculta eval --strict --scene --out desk.fbx desk.sculta'
  "$SCULTA" eval --strict --scene --out desk.fbx desk.sculta 2>&1 | grep -v '^\(OK\|-\|  \|diff\)' || true
} > "$HERE/fbx-error-$(basename "$SCULTA").txt"
"$SCULTA" eval --strict --scene --out desk.glb desk.sculta > /dev/null
"$BL" --background --factory-startup --python "$HERE/glb_to_fbx.py" -- desk.glb desk.fbx 2>&1 | grep -E '^(glb|fbx):|^  ' > "$HERE/roundtrip.txt"
echo "desk.fbx: $(wc -c < desk.fbx | tr -d ' ') bytes, header: $(head -c 18 desk.fbx)" >> "$HERE/roundtrip.txt"
"$BL" -b --factory-startup -P "$HERE/render_model.py" -- desk.glb glb.png > /dev/null 2>&1
"$BL" -b --factory-startup -P "$HERE/render_model.py" -- desk.fbx fbx.png > /dev/null 2>&1
magick glb.png -strip -colors 256 "$HERE/desk-glb.png"
magick fbx.png -strip -colors 256 "$HERE/desk-fbx.png"
echo "pixels that differ between the two renders: $(magick compare -metric AE glb.png fbx.png null: 2>&1) of $((600 * 450))" >> "$HERE/roundtrip.txt"
rm -rf "$T"
