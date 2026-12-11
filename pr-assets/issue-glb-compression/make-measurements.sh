#!/bin/bash
# Export four scenes with Sculta, compress each GLB three ways, measure raw / gzip / brotli sizes,
# validate every file, and load each variant back into Sculta.
# usage: ./make-measurements.sh <sculta> <gltf-transform> <gltfpack> [<validator command>]
# Tools used for the numbers: @gltf-transform/cli 4.5.1, gltfpack 1.3 (npm), gzip -9, brotli -q 11,
# Khronos gltf-validator 2.0.0-dev.3.10.
set -eu
SCULTA="$1"; GT="$2"; PACK="$3"; VALIDATE="${4:-}"
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
cd "$T"
for s in desk kitchen scatter donut; do
  cp "$HERE/$s.sculta" .
  "$SCULTA" eval --strict --scene --out "$s.glb" "$s.sculta" > /dev/null
  "$GT" quantize "$s.glb" "$s-quantize.glb" > /dev/null 2>&1
  "$GT" meshopt "$s.glb" "$s-meshopt.glb" > /dev/null 2>&1
  "$GT" draco "$s.glb" "$s-draco.glb" > /dev/null 2>&1
done
{
  printf "%-18s %9s %9s %9s\n" file raw gzip-9 brotli-11
  for s in desk kitchen scatter donut; do
    for v in "" -quantize -meshopt -draco; do
      f="$s$v.glb"
      printf "%-18s %9d %9d %9d\n" "$f" "$(wc -c < "$f")" "$(gzip -9 -c "$f" | wc -c)" "$(brotli -q 11 -c "$f" | wc -c)"
    done
  done
} > "$HERE/sizes.txt"
{
  for v in "" -quantize -meshopt -draco; do
    echo "g = load_scene(\"desk$v.glb\")" > "load$v.sculta"
    echo "\$ sculta eval --strict --allow-import-dir . load$v.sculta   # g = load_scene(\"desk$v.glb\")"
    "$SCULTA" eval --strict --allow-import-dir . "load$v.sculta" 2>&1 | head -1 | sed -E 's/OK \[[0-9.]+ms\]/OK [<time>]/' || true
  done
  "$GT" copy desk-meshopt.glb desk-copied.glb > /dev/null 2>&1
  echo 'g = load_scene("desk-copied.glb")' > load-copied.sculta
  echo '$ gltf-transform copy desk-meshopt.glb desk-copied.glb'
  echo '$ sculta eval --strict --allow-import-dir . load-copied.sculta   # g = load_scene("desk-copied.glb")'
  "$SCULTA" eval --strict --allow-import-dir . load-copied.sculta 2>&1 | head -1 | sed -E 's/OK \[[0-9.]+ms\]/OK [<time>]/' || true
} > "$HERE/load-$(basename "$SCULTA").txt"
if [ -n "$VALIDATE" ]; then
  $VALIDATE "$T"/*.glb | sed "s#$T/##g" > "$HERE/validator.txt" || true
fi
"$SCULTA" render --scene --view iso --size 500 --out "$HERE/desk-sculta.png" desk.sculta > /dev/null
python3 -I "$HERE/size_chart.py" "$HERE/sizes.txt" chart.svg
if command -v rsvg-convert > /dev/null; then
  rsvg-convert chart.svg -o chart.png && magick chart.png -strip -colors 256 "$HERE/size-chart.png"
fi
rm -rf "$T"
