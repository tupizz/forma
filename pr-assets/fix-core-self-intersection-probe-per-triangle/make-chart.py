"""Bar chart of strict eval time per row of spheres, from repro-output.txt.

usage: python3 -I make-chart.py repro-output.txt strict-time.svg
"""
import re, sys
data = {}
for line in open(sys.argv[1]):
    m = re.match(r"(\S+) n=(\d+) (strict|no-strict): OK \[([\d.]+)ms\]", line)
    if m:
        data.setdefault(m.group(1) + ("" if m.group(3) == "strict" else " no-strict"), {})[int(m.group(2))] = float(m.group(4))
series = [("main", "main-739a894", "#257de0"), ("#488 alone", "488-0723e97", "#f47230"),
          ("this branch alone", "this-c84e543", "#00b894"), ("#488 + this branch", "488+this", "#f2a600")]
ns = sorted(data["main-739a894"])
W, H, L, R, T, B = 720, 340, 64, 20, 56, 44
top = 4000.0
y = lambda v: T + (H - T - B) * (1 - v / top)
ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial, Helvetica, sans-serif">' % (W, H),
     '<rect width="100%" height="100%" fill="#ffffff"/>',
     '<text x="%d" y="22" font-size="15" fill="%s">sculta eval (strict) time, row of n separate spheres (96 x 48), best of 3</text>' % (L, ink)]
for v in range(0, 4001, 1000):
    o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>' % (L, W - R, y(v), y(v), grid))
    o.append('<text x="%d" y="%.1f" font-size="11" fill="%s" text-anchor="end">%.1f s</text>' % (L - 8, y(v) + 4, ink2, v / 1000))
gw = (W - L - R) / len(ns)
bw = 30
for i, n in enumerate(ns):
    cx = L + gw * (i + 0.5)
    for k, (_, key, color) in enumerate(series):
        v = data[key][n]
        x = cx + (k - len(series) / 2) * (bw + 2) + 1
        h = max(y(0) - y(v), 5)
        o.append('<path d="M%.1f %.1f v%.1f a4 4 0 0 1 4 -4 h%.1f a4 4 0 0 1 4 4 v%.1f z" fill="%s"/>' % (x, y(0), -(h - 4), bw - 8, h - 4, color))
        o.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" text-anchor="middle">%.2f</text>' % (x + bw / 2, y(0) - h - 5, ink, v / 1000))
    o.append('<text x="%.1f" y="%d" font-size="12" fill="%s" text-anchor="middle">n = %d (%dk triangles)</text>' % (cx, H - B + 18, ink2, n, n * 9024 // 1000))
    o.append('<text x="%.1f" y="%d" font-size="10" fill="%s" text-anchor="middle">--no-strict %.0f ms</text>' % (cx, H - B + 33, ink2, data["main-739a894 no-strict"][n]))
lx = L
for name, _, color in series:
    o.append('<rect x="%d" y="34" width="10" height="10" rx="2" fill="%s"/>' % (lx, color))
    o.append('<text x="%d" y="43" font-size="12" fill="%s">%s</text>' % (lx + 15, ink, name))
    lx += 15 + 7 * len(name) + 24
o.append("</svg>")
open(sys.argv[2], "w").write("\n".join(o))
