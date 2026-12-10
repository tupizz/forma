#!/bin/bash
# usage: repro-root.sh <mcp command...>
# Starts the server with --root <tmp>/root twice, once from <tmp>/elsewhere (outside the root) and once from inside the root,
# sends rel-root.jsonl, and lists the files each run wrote.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$(mktemp -d)" && pwd -P); mkdir -p "$R/root" "$R/elsewhere"
for where in elsewhere root; do
  echo "\$ cd $where && $(basename "$1") --root <tmp>/root < rel-root.jsonl"
  (cd "$R/$where" && "$@" --root "$R/root" < "$HERE/rel-root.jsonl" | sed "s#$R#<tmp>#g" | cut -c1-230 | tail -4)
  echo "files under root: $(cd "$R/root" && find . -type f | sort | tr '\n' ' ')"
  echo "files under elsewhere: $(cd "$R/elsewhere" && find . -type f | sort | tr '\n' ' ')"
  rm -rf "$R/root"/* "$R/elsewhere"/* "$R/escape.glb"
done
rm -rf "$R"
