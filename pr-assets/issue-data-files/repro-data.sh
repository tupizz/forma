#!/bin/bash
# Usage: repro-data.sh <sculta command...>
# Writes four small input files to a temporary folder shown as <tmp>, then asks Sculta to read each one.
set -u
[ $# -ge 1 ] || { echo "usage: $0 <sculta command...>" >&2; exit 2; }
CMD=("$@")
T=$(mktemp -d); O=$(mktemp -d); trap 'rm -rf "$T" "$O"' EXIT
here=$(cd "$(dirname "$0")" && pwd)
cp "$here/relief.asc" "$T/"; cp "$here/relief.asc" "$O/outside.asc"
printf 'name,width,depth\nsmall,40,30\nlarge,80,45\n' > "$T/variants.csv"
printf '{"width": 40, "depth": 30}\n' > "$T/params.json"
printf '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0 L2 0 L0 1 Z"/></svg>\n' > "$T/triangle.svg"
printf '0\nSECTION\n2\nENTITIES\n0\nLINE\n8\nwalls\n10\n0\n20\n0\n11\n5\n21\n0\n0\nENDSEC\n0\nEOF\n' > "$T/plan.dxf"
run() { # <label> <script text>
  printf '%s\n' "$2" > "$T/s.sculta"
  echo "\$ sculta eval --allow-import-dir <tmp> $1"
  echo "  $2" | sed "s#$O#<other>#g"
  (cd "$T" && "${CMD[@]}" eval --allow-import-dir "$T" s.sculta 2>&1) | sed "s#$T#<tmp>#g; s#$O#<other>#g" | cut -c1-220 | head -2
  echo
}
run csv 't = load("variants.csv")'
run json 't = load("params.json")'
run svg 't = load("triangle.svg")'
run dxf 't = load("plan.dxf")'
run asc 't = load("relief.asc")'
run heightfield 't = heightfield("relief.asc", base=0)'
run heightfield-outside "t = heightfield(\"$O/outside.asc\", base=0)"
echo '$ sculta eval --no-fs  (heightfield of relief.asc)'
(cd "$T" && printf 't = heightfield("relief.asc", base=0)\n' | "${CMD[@]}" eval --no-fs - 2>&1) | cut -c1-220 | head -1
echo
echo '$ { printf "w = 80\nd = 45\n"; cat model.sculta; } | sculta eval -   (a parameter row today: generated assignments in front of the script)'
printf 'b = box(w, d, 10)\n' > "$T/model.sculta"
{ printf 'w = 80\nd = 45\n'; cat "$T/model.sculta"; } | (cd "$T" && "${CMD[@]}" eval - 2>&1) | cut -c1-220 | head -2
