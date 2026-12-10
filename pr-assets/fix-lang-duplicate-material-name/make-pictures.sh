#!/bin/bash
# Rebuild every picture for #426 from two sculta binaries.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from the branch 9432348>
set -eu
MAIN="$1"; BRANCH="$2"
cd "$(dirname "$0")"
render() { "$1" render --scene --camera camera.json --out "$3" "$2"; }

# Before: the Blender-habit script on main. The second box asks for "wood" by name and gets grey.
render "$MAIN" two-woods.sculta before.png

# The branch changes no output, only adds a warning: same picture, and the warning text.
render "$BRANCH" two-woods.sculta branch-same-script.png
cmp before.png branch-same-script.png && echo "branch renders two-woods.sculta byte-identically to main" && rm branch-same-script.png
"$BRANCH" eval --strict --scene two-woods.sculta > branch-warning.txt 2>&1

# After: what the author meant, written as the warning asks (repeat the arguments).
render "$BRANCH" two-woods-repeated.sculta after.png
