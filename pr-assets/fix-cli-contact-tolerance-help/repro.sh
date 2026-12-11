#!/bin/bash
# The --contact-tolerance help line, and the gaps lint reports, for one sculta build.
# usage: ./repro.sh <sculta binary> ; writes nothing, prints everything
set -uo pipefail
B=$1; T=$(mktemp -d)
echo '$ sculta --help | grep -A1 "^--contact-tolerance L"'; "$B" --help | grep -A1 '^--contact-tolerance L'
for g in 0.006 0.007 0.010 0.011; do
  printf 'wall = box(20, 1, 5)\ntrim = box(1, 1, 1, at=(0, 1+%s, 0))\n' $g > "$T/gap.sculta"
  for p in general mechanical; do
    echo "\$ sculta lint --profile $p gap.sculta   # gap $g m"
    "$B" lint --profile $p "$T/gap.sculta" | grep -E 'contacts:|^OK|findings' | head -2
  done
done
printf 'wall = box(20, 1, 5)\ntrim = box(1, 1, 1, at=(0, 1.006, 0))\nfar = box(1, 1, 1, at=(40, 0, 0))\n' > "$T/far.sculta"
echo '$ sculta lint far.sculta   # gap 0.006 m, a third part 40 m away more than doubles the scene diagonal'
"$B" lint "$T/far.sculta" | grep -o 'trim<->wall=[A-Z_]*([0-9.]*)'
rm -rf "$T"
