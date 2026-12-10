#!/usr/bin/env python3
"""Picture only: write an icosphere OBJ (icosahedron, each triangle split in four per level, pushed to the sphere).
usage: make_icosphere.py <radius> <subdivisions> <out.obj>"""
import math, sys

r, n, out = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
t = (1 + math.sqrt(5)) / 2
verts = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
def unit(v):
    l = math.sqrt(sum(c * c for c in v)); return tuple(c / l for c in v)
verts = [unit(v) for v in verts]
for _ in range(n):
    cache, nf = {}, []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache:
            verts.append(unit(tuple((verts[a][i] + verts[b][i]) / 2 for i in range(3)))); cache[k] = len(verts) - 1
        return cache[k]
    for a, b, c in faces:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    faces = nf
with open(out, "w") as f:
    for v in verts: f.write("v %.6f %.6f %.6f\n" % tuple(c * r for c in v))
    for a, b, c in faces: f.write("f %d %d %d\n" % (a + 1, b + 1, c + 1))
print(f"{len(verts)} vertices, {len(faces)} faces")
