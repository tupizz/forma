#!/bin/bash
# usage: ./make-pictures.sh <sculta main> <sculta branch> : the picture, and cup.sculta in both modes on both builds
cd "$(dirname "$0")"
"$1" render --scene --no-strict --allow-import-dir . --camera camera.json --out cup.png picture-cup.sculta > /dev/null 2>&1
for b in main branch; do bin=$1; [ $b = branch ] && bin=$2
  { echo '$ sculta eval --allow-import-dir . cup.sculta'; "$bin" eval --allow-import-dir . cup.sculta 2>&1; echo "exit=$?"
    echo '$ sculta eval --no-strict --allow-import-dir . cup.sculta'; "$bin" eval --no-strict --allow-import-dir . cup.sculta 2>&1; echo "exit=$?"
  } | sed -E 's/\[[0-9.]+ms\]/[t]/' > eval-$b.txt
done
