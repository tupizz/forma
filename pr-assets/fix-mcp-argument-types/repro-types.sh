#!/bin/bash
# usage: repro-types.sh <mcp command...>
# Runs arg-types.jsonl in a clean temporary folder, prints the first line of each answer and the size of each PNG written.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d); cd "$T"
"$@" < "$HERE/arg-types.jsonl" | python3 -c '
import json, sys
for line in sys.stdin:
    r = json.loads(line)
    if "result" in r and "content" in r["result"]:
        print(r["id"], "isError=%s" % r["result"].get("isError", False), r["result"]["content"][0]["text"].splitlines()[0])
'
for f in ./*.png; do [ -e "$f" ] && python3 -c 'import struct, sys; b = open(sys.argv[1], "rb").read(24); print(sys.argv[1], "x".join(map(str, struct.unpack(">II", b[16:24]))))' "$f"; done
cd / && rm -rf "$T"
