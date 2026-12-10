#!/bin/bash
# Rebuild the pictures for the #389 test report: the gear drawing on main and on #389 merged onto main.
# usage: ./make-pictures.sh <sculta built from main 739a894> <sculta built from #389 merged onto 739a894>
# Needs rsvg-convert and Python with Pillow.
set -eu
MAIN="$1"; PR="$2"
cd "$(dirname "$0")"
"$MAIN" draw --strict --scene --out gears-main.svg gears.sculta > /dev/null
"$PR" draw --strict --scene --out gears-pr389.svg gears.sculta > /dev/null
for b in main pr389; do rsvg-convert -w 2400 -h 1800 "gears-$b.svg" -o "full-$b.png"; done
# Crop the ISOMETRIC 3/4 panel (SVG x 600..1180, y 450..880 at 2x) to 800x600; the other three panels do not change.
python3 - <<'PY'
from PIL import Image
for b, out in [("main", "before.png"), ("pr389", "after.png")]:
    Image.open(f"full-{b}.png").convert("RGB").crop((1216, 900, 2363, 1760)).resize((800, 600), Image.LANCZOS).save(out, optimize=True)
PY
rm full-main.png full-pr389.png
