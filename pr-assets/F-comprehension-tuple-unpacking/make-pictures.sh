#!/bin/bash
# Rebuild the runs and the picture for the tuple-unpacking design note.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from #391 head 0fa74bb>
set -u
MAIN="$1"; PR="$2"
cd "$(dirname "$0")"
{ for b in main pr391; do bin="$MAIN"; [ $b = pr391 ] && bin="$PR"
    echo "## $b"
    for f in unpack index written-out; do echo "\$ sculta eval --scene $f.sculta"; "$bin" eval --scene $f.sculta 2>&1 | sed -E 's/OK \[[0-9.]+ms\]/OK [time masked]/' | grep -v '^  tags\|^diff'; done
  done; } > runs.txt
# What `for (x, z) in pairs` is meant to build, written out by hand: the only form that works on both builds.
"$MAIN" render --scene --camera camera.json --out intended.png written-out.sculta > /dev/null
