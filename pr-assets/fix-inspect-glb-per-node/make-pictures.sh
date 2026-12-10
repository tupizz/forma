#!/bin/bash
# Rebuild the picture and the inspect output for this pull request.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from this branch 67feed7>
set -euo pipefail
MAIN=$1; BRANCH=$2
cd "$(dirname "$0")"
# The picture: the same for both builds, since only inspect's report changed.
"$MAIN" render --scene --camera camera.json --out stack-cutaway.png picture.sculta > /dev/null
"$BRANCH" render --scene --camera camera.json --out /tmp/stack-cutaway-branch.png picture.sculta > /dev/null
cmp -s stack-cutaway.png /tmp/stack-cutaway-branch.png || echo "note: the two builds render the picture differently"
rm -f /tmp/stack-cutaway-branch.png
# The report: eval writes the GLB, then each build inspects it.
"$MAIN" eval --strict --scene --out stack.glb stack.sculta > eval-main.txt
for b in main branch; do
  bin=$MAIN; [ $b = branch ] && bin=$BRANCH
  "$bin" inspect stack.glb | sed -E 's/OK \[[0-9.]+ms\]/OK [..ms]/' > inspect-$b.txt
done
rm -f stack.glb
