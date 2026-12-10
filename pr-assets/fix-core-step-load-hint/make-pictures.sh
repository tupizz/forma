#!/bin/bash
# Rebuild the pictures and texts for fix/core-step-load-hint.
# usage: ./make-pictures.sh <sculta from main 739a894> <sculta from the branch 0d45e67> <sculta-cad from main 739a894>
set -eu
MAIN="$1"; BRANCH="$2"; CAD="$3"
cd "$(dirname "$0")"
render() { "$1" render --scene --camera camera.json --allow-import-dir . --out "$3" "$2" > /dev/null; }

# A part written to STEP by Sculta itself.
"$MAIN" eval --strict --scene --out bracket.step bracket.sculta > /dev/null
render "$MAIN" bracket.sculta before.png

# What load() says about that file, on each build.
for b in main branch; do bin="$MAIN"; [ $b = branch ] && bin="$BRANCH"
  { echo '$ sculta eval --strict --allow-import-dir . load-step.sculta'; "$bin" eval --strict --allow-import-dir . load-step.sculta 2>&1 || true; } > "$b-load-step.txt"
done

# The route the branch names: sculta-cad import-step, then load() the .glb.
{ echo '$ sculta-cad import-step bracket.step --out bracket-from-step.glb'; "$CAD" import-step bracket.step --out bracket-from-step.glb 2>&1
  echo '$ sculta eval --strict --allow-import-dir . load-glb.sculta'; "$BRANCH" eval --strict --allow-import-dir . load-glb.sculta 2>&1 | sed -E 's/OK \[[0-9.]+ms\]/OK [time masked]/'; } > route.txt
render "$BRANCH" load-glb.sculta after.png
