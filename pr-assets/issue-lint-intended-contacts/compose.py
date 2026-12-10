#!/usr/bin/env python3
"""Put the three renders side by side with the lint output under each.
usage: compose.py <out.png>   (run from this folder)"""
import sys
from PIL import Image, ImageDraw, ImageFont

PANELS = [
    ("scatter.png", "40 rocks seated in the ground", "40 x [WARN|PART_INTERSECTION] ground<->rock_N"),
    ("cabinet.png", "Six drawer fronts, one part", "[WARN|FLOATING_SHELL] fronts: 6 disconnected shells"),
    ("roof.png", "1,000 tiles laid edge to edge", "[WARN|CONTACT_CHECK_INCOMPLETE] pair budget reached"),
]
W, H, CAP = 600, 450, 78

def font(size, mono=False):
    for path in (["/System/Library/Fonts/Menlo.ttc"] if mono else ["/System/Library/Fonts/Helvetica.ttc"]):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

out = Image.new("RGB", (W * len(PANELS), H + CAP), "white")
d = ImageDraw.Draw(out)
for i, (path, title, lint) in enumerate(PANELS):
    img = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
    out.paste(img, (i * W, 0))
    d.text((i * W + 16, H + 12), title, fill=(20, 20, 20), font=font(22))
    d.text((i * W + 16, H + 46), lint, fill=(170, 40, 30), font=font(14, mono=True))
    if i:
        d.line([(i * W, 0), (i * W, H + CAP)], fill=(210, 210, 210), width=2)
out.save(sys.argv[1])
