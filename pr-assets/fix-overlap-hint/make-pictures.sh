#!/bin/bash
# Rebuild the picture and the messages for this pull request.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from this branch 2bb7ab8>
set -uo pipefail
MAIN=$1; BRANCH=$2
cd "$(dirname "$0")"
TMP=$(mktemp -d)
# The picture: the same for both builds, since only the message text changed.
"$MAIN" render --scene --camera camera.json --out rattle-cutaway.png picture-rattle.sculta > /dev/null
"$BRANCH" render --scene --camera camera.json --out "$TMP/r.png" picture-rattle.sculta > /dev/null
cmp -s rattle-cutaway.png "$TMP/r.png" || echo "note: the two builds render the picture differently"
rm -rf "$TMP"
# The messages, with timings blanked.
for b in main branch; do
  bin=$MAIN; [ $b = branch ] && bin=$BRANCH
  {
    for s in rattle array; do
      echo "\$ sculta eval --strict $s.sculta"; "$bin" eval --strict $s.sculta 2>&1
      echo "\$ sculta eval --no-strict $s.sculta  (WARN line only)"; "$bin" eval --no-strict $s.sculta 2>&1 | grep WARN
    done
    echo "\$ sculta eval --strict rattle-union.sculta"; "$bin" eval --strict rattle-union.sculta 2>&1
    echo "\$ sculta eval --strict rattle-split.sculta"; "$bin" eval --strict rattle-split.sculta 2>&1 | head -1
    echo "\$ sculta eval --strict array-union.sculta"; "$bin" eval --strict array-union.sculta 2>&1 | head -1
  } | sed -E 's/OK \[[0-9.]+ms\]/OK [..ms]/' > messages-$b.txt
done
