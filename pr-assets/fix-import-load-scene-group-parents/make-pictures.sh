#!/bin/bash
# Rebuild every picture for #442 from two sculta binaries.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from the branch cf94ad5>
set -eu
MAIN="$1"; BRANCH="$2"
cd "$(dirname "$0")"
render() { "$1" render --scene --allow-import-dir . --camera camera.json --out "$3" "$2"; }

# The source file: house > floor > a and house > roof > b, written by group().
"$MAIN" eval --scene --out house.glb house.sculta

# Round trip on each build: load_scene() the file and export it again with --scene.
for build in main branch; do
  bin="$MAIN"; [ "$build" = branch ] && bin="$BRANCH"
  "$bin" eval --scene --allow-import-dir . --out "reloaded-$build.glb" reload.sculta
  # Stand-in for an editor or engine: turn the "house" node 40 degrees (only for the picture).
  python3 turn_node.py "reloaded-$build.glb" "turned-$build.glb" house 40
  render "$bin" "view-$build.sculta" "after-turn-$build.png"
done
cp after-turn-main.png before.png
cp after-turn-branch.png after.png

# What the author expects: the source file turned the same way looks like the branch's result.
python3 turn_node.py house.glb turned-source.glb house 40
render "$MAIN" view-source.sculta source-turned.png
cmp source-turned.png after.png && echo "the branch's turned round trip renders byte-identically to the turned source file"
rm after-turn-main.png after-turn-branch.png source-turned.png
