#!/bin/bash
# Rebuild the picture and the lint output for this pull request.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from this branch 5b511d6>
set -euo pipefail
MAIN=$1; BRANCH=$2
cd "$(dirname "$0")"
# The picture is the same for both builds: only lint's report changed.
"$MAIN" render --camera camera.json --out block-cutaway.png picture.sculta > /dev/null
"$BRANCH" render --camera camera.json --out /tmp/block-cutaway-branch.png picture.sculta > /dev/null
cmp -s block-cutaway.png /tmp/block-cutaway-branch.png || echo "note: the two builds render the picture differently"
rm -f /tmp/block-cutaway-branch.png
"$MAIN" lint --json block.sculta > lint-block-main.json
"$BRANCH" lint --json block.sculta > lint-block-branch.json
sh repro-cavity.sh "$MAIN" > repro-main.txt
sh repro-cavity.sh "$BRANCH" > repro-branch.txt
