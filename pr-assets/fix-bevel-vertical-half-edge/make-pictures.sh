#!/bin/bash
# Rebuild the two pictures and the eval output for this pull request.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from this branch 5c1355f>
set -uo pipefail
MAIN=$1; BRANCH=$2
cd "$(dirname "$0")"
"$MAIN" render --scene --camera camera.json --out plate-end-main.png picture-plate.sculta > /dev/null 2>&1
"$BRANCH" render --scene --camera camera.json --out plate-end-branch.png picture-plate.sculta > /dev/null 2>&1
for b in main branch; do
  bin=$MAIN; [ $b = branch ] && bin=$BRANCH
  for s in plate plate-3.5; do
    echo "\$ sculta eval --strict $s.sculta"; "$bin" eval --strict $s.sculta 2>&1
  done | sed -E 's/OK \[[0-9.]+ms\]/OK [..ms]/' > eval-$b.txt
done
