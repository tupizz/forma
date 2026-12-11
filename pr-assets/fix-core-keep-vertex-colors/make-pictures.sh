#!/bin/bash
# usage: ./make-pictures.sh <main sculta> <branch sculta>
# Renders the five-sphere strip and the box pictures with one camera on both builds, and writes
# the GLB attributes of every script on both builds to glb-attributes.txt.
cd "$(dirname "$0")"; A=/System/Library/Fonts/Supplemental/Arial.ttf; T=$(mktemp -d)
label() { magick "$1" -gravity south -background white -splice 0x34 -font $A -pointsize 20 -fill '#222' -annotate +0+6 "$2" "$3"; }
for side in main:"$1" branch:"$2"; do
  s=${side%%:*}; B=${side#*:}
  for f in 1-painted:"painted" 2-mirror-apart:"mirror(x), apart" 3-mirror-overlap:"mirror(x), overlapping" 4-decimate:"decimate(0.5)" 5-add:"add(box)" 6-box-added:"add(box) at the top" 7-box-cut:"cut(box) at the top"; do
    n=${f%%:*}; l=${f#*:}
    "$B" render --scene --camera camera.json --out $T/$s-$n.png $n.sculta > /dev/null
    label $T/$s-$n.png "$l" $T/l-$s-$n.png
    "$B" eval $n.sculta --out $T/$s-$n.glb > /dev/null 2>&1
    python3 -I -c "
import json,struct,sys; d=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+n])
print(sys.argv[2], [sorted(p['attributes']) for m in g['meshes'] for p in m['primitives']])" $T/$s-$n.glb "$s $n.sculta:"
  done
  magick $T/l-$s-1-painted.png $T/l-$s-2-mirror-apart.png $T/l-$s-3-mirror-overlap.png $T/l-$s-4-decimate.png $T/l-$s-5-add.png +append strip-$s.png
  magick $T/l-$s-6-box-added.png $T/l-$s-7-box-cut.png +append box-$s.png
done > glb-attributes.txt
rm -rf "$T"
