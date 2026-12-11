"""Draw a GLB's triangles as a shaded wireframe SVG, seen along a direction, orthographic.

usage: python3 -I wire.py <in.glb> <out.svg> <dx,dy,dz> [size]
The direction points from the camera to the model, in glTF axes (Y up).
"""
import json, math, struct, sys

def mesh_tris(path):
    d = open(path, "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    g = json.loads(d[20:20 + n])
    binary = d[20 + n + 8:]
    def read(acc_i):
        a = g["accessors"][acc_i]
        v = g["bufferViews"][a["bufferView"]]
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        comp = {5126: ("f", 4), 5125: ("I", 4), 5123: ("H", 2), 5121: ("B", 1)}[a["componentType"]]
        width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        stride = v.get("byteStride", comp[1] * width)
        return [struct.unpack_from("<" + comp[0] * width, binary, off + i * stride) for i in range(a["count"])]
    tris = []
    for m in g["meshes"]:
        for p in m["primitives"]:
            pos = read(p["attributes"]["POSITION"])
            idx = [i[0] for i in read(p["indices"])]
            tris += [(pos[idx[k]], pos[idx[k + 1]], pos[idx[k + 2]]) for k in range(0, len(idx), 3)]
    return tris

def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)

tris = mesh_tris(sys.argv[1])
view = unit(tuple(float(x) for x in sys.argv[3].split(",")))
size = int(sys.argv[4]) if len(sys.argv) > 4 else 420
right = unit(cross(view, (0.0, 1.0, 0.0)))
up = cross(right, view)
light = unit((-0.4 * right[0] + 0.6 * up[0] - view[0], -0.4 * right[1] + 0.6 * up[1] - view[1], -0.4 * right[2] + 0.6 * up[2] - view[2]))
pts = [p for t in tris for p in t]
xs = [dot(p, right) for p in pts]
ys = [dot(p, up) for p in pts]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
scale = 0.9 * size / max(max(xs) - min(xs), max(ys) - min(ys))
faces = []
for t in tris:
    nrm = unit(cross(sub(t[1], t[0]), sub(t[2], t[0])))
    if dot(nrm, view) >= 0:
        continue
    depth = sum(dot(p, view) for p in t) / 3
    shade = 0.35 + 0.65 * max(0.0, dot(nrm, light))
    xy = [(size / 2 + (dot(p, right) - cx) * scale, size / 2 - (dot(p, up) - cy) * scale) for p in t]
    faces.append((depth, shade, xy))
faces.sort(key=lambda f: -f[0])
out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="#fff"/>' % (size, size)]
for _, shade, xy in faces:
    c = "#%02x%02x%02x" % (int(120 * shade + 40), int(150 * shade + 40), int(190 * shade + 50))
    out.append('<polygon points="%s" fill="%s" stroke="#1d2433" stroke-width="0.35" stroke-linejoin="round"/>' % (" ".join("%.2f,%.2f" % q for q in xy), c))
out.append("</svg>")
open(sys.argv[2], "w").write("\n".join(out))
