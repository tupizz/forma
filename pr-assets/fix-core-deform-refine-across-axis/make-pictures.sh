#!/bin/bash
# usage: ./make-pictures.sh <sculta on main> <sculta on the branch> : gear.png, three wireframes of the twisted gear; box.png, the twisted box in Sculta's renderer
cd "$(dirname "$0")"; A=/System/Library/Fonts/Supplemental/Arial.ttf; T=$(mktemp -d)
panel() { # <sculta> <script> <name> <label>
  "$1" eval --json "$2" --out "$T/$3.glb" > "$T/$3.json"
  tris=$(python3 -I -c 'import json,sys; print("{:,}".format(json.load(open(sys.argv[1]))["parts"]["g"]["tris"]))' "$T/$3.json")
  python3 -I wire.py "$T/$3.glb" "$T/$3.svg" 0,-0.9,-1 420
  rsvg-convert "$T/$3.svg" | magick - -trim +repage -bordercolor white -border 16x10 "$T/$3.png"
  magick "$T/$3.png" -gravity south -background white -splice 0x56 -font $A -pointsize 19 -fill '#222' \
    -annotate +0+28 "$4" -annotate +0+5 "$tris triangles" "$T/l-$3.png"
}
panel "$1" gear-subdivs2.sculta main-2 "main, subdivs=2"
panel "$2" gear-subdivs2.sculta fix-2 "this branch, subdivs=2"
panel "$2" gear-subdivs24.sculta fix-24 "this branch, subdivs=24"
magick "$T/l-main-2.png" "$T/l-fix-2.png" "$T/l-fix-24.png" +append gear.png
for b in main:"$1" fix:"$2"; do
  n=${b%%:*}; bin=${b#*:}
  "$bin" render --view front --size 320 --out "$T/box-$n.png" box-twist24.sculta > /dev/null
  "$bin" eval --json box-twist24.sculta > "$T/box-$n.json"
  label=$(python3 -I -c 'import json,sys; g=json.load(open(sys.argv[1]))["parts"]["g"]; print("{:,} triangles, volume {:.1f} mm3".format(g["tris"], g["volume"]))' "$T/box-$n.json")
  name=$([ $n = main ] && echo "main" || echo "this branch")
  magick "$T/box-$n.png" -gravity south -background white -splice 0x52 -font $A -pointsize 17 -fill '#222' \
    -annotate +0+27 "$name, subdivs=24" -annotate +0+5 "$label" "$T/lb-$n.png"
done
magick "$T/lb-main.png" "$T/lb-fix.png" +append box.png
rm -rf "$T"
