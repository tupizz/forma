#!/bin/bash
# Run from a fresh copy of the kit. BASE and HEAD are absolute paths to the two CLIs.
set -euo pipefail
: "${BASE:?path to baseline sculta}" "${HEAD:?path to candidate sculta}"
for build in base fix; do
  binary="$HEAD"
  if test "$build" = base; then binary="$BASE"; fi
  for case in shop shared reverse cartonmove rolled single authored mask vertex solid fallback; do
    case "$case" in
      shop|shared|reverse|cartonmove|rolled) "$binary" eval --strict --scene --out "$case-$build.glb" "$case.sculta" ;;
      *) "$binary" eval --strict --out "$case-$build.glb" "$case.sculta" ;;
    esac
  done
  cmp "rolled-$build.glb" "shop-$build.glb"
  if "$binary" eval --strict --scene --out "bad-$build.glb" bad.sculta; then exit 1; fi
  test ! -f "bad-$build.glb"
  "$binary" eval --strict --scene --out "again-$build.glb" shop.sculta
  cmp "again-$build.glb" "shop-$build.glb"
done
python3 check.py
if [[ -n "${BLENDER:-}" ]]; then
  "$BLENDER" -b --factory-startup -t 3 --python-exit-code 1 -P render.py
  python3 image_errors.py
fi
if [[ -n "${VALIDATE:-}" ]]; then node validate.cjs *.glb > validation.json; fi
