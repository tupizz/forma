#!/bin/bash
# Rebuild the two export pictures and the answers for this pull request.
# usage: ./make-pictures.sh <sculta-mcp built from main 739a894> <sculta-mcp built from this branch 2b89d60>
# picture-requests.jsonl: eval a two-part scene, export with scene and size as strings, then with real types.
set -euo pipefail
MAIN=$1; BRANCH=$2
cd "$(dirname "$0")"
HERE=$PWD
for b in main branch; do
  bin=$MAIN; [ $b = branch ] && bin=$BRANCH
  T=$(mktemp -d)
  (cd "$T" && "$bin" < "$HERE/picture-requests.jsonl") \
    | python3 -c '
import json, sys
for line in sys.stdin:
    r = json.loads(line)
    if "result" in r and "content" in r["result"]:
        print(r["id"], "isError=%s" % r["result"].get("isError", False), r["result"]["content"][0]["text"])
' | sed -E 's/ \[[0-9.]+ms\]//' > answers-$b.txt
  echo "files written: $(cd "$T" && ls | tr "\n" " ")" >> answers-$b.txt
  # The pictures come from main: on the branch the string call is refused and writes nothing.
  if [ $b = main ]; then cp "$T/export-strings.png" "$T/export-asked.png" .; fi
  rm -rf "$T"
done
