#!/bin/bash
# Rebuild the pictures and the lint output for this pull request.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from this branch 7816d75>
# The branch changes docs and one test only, so both builds must give the same pixels and the same lint.
set -euo pipefail
MAIN=$1; BRANCH=$2
cd "$(dirname "$0")"
TMP=$(mktemp -d)
render() { # camera script out
  "$MAIN" render --scene --camera "$1" --out "$3" "$2" > /dev/null
  "$BRANCH" render --scene --camera "$1" --out "$TMP/$3" "$2" > /dev/null
  cmp -s "$3" "$TMP/$3" || echo "note: the two builds render $3 differently"
}
render camera-overview.json picture-overview.sculta overview.png
render camera.json picture-turned.sculta section-turned.png
render camera.json picture-both-turned.sculta section-both-turned.png
for s in turned both-turned; do
  "$MAIN" lint --json $s.sculta > lint-$s-main.json || true
  "$BRANCH" lint --json $s.sculta > lint-$s-branch.json || true
  cmp -s lint-$s-main.json lint-$s-branch.json || echo "note: the two builds lint $s.sculta differently"
done
rm -rf "$TMP"
