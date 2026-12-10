#!/bin/bash
# Rebuild the two pictures and the eval output for this issue.
# usage: ./make-pictures.sh <sculta built from main 739a894>
set -uo pipefail
B=$1
cd "$(dirname "$0")"
"$B" render --scene --camera camera.json --out relief-plane.png picture-plane.sculta > /dev/null
"$B" render --scene --camera camera.json --out band-13.150.png picture-band.sculta > /dev/null
{ for s in cut-13.100 cut-13.150; do
    echo "\$ sculta eval $s.sculta"; "$B" eval $s.sculta > o.txt 2>&1; rc=$?
    sed -E 's/OK \[[0-9.]+ms\]/OK [..ms]/' o.txt; echo "exit=$rc"
  done; } > eval-main.txt
rm -f o.txt
