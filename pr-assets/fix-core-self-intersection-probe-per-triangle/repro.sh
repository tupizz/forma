#!/bin/bash
# usage: ./repro.sh <label>=<path to sculta> ...
# Strict `sculta eval` time for rows of 10, 20, 30 and 43 separate spheres, best of three runs,
# with the builds interleaved so a change in machine load hits all of them alike; then the
# --no-strict time of the first build.
T=$(mktemp -d)
best() { # best <sculta> [flags]: fastest of three runs, as "OK [<ms>ms]"
  local b=$1; shift; local m=""
  for _ in 1 2 3; do
    r=$("$b" eval "$@" "$T/row.sculta" 2>&1 | head -1)
    v=$(echo "$r" | sed -nE 's/^OK \[([0-9.]+)ms\].*/\1/p')
    [ -z "$v" ] && { echo "$r"; return; }
    if [ -z "$m" ] || awk "BEGIN{exit !($v < $m)}"; then m=$v; fi
  done
  echo "OK [${m}ms]"
}
for n in 10 20 30 43; do
  echo "p = sphere(1, segs=96, rings=48) | array($n, (3, 0, 0))" > "$T/row.sculta"
  for lb in "$@"; do echo "${lb%%=*} n=$n strict: $(best "${lb#*=}")"; done
  first=$1; echo "${first%%=*} n=$n no-strict: $(best "${first#*=}" --no-strict)"
done
rm -rf "$T"
