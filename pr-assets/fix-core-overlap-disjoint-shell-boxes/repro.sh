#!/bin/bash
# usage: ./repro.sh <sculta> : strict and --no-strict times for rows of separate spheres, and one row that overlaps
B=$1; T=$(mktemp -d)
for n in 10 20 30 43; do
  echo "p = sphere(1, segs=96, rings=48) | array($n, (3, 0, 0))" > $T/row.sculta
  s1=$("$B" eval $T/row.sculta 2>&1 | head -1); s2=$("$B" eval $T/row.sculta 2>&1 | head -1); ns=$("$B" eval --no-strict $T/row.sculta 2>&1 | head -1)
  echo "n=$n strict: $s1 | $s2 || no-strict: $ns"
done
echo "p = sphere(1, segs=96, rings=48) | array(5, (1.5, 0, 0))" > $T/overlap.sculta
echo "overlapping row, strict: $("$B" eval $T/overlap.sculta 2>&1 | head -1)"
rm -rf "$T"
