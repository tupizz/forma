#!/usr/bin/env python3
"""Compare two sculta blueprint SVGs outside the ISOMETRIC panel (x >= 600, 450 <= y <= 880).
usage: compare_panels.py <main.svg> <pr.svg>"""
import re, sys

def elems(p):
    out = []
    for m in re.finditer(r'<(line|polyline|path|text|rect|circle|polygon)\b[^>]*>(?:[^<]*</\1>)?', open(p).read()):
        e = m.group(0)
        nums = [float(x) for x in re.findall(r'(?:x1|x2|x|cx|y1|y2|y|cy)="(-?[\d.]+)"', e)]
        coords = [float(v) for v in re.findall(r'-?\d+\.?\d*', ' '.join(re.findall(r'(?:points| d)="([^"]*)"', e)))]
        xs, ys = nums[0::2] + coords[0::2], nums[1::2] + coords[1::2]
        out.append(("iso" if xs and ys and min(xs) >= 600 and min(ys) >= 450 and max(ys) <= 880 else "other", e))
    return out

a, b = elems(sys.argv[1]), elems(sys.argv[2])
oa, ob = sorted(e for k, e in a if k == "other"), sorted(e for k, e in b if k == "other")
print("elements outside the ISO panel:", len(oa), "and", len(ob), "identical:", oa == ob)
print("elements in the ISO panel:", sum(k == "iso" for k, _ in a), "and", sum(k == "iso" for k, _ in b))
