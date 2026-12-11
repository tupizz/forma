#!/usr/bin/env python3
"""Draw sizes.txt (from make-measurements.sh) as an SVG bar chart of brotli-11 sizes, relative to the plain GLB (standard library only).

usage: size_chart.py sizes.txt chart.svg   (then, for example, rsvg-convert chart.svg -o chart.png)
"""
import sys

rows = [l.split() for l in open(sys.argv[1]).read().splitlines()[1:] if l.strip()]
scenes, data = [], {}
for name, raw, gz, br in rows:
    base = name[:-4]
    scene, _, variant = base.partition("-")
    if scene not in scenes:
        scenes.append(scene)
    data[(scene, variant or "plain")] = (int(raw), int(br))
variants = [("plain", "#8a8f98", "plain GLB"), ("quantize", "#56b4e9", "KHR_mesh_quantization"), ("meshopt", "#e69f00", "EXT_meshopt_compression"), ("draco", "#009e73", "KHR_draco_mesh_compression")]
W, left, top, bar, gap, group = 760, 90, 50, 22, 4, 40
H = top + len(scenes) * (4 * (bar + gap) + group - gap) + 30
scale = 420 / max(data[(s, "plain")][1] for s in scenes)
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Helvetica, sans-serif" font-size="13">',
       f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
       '<text x="16" y="24" font-size="15" font-weight="bold" fill="#222">Bytes over the wire (brotli -q 11), smaller is better</text>']
y = top
for s in scenes:
    out.append(f'<text x="16" y="{y + 2 * (bar + gap)}" fill="#222">{s}</text>')
    plain = data[(s, "plain")][1]
    for v, color, _ in variants:
        raw, br = data[(s, v)]
        w = br * scale
        out.append(f'<rect x="{left}" y="{y}" width="{w:.1f}" height="{bar}" fill="{color}"/>')
        out.append(f'<text x="{left + w + 6:.1f}" y="{y + bar - 6}" fill="#222">{br / 1000:.1f} KB ({100 * br / plain:.0f}%)</text>')
        y += bar + gap
    y += group - gap
lx = 16
for v, color, label in variants:
    out.append(f'<rect x="{lx}" y="{H - 22}" width="12" height="12" fill="{color}"/><text x="{lx + 17}" y="{H - 12}" fill="#222">{label}</text>')
    lx += 30 + 8 * len(label)
out.append("</svg>")
open(sys.argv[2], "w").write("\n".join(out))
