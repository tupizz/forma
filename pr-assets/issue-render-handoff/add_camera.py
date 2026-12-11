#!/usr/bin/env python3
"""Add one glTF 2.0 camera node to a GLB from a Sculta camera frame JSON (standard library only).

usage: add_camera.py in.glb frame.json out.glb [metres per scene unit, default 1]

Sculta frames are Z-up; the GLB is Y-up, so a point (x, y, z) becomes (x, z, -y).
glTF 2.0, Cameras > View Matrix: the lens looks toward local -Z, local +Y is up, local +X is right.
"""
import json, math, struct, sys

src, frame_path, dst = sys.argv[1:4]
unit = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
data = open(src, "rb").read()
magic, version, _ = struct.unpack_from("<III", data, 0)
assert magic == 0x46546C67 and version == 2, "not a GLB 2.0 file"
jlen, jtype = struct.unpack_from("<II", data, 12)
assert jtype == 0x4E4F534A, "first chunk is not JSON"
doc = json.loads(data[20:20 + jlen])
rest = data[20 + jlen:]
f = json.load(open(frame_path))

yup = lambda p: [p[0] * unit, p[2] * unit, -p[1] * unit]
sub = lambda a, b: [a[i] - b[i] for i in range(3)]
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
norm = lambda a: [x / math.sqrt(sum(y * y for y in a)) for x in a]

eye, target, up = yup(f["eye"]), yup(f["target"]), [f["up"][0], f["up"][2], -f["up"][1]]
fwd = norm(sub(target, eye))
right = norm(cross(fwd, up))
cam_up = cross(right, fwd)
back = [-x for x in fwd]
# Rotation matrix with columns right, up, back; convert it to a unit quaternion (x, y, z, w).
m = [[right[i], cam_up[i], back[i]] for i in range(3)]
tr = m[0][0] + m[1][1] + m[2][2]
if tr > 0:
    s = math.sqrt(tr + 1) * 2
    q = [(m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, s / 4]
elif m[0][0] > m[1][1] and m[0][0] > m[2][2]:
    s = math.sqrt(1 + m[0][0] - m[1][1] - m[2][2]) * 2
    q = [s / 4, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s, (m[2][1] - m[1][2]) / s]
elif m[1][1] > m[2][2]:
    s = math.sqrt(1 + m[1][1] - m[0][0] - m[2][2]) * 2
    q = [(m[0][1] + m[1][0]) / s, s / 4, (m[1][2] + m[2][1]) / s, (m[0][2] - m[2][0]) / s]
else:
    s = math.sqrt(1 + m[2][2] - m[0][0] - m[1][1]) * 2
    q = [(m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, s / 4, (m[1][0] - m[0][1]) / s]

dist = math.sqrt(sum(x * x for x in sub(target, eye)))
aspect = f["width"] / f["height"]
znear = 0.0001 * dist  # the near plane Sculta's own renderer uses
if f.get("fov_y_degrees") is not None:
    cam = {"type": "perspective", "perspective": {"yfov": math.radians(f["fov_y_degrees"]), "aspectRatio": aspect, "znear": znear}}
else:
    ymag = f["ortho_height"] * unit / 2
    cam = {"type": "orthographic", "orthographic": {"xmag": ymag * aspect, "ymag": ymag, "znear": znear, "zfar": dist * 100}}
doc.setdefault("cameras", []).append(dict(cam, name="shot"))
doc["nodes"].append({"name": "shot", "camera": len(doc["cameras"]) - 1, "translation": eye, "rotation": q})
doc["scenes"][doc.get("scene", 0)]["nodes"].append(len(doc["nodes"]) - 1)

js = json.dumps(doc, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
body = struct.pack("<II", len(js), 0x4E4F534A) + js + rest
open(dst, "wb").write(struct.pack("<III", 0x46546C67, 2, 12 + len(body)) + body)
