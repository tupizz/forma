"""Times of balanced_pm45_diagonal_fins_clear_and_detect_overlap's overlap call against its 2.0 s limit.

usage: python3 -I make-chart.py timer.svg   (values from proof.md and logs/)
"""
import sys
rows = [  # label, seconds, kind
    ("main, idle (slowest of 3)", 0.74, "ok"),
    ("main, efficiency cores (slowest of 3)", 1.16, "ok"),
    ("main, 36 busy loops on 18 cores (slowest of 3)", 0.70, "ok"),
    ("main, during a full release build (slowest of 8)", 0.40, "ok"),
    ("main, once, during CI with another release build", 2.06, "fail"),
    ("fallback frames switched off (code broken)", 0.43, "broken"),
]
color = {"ok": "#257de0", "fail": "#f47230", "broken": "#00b894"}
W, L, R, T, rh = 1000, 330, 290, 56, 34
H = T + rh * len(rows) + 46
top = 2.5
x = lambda v: L + (W - L - R) * v / top
ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial, Helvetica, sans-serif">' % (W, H),
     '<rect width="100%" height="100%" fill="#ffffff"/>',
     '<text x="16" y="24" font-size="15" fill="%s">Overlap check on 10,000 fins, release build, against the test\'s 2.0 s limit</text>' % ink]
for v in [0, 0.5, 1.0, 1.5, 2.0, 2.5]:
    o.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s"/>' % (x(v), x(v), T - 6, H - 40, grid))
    o.append('<text x="%.1f" y="%d" font-size="11" fill="%s" text-anchor="middle">%.1f s</text>' % (x(v), H - 24, ink2, v))
for i, (label, v, kind) in enumerate(rows):
    y = T + i * rh
    o.append('<text x="%d" y="%d" font-size="12" fill="%s" text-anchor="end">%s</text>' % (L - 10, y + 17, ink, label))
    o.append('<rect x="%.1f" y="%d" width="%.1f" height="20" rx="3" fill="%s"/>' % (x(0), y + 4, x(v) - x(0), color[kind]))
    note = {"ok": "", "fail": "failed the limit, nothing broken", "broken": "passes the limit; the Clear assertion fails"}[kind]
    o.append('<text x="%.1f" y="%d" font-size="11" fill="%s">%.2f s</text>' % (x(v) + 6, y + 18, ink, v))
    o.append('<text x="%.1f" y="%d" font-size="12" fill="%s">%s</text>' % (x(top) + 16, y + 18, color[kind] if kind != "ok" else ink2, note))
o.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s" stroke-width="2" stroke-dasharray="5 4"/>' % (x(2.0), x(2.0), T - 10, H - 40, ink))
o.append('<text x="%.1f" y="%d" font-size="11" fill="%s" text-anchor="middle">limit</text>' % (x(2.0), T - 14, ink))
o.append("</svg>")
open(sys.argv[1], "w").write("\n".join(o))
