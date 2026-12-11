"""Grid of the lint codes and where the docs name them (from codes-in-docs-by-code.txt and invariants.rs).

usage: python3 -I make-grid.py codes.svg
"""
import sys
rows = [  # code, emitted by, on main in docs, note on main
    ("INVALID_SOLID", "main", "named", ""),
    ("FLOATING_SHELL", "main", "named", ""),
    ("DEGENERATE_FACES", "main", "named", ""),
    ("THIN_WALL", "main", "named", ""),
    ("EXTREME_ASPECT", "main", "print", "20:1 is the print profile's; default 45:1"),
    ("RAW_BOX", "main", "named", ""),
    ("OVERLAPPING_SHELLS", "main", "missing", ""),
    ("SELF_INTERSECTION", "main", "missing", ""),
    ("PART_INTERSECTION", "main", "named", ""),
    ("GRAZING_GAP", "main", "print", "5e-4 is the print profile's; default 3e-4"),
    ("CONTACT_CHECK_INCOMPLETE", "main", "missing", ""),
    ("EMPTY_SCENE", "#435", "missing", "new in #435"),
]
blue, orange, aqua, yellow, ink, ink2, grid = "#257de0", "#f47230", "#00b894", "#f2a600", "#191919", "#666666", "#e6e6e6"
W, T, rh = 1220, 78, 28
c0, c1, c2, c3 = 20, 260, 470, 690
H = T + rh * len(rows) + 16
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial, Helvetica, sans-serif">' % (W, H),
     '<rect width="100%" height="100%" fill="#ffffff"/>',
     '<text x="%d" y="24" font-size="15" fill="%s">Where the docs name each lint code</text>' % (c0, ink)]
for x, h in [(c0, "Code"), (c1, "Emitted by"), (c2, "main: contribute/craftsmanship.md"), (c3, "this branch: docs/reference/cli.md")]:
    o.append('<text x="%d" y="%d" font-size="12" font-weight="bold" fill="%s">%s</text>' % (x, T - 14, ink2, h))
def badge(x, y, text, color):
    w = 7 * len(text) + 16
    return ('<rect x="%d" y="%d" width="%d" height="20" rx="10" fill="%s"/>' % (x, y, w, color) +
            '<text x="%d" y="%d" font-size="12" fill="#ffffff">%s</text>' % (x + 8, y + 14, text))
for i, (code, by, state, note) in enumerate(rows):
    y = T + i * rh
    if i % 2 == 0:
        o.append('<rect x="10" y="%d" width="%d" height="%d" fill="#f7f7f7"/>' % (y - 4, W - 20, rh))
    o.append('<text x="%d" y="%d" font-size="12" font-family="Menlo, monospace" fill="%s">%s</text>' % (c0, y + 14, ink, code))
    o.append('<text x="%d" y="%d" font-size="12" fill="%s">%s</text>' % (c1, y + 14, ink, by))
    b = {"named": ("named", blue), "print": ("wrong threshold", yellow), "missing": ("missing", orange)}[state]
    o.append(badge(c2, y, *b))
    o.append(badge(c3, y, "row, 3 profiles" if code in ("THIN_WALL", "EXTREME_ASPECT", "GRAZING_GAP") else "row", aqua))
    if note:
        o.append('<text x="%d" y="%d" font-size="11" fill="%s">%s</text>' % (c3 + 160, y + 14, ink2, note))
o.append("</svg>")
open(sys.argv[1], "w").write("\n".join(o))
