#!/bin/bash
# Rebuild every picture for #425 from two sculta binaries.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from the branch 5eb83c3>
set -eu
MAIN="$1"; BRANCH="$2"
cd "$(dirname "$0")"
render() { "$1" render --scene --camera camera.json --out "$3" "$2"; }

# The row on main: one number per instance, at 2, 3 and 4 instances.
render "$MAIN" inst2.sculta main-count-2.png
render "$MAIN" inst3.sculta before.png
render "$MAIN" inst4.sculta main-count-4.png

# before.png above is the three-instance script on main. After: on the branch it is an error,
# and the explicit per-instance form gives what the author meant.
"$BRANCH" eval --scene inst3.sculta > branch-inst3.txt 2>&1 || true
render "$BRANCH" inst3-per-instance.sculta after.png
