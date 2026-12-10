#!/bin/bash
# No pictures for this pull request: the change is one error message. This rebuilds the text it shows.
# usage: ./make-output.sh <sculta built from main 739a894> <sculta built from the branch 96842c7>
set -u
MAIN="$1"; BRANCH="$2"
cd "$(dirname "$0")"
for b in main branch; do
  bin="$MAIN"; [ "$b" = branch ] && bin="$BRANCH"
  { echo '$ sculta eval undo.sc'; "$bin" eval undo.sc 2>&1; echo "exit $?"
    echo '$ sculta eval --dialect compact undo.scc'; "$bin" eval --dialect compact undo.scc 2>&1; echo "exit $?"
  } > "$b.txt"
done
