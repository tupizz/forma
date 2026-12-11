#!/bin/bash
# usage: ./make-pictures.sh <sculta main> <sculta branch> : picture (labels added with ImageMagick), GLB node names, both builds' output
cd "$(dirname "$0")"; A=/System/Library/Fonts/Supplemental/Arial.ttf; T=$(mktemp -d)
"$1" render --scene --camera camera.json --out scene.png picture.sculta > /dev/null
magick scene.png -font $A -pointsize 22 -fill '#b25a10' -annotate +560+62 'peg_0 (part)' -fill '#1d4f99' -annotate +120+232 'peg_0' -annotate +290+270 'peg_1' scene-labelled.png
for b in main branch; do bin=$1; [ $b = branch ] && bin=$2
  { echo '$ sculta eval --scene --out collision.glb collision.sculta'; "$bin" eval --scene --out $T/c.glb collision.sculta > $T/out.txt 2>&1; rc=$?; sed -E 's/\[[0-9.]+ms\]/[t]/' $T/out.txt; echo "exit=$rc"
    [ -f $T/c.glb ] && python3 -I -c "import json,struct,sys; d=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+n]); print('glTF node names:', [x.get('name') for x in g['nodes']])" $T/c.glb
    printf '_p = cyl(0.5, 2)\ninst(_p, at=[(0, 0, 1.5), (2, 0, 1.5)], name="peg")\npeg_1 = box(1, 1, 1, at=(5, 5, 5))\n' > $T/r.sculta
    echo '$ sculta eval reversed.sculta   # the instances first, then a part peg_1'; "$bin" eval $T/r.sculta 2>&1 | sed -E 's/\[[0-9.]+ms\]/[t]/' | head -2
    rm -f $T/c.glb; } > eval-$b.txt
done; rm -rf $T
