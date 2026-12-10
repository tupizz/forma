#!/bin/bash
# Rebuild the pictures for the #209 test report.
# usage: ./make-pictures.sh <sculta built from main 739a894> <forma built from #209 head ef4e52b>
# #209 is based before the Forma to Sculta rename and has no --camera, so its result is exported to GLB
# and drawn by main's renderer with the same camera. The font is macOS Arial Bold, read in place (not copied).
set -eu
MAIN="$1"; PR="$2"
FONTDIR=/System/Library/Fonts/Supplemental
cd "$(dirname "$0")"
{ for b in main pr209; do bin="$MAIN"; [ $b = pr209 ] && bin="$PR"
    echo "## $b"; echo '$ sculta eval --strict --scene cafe-builtin.sculta'; "$bin" eval --strict --scene cafe-builtin.sculta 2>&1 | head -1 || true; done
  echo '## pr209'; echo "\$ sculta eval --strict --scene --allow-import-dir $FONTDIR cafe-font.sculta"
  "$PR" eval --strict --scene --allow-import-dir "$FONTDIR" cafe-font.sculta 2>&1 | sed -E 's/OK \[[0-9.]+ms\]/OK [time masked]/'
} > runs.txt
# Before: the closest main can write, the built-in font in capitals and no accent.
"$MAIN" render --scene --camera camera.json --out before.png cafe-ascii.sculta > /dev/null
# After: #209 with font=, exported and drawn by main.
"$PR" eval --strict --scene --allow-import-dir "$FONTDIR" --out cafe-pr209.glb cafe-font.sculta > /dev/null
"$MAIN" render --scene --camera camera.json --allow-import-dir . --out after.png cafe-pr209-view.sculta > /dev/null
