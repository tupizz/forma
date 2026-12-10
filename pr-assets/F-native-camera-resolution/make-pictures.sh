#!/bin/bash
# Rebuild the runs and pictures for the #160 test report.
# usage: ./make-pictures.sh <sculta built from main 739a894> <forma built from #160 head 09c19a8>
# #160 is based before --camera existed, so the comparison uses --size, the path it changes.
set -eu
MAIN="$1"; PR="$2"
cd "$(dirname "$0")"
mask() { sed -E 's/OK \[[0-9.]+ms\]/OK [time masked]/' | grep -v '^- \|^  tags\|^diff' || true; }
{ echo '## main 739a894'
  echo '$ sculta render --scene --camera camera-2049.json --out cam-2049.png part.sculta'; "$MAIN" render --scene --camera camera-2049.json --out cam-2049.png part.sculta 2>&1 | mask; echo "exit ${PIPESTATUS[0]}"
  echo '$ sculta render --scene --camera camera-2048.json --out cam-2048.png part.sculta'; "$MAIN" render --scene --camera camera-2048.json --out cam-2048.png part.sculta 2>&1 | mask; echo "exit ${PIPESTATUS[0]}"
  echo '$ sculta render --scene --size 4096 --view iso --out size-4096-main.png part.sculta'; "$MAIN" render --scene --size 4096 --view iso --out size-4096-main.png part.sculta 2>&1 | mask; echo "exit ${PIPESTATUS[0]}"
  echo "## #160 09c19a8"
  echo '$ forma render --scene --size 4096 --view iso --out size-4096-pr160.png part.sculta'; "$PR" render --scene --size 4096 --view iso --out size-4096-pr160.png part.sculta 2>&1 | mask; echo "exit ${PIPESTATUS[0]}"
  echo '$ forma render --scene --camera camera-2049.json --out cam-2049.png part.sculta'; "$PR" render --scene --camera camera-2049.json --out cam-2049.png part.sculta 2>&1 | mask; echo "exit ${PIPESTATUS[0]}"
} > runs.txt
python3 - <<'PY' >> runs.txt
from PIL import Image
a, b = Image.open("size-4096-main.png"), Image.open("size-4096-pr160.png")
print("PNG size asked 4096: main", a.size, "#160", b.size)
# The same part of the frame (the front corner and the bolt) at the same scale: main's 2048 image is enlarged 2x with nearest neighbour.
box4096 = (1900, 2650, 1900 + 800, 2650 + 600)
b.crop(box4096).save("after.png", optimize=True)
s = a.size[0] / 4096
a.crop(tuple(int(v * s) for v in box4096)).resize((800, 600), Image.NEAREST).save("before.png", optimize=True)
PY
rm -f size-4096-main.png size-4096-pr160.png cam-2048.png
