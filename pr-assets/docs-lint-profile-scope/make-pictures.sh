#!/bin/bash
# Rebuild the picture and the lint output for this pull request.
# usage: ./make-pictures.sh <sculta built from main 739a894>
# The branch changes docs only, so its binary is the same as main's; the sculta-print output is in repro-main-739a894.txt.
set -uo pipefail
MAIN=$1
cd "$(dirname "$0")"
"$MAIN" render --scene --camera camera.json --out shelf.png picture-shelf.sculta > /dev/null
{ echo "\$ sculta lint --profile print --json shelf.sculta"; "$MAIN" lint --profile print --json shelf.sculta; } > lint-main.txt
