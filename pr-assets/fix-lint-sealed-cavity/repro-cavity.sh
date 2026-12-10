#!/bin/sh
# usage: repro-cavity.sh <sculta binary>
B="$1"
while IFS= read -r code; do
  printf '$ printf %%s\\n %s | sculta lint --json -\n' "'$code'"
  printf '%s\n' "$code" | "$B" lint --json - 2>&1 | head -1
done <<'CASES'
carton = box(70, 40, 120) | cut(box(69, 39, 119))
block = box(4, 4, 4) | cut(sphere(1))
block = box(4, 4, 4) | cut(box(1, 1, 1, at=(-1, 0, 0))) | cut(box(1, 1, 1, at=(1, 0, 0)))
_hollow = box(4, 4, 4) | cut(box(2, 2, 2)); inst(_hollow, at=[(0, 0, 0), (10, 0, 0)])
two = box(1, 1, 1) | add(box(1, 1, 1, at=(4, 0, 0)))
two = box(4, 4, 4) | cut(box(2, 2, 2)) | add(box(1, 1, 1, at=(6, 0, 0)))
cup = cyl(1.2, 2.4, segs=24) | shell(0.15)
CASES
