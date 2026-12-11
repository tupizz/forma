#!/bin/bash
# usage: ./make-pictures.sh <sculta main> <sculta branch> : picture and both builds' output
cd "$(dirname "$0")" && python3 make-scripts.py
"$1" render --scene --camera camera.json --out tiles-inst.png tiles-inst.sculta > /dev/null
for b in main branch; do bin=$1; [ $b = branch ] && bin=$2
  { echo '$ sculta eval tiles-at.sculta'; "$bin" eval tiles-at.sculta 2>&1; echo "exit=$?"
    echo '$ sculta eval tiles-inst.sculta'; "$bin" eval tiles-inst.sculta 2>&1; echo "exit=$?"; } > eval-$b.txt
done
