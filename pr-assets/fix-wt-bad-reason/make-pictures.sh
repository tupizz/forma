#!/bin/bash
# Rebuild the three pictures and the inspect lines for this pull request.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from this branch f3fef1c>
# The meshes are invalid on purpose, so the pictures need --no-strict.
set -uo pipefail
MAIN=$1; BRANCH=$2
cd "$(dirname "$0")"
TMP=$(mktemp -d)
pic() { # camera script out
  "$MAIN" render --no-strict --scene --camera "$1" --out "$3" "$2" > /dev/null 2>&1
  "$BRANCH" render --no-strict --scene --camera "$1" --out "$TMP/$3" "$2" > /dev/null 2>&1
  cmp -s "$3" "$TMP/$3" || echo "note: the two builds render $3 differently"
}
pic camera-bowtie.json picture-bowtie.sculta bowtie.png
pic camera-flipped.json picture-flipped.sculta flipped.png
pic camera-flipped.json picture-tetra.sculta tetra.png
rm -rf "$TMP"
for b in main branch; do
  bin=$MAIN; [ $b = branch ] && bin=$BRANCH
  for m in bowtie flipped tetra; do
    echo "\$ sculta inspect $m.obj | sed -n 2p"; "$bin" inspect $m.obj | sed -n 2p
  done > inspect-$b.txt
done
