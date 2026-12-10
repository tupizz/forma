#!/bin/bash
# Rebuild every picture and hint text for fix/core-open-import-hint from two sculta binaries.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from the branch d84042f>
set -eu
MAIN="$1"; BRANCH="$2"
cd "$(dirname "$0")"
render() { "$1" render --scene --camera camera.json --allow-import-dir . "${@:4}" --out "$3" "$2"; }

# The hint each build gives for the open box (no top face, rim at z = 1).
for b in main branch; do
  bin="$MAIN"; [ "$b" = branch ] && bin="$BRANCH"
  { echo '$ echo '\''p = load("openbox.obj")'\'' | sculta eval --allow-import-dir . -'
    echo 'p = load("openbox.obj")' | "$bin" eval --allow-import-dir . - 2>&1 || true
    echo '$ echo '\''p = load("openbox.obj") | solidify(0.05)'\'' | sculta eval --allow-import-dir . -'
    echo 'p = load("openbox.obj") | solidify(0.05)' | "$bin" eval --allow-import-dir . - 2>&1 | sed -E 's/OK \[[0-9.]+ms\]/OK [time masked]/'
  } > "$b-hint.txt"
done

# Before: the open box strict mode rejects, drawn with --no-strict.
# The red tube on the four open rim edges is a picture-only marker from openbox-marked.sculta, not part of the repro.
render "$MAIN" openbox-marked.sculta before.png --no-strict
render "$BRANCH" openbox-marked.sculta branch-same-open.png --no-strict
cmp before.png branch-same-open.png && echo "branch draws the open box byte-identically to main" && rm branch-same-open.png

# After: what the branch hint asks for, | solidify(0.05), which passes strict mode.
render "$BRANCH" openbox-solidified.sculta after.png
render "$MAIN" openbox-solidified.sculta main-same-solid.png
cmp after.png main-same-solid.png && echo "main draws the solidified box byte-identically to the branch" && rm main-same-solid.png
