#!/bin/bash
# Rebuild the pictures for the rendering note: Sculta's preview, #41's preview and Jolteon, from the same scripts.
# usage: ./make-pictures.sh <sculta from main 739a894> <jolteon> [<forma built from #41 801019f>]
# Set GLTF_VALIDATE to a command that validates GLB files (the Khronos glTF validator) to record its output.
set -eu
MAIN="$1"; JOLT="$2"; PR41="${3:-}"
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
cd "$T"
cp "$HERE"/*.sculta "$HERE"/shot.jolt "$HERE"/frame.json "$HERE"/lights.json .

# 1. Finish: a matte and a polished sphere (same colour, metallic 0 / roughness 1 against metallic 1 / roughness 0.05).
for n in matte metal; do
  "$MAIN" render --view iso --size 400 --out "main-$n.png" "$n.sculta" > /dev/null
  "$MAIN" eval --strict --out "$n.glb" "$n.sculta" > /dev/null
  "$JOLT" render "$n.glb" --mode fast --env studio_3point --res 400x400 --out "jolt-$n.png" > /dev/null
  [ -n "$PR41" ] && "$PR41" render --view iso --size 400 --out "pr41-$n.png" "$n.sculta" > /dev/null
done
{ echo '$ shasum -a 256 main-matte.png main-metal.png'; shasum -a 256 main-matte.png main-metal.png; } > "$HERE/finish-hashes.txt"
magick main-matte.png main-metal.png +append "$HERE/finish-main.png"
magick jolt-matte.png jolt-metal.png +append "$HERE/finish-jolteon.png"
[ -n "$PR41" ] && magick pr41-matte.png pr41-metal.png +append "$HERE/finish-pr41.png"

# 2. Camera and lights: Sculta builds the bottle, a Jolteon script frames and lights it.
"$MAIN" eval --strict --scene --out bottle.glb bottle.sculta > /dev/null
"$JOLT" eval shot.jolt --out bottle-jolteon.png > "$HERE/bottle-jolteon.txt" 2>&1
# 256 colours keep the picture under 100 KB for an issue.
magick bottle-jolteon.png -strip -colors 256 "$HERE/bottle-jolteon.png"
"$MAIN" render --scene --view iso --size 600 --out "$HERE/bottle-sculta.png" bottle.sculta > /dev/null

# 3. Label passes: what Sculta answers, and what Jolteon writes for the same two-part GLB.
{
  echo '$ sculta render --scene --pass segmentation --out seg.png passes.sculta'
  "$MAIN" render --scene --pass segmentation --out seg.png passes.sculta 2>&1 || echo "exit=$?"
  echo '$ sculta render --scene --view depth --out depth.png passes.sculta'
  "$MAIN" render --scene --view depth --out depth.png passes.sculta 2>&1 || echo "exit=$?"
  "$MAIN" eval --strict --scene --out passes.glb passes.sculta > /dev/null
  echo '$ jolteon render passes.glb --mode fast --env studio_3point --res 512x384 --out beauty.png --exr passes.exr'
  "$JOLT" render passes.glb --mode fast --env studio_3point --res 512x384 --out beauty.png --exr passes.exr 2>&1 | sed -n '1p'
  echo '$ python3 exr_channels.py passes.exr'
  python3 -I "$HERE/exr_channels.py" passes.exr
  echo '$ python3 exr_probe.py passes.exr'
  python3 -I "$HERE/exr_probe.py" passes.exr
} > "$HERE/passes.txt"

# 4. Handoff in plain glTF: the frame Sculta renders with --camera becomes a camera node, then two KHR_lights_punctual lights.
"$MAIN" render --scene --camera frame.json --out sculta-cam.png passes.sculta > /dev/null
python3 -I "$HERE/add_camera.py" passes.glb frame.json cam.glb
python3 -I "$HERE/add_lights.py" cam.glb lights.json lit.glb
{
  echo '$ jolteon render cam.glb --mode fast --env studio_3point --res 800x600'
  "$JOLT" render cam.glb --mode fast --env studio_3point --res 800x600 --out jolt-cam.png 2>&1 | sed -n '1,2p'
  echo '$ jolteon render lit.glb --mode fast --env studio_soft --env-ev -3 --res 800x600'
  "$JOLT" render lit.glb --mode fast --env studio_soft --env-ev -3 --res 800x600 --out jolt-lit.png 2>&1 | grep -E '^(OK|cam|lights)'
} > "$HERE/handoff.txt"
for n in sculta-cam jolt-cam jolt-lit; do magick "$n.png" -resize 50% -strip -colors 256 "$HERE/handoff-$n.png"; done

# 5. What main answers when a script asks for a camera or a light.
for s in 'camera()' 'sun()' 'env()' 'sky()' 'lamp()' 'spot()'; do
  echo "\$ echo '$s' | sculta eval --strict -"
  echo "$s" | "$MAIN" eval --strict - 2>&1 || true
done > "$HERE/errors-main.txt"
# 6. Label passes from Jolteon's EXR, same camera node: beauty, depth (near is light), one flat colour per part, normal.Z.
"$JOLT" render cam.glb --mode fast --env studio_3point --res 400x300 --out labels-beauty.png --exr labels.exr > /dev/null
python3 -I "$HERE/exr_to_png.py" labels.exr labels
for n in beauty depth instance normal-Z; do magick "labels-$n.png" -strip -colors 256 "$HERE/labels-$n.png"; done
{
  echo '$ python3 exr_channels.py labels.exr'; python3 -I "$HERE/exr_channels.py" labels.exr
  echo '$ python3 exr_probe.py labels.exr'; python3 -I "$HERE/exr_probe.py" labels.exr
} > "$HERE/labels.txt"

if [ -n "${GLTF_VALIDATE:-}" ]; then
  $GLTF_VALIDATE "$T"/matte.glb "$T"/metal.glb "$T"/bottle.glb "$T"/passes.glb "$T"/cam.glb "$T"/lit.glb | sed "s#$T#<tmp>#g" > "$HERE/validator.txt"
fi
rm -rf "$T"
