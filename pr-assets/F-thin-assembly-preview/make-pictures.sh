#!/bin/bash
# Rebuild the pictures for the thin-panel design note from main's sculta.
# usage: ./make-pictures.sh <sculta built from main 739a894>
set -eu
MAIN="$1"
cd "$(dirname "$0")"

# The default preview of a flat gear pair: front and right are edge-on.
"$MAIN" render --strict --scene --view quad --size 600 --out quad.png gears.sculta > /dev/null

# The same scene through an oblique camera: the view a reviewer reaches for instead.
"$MAIN" render --strict --scene --camera camera-oblique.json --out oblique.png gears.sculta > /dev/null
