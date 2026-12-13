#!/usr/bin/env bash
# Run each build into a separate set of directories.
set -euo pipefail
kit="$(cd "$(dirname "$0")" && pwd)"
cli="$1"
tag="$2"
mkdir -p "$3"
cd "$3"
: "${PY:=python3}"
"$PY" "$kit/cabinet.py" "$cli" "cab-$tag" > "cab-$tag.log"
"$PY" "$kit/seams.py" "$tag" > "seams-$tag.log"
"$PY" "$kit/tie.py" "tie-$tag" "$cli" > "tie-$tag.log"
for test in adverse fold slot limits;do
  folder="$test"
  if [[ "$test" == adverse ]];then folder=bars;fi
  "$PY" "$kit/$test.py" "$folder-$tag" "$cli" > "$test-$tag.log"
done
"$PY" "$kit/render.py" "$cli" "controls-$tag" > "controls-$tag.log"
awk '/blocked True/{n++;f+=($2>0);c+=$2}END{print "Cabinet obscured views",n,"with changes",f,"pixels",c}' "cab-$tag.log"
cat "tie-$tag.log" "adverse-$tag.log" "limits-$tag.log"
