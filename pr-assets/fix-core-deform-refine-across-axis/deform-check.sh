#!/bin/bash
# usage: ./deform-check.sh <sculta> : ok, watertight, non-manifold edges, degenerate faces, volume and triangles for each deform case
for src in 'g = gear(20, module=2, h=10)' 'g = gear(20, module=2, h=10) | deform("twist", axis=z, angle=7.676, subdivs=SD)' 'g = box(10,10,40) | deform("twist", axis=z, angle=90, subdivs=SD)' 'g = box(10,10,40) | deform("taper", axis=z, factor=0.5, subdivs=SD)' 'g = cylinder(5, 40) | deform("bend", axis=z, angle=90, subdivs=SD)' 'g = box(40,6,6) | deform("bend", axis=x, angle=180, subdivs=SD)'; do
  for sd in 0 2 24; do
    printf 'units("mm")\n%s\n' "${src//SD/$sd}" | "$1" eval --json - 2>&1 | python3 -I "$(dirname "$0")/evalrow.py" "${src//SD/$sd}"
    case $src in *SD*) ;; *) break;; esac
  done
done
