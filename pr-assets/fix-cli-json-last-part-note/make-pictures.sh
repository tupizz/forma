#!/bin/bash
# Rebuild every picture for #443 from two sculta binaries.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from the branch 641cd34>
set -eu
MAIN="$1"; BRANCH="$2"
cd "$(dirname "$0")"

# Left: the scene the script builds (both parts, rendered with --scene).
"$MAIN" render --scene --camera camera.json --out scene.png two-parts.sculta

# Right: what `eval --json --out` wrote without --scene, read back from the file itself.
"$MAIN" eval --json --out last.glb two-parts.sculta > main-json.txt 2> main-stderr.txt
"$MAIN" render --scene --allow-import-dir . --camera camera.json --out written.png reload-written-file.sculta

# The branch writes the same file; only its --json warnings change.
"$BRANCH" eval --json --out last-branch.glb two-parts.sculta > branch-json.txt 2> branch-stderr.txt
cmp last.glb last-branch.glb && echo "the branch writes a byte-identical last.glb"
rm last-branch.glb
python3 -c 'import json; [print(f, "warnings:", json.load(open(f))["warnings"]) for f in ("main-json.txt", "branch-json.txt")]'
