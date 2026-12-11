#!/usr/bin/env python3
"""Add KHR_lights_punctual lights to a GLB from a JSON list in Sculta's Z-up scene units (standard library only).

usage: add_lights.py in.glb lights.json out.glb [metres per scene unit, default 1]

KHR_lights_punctual: a light is referenced by a node and inherits its transform;
spot and directional lights point down the node's local -Z axis.
"""
import json, math, struct, sys

src, lights_path, dst = sys.argv[1:4]
unit = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
data = open(src, "rb").read()
magic, version, _ = struct.unpack_from("<III", data, 0)
assert magic == 0x46546C67 and version == 2, "not a GLB 2.0 file"
jlen, jtype = struct.unpack_from("<II", data, 12)
assert jtype == 0x4E4F534A, "first chunk is not JSON"
doc = json.loads(data[20:20 + jlen])
rest = data[20 + jlen:]

yup = lambda p: [p[0] * unit, p[2] * unit, -p[1] * unit]
norm = lambda a: [x / math.sqrt(sum(y * y for y in a)) for x in a]


def aim(direction):
    """Unit quaternion (x, y, z, w) turning local -Z toward direction (shortest arc)."""
    d = norm(direction)
    dot = -d[2]
    if dot < -0.999999:
        return [0.0, 1.0, 0.0, 0.0]
    axis = [d[1], -d[0], 0.0]  # (0, 0, -1) x d
    q = axis + [1.0 + dot]
    n = math.sqrt(sum(x * x for x in q))
    return [x / n for x in q]


ext = doc.setdefault("extensions", {}).setdefault("KHR_lights_punctual", {"lights": []})
for name in ("extensionsUsed",):
    if "KHR_lights_punctual" not in doc.setdefault(name, []):
        doc[name].append("KHR_lights_punctual")
scene = doc["scenes"][doc.get("scene", 0)]
for l in json.load(open(lights_path)):
    light = {"name": l["name"], "type": l["type"], "color": l.get("color", [1, 1, 1]), "intensity": l["intensity"]}
    node = {"name": l["name"], "translation": yup(l["eye"])}
    if l["type"] == "spot":
        light["spot"] = {"innerConeAngle": 0.0, "outerConeAngle": math.radians(l.get("outer_deg", 45))}
    if l["type"] in ("spot", "directional"):
        t, e = yup(l["target"]), yup(l["eye"])
        node["rotation"] = aim([t[i] - e[i] for i in range(3)])
    ext["lights"].append(light)
    node["extensions"] = {"KHR_lights_punctual": {"light": len(ext["lights"]) - 1}}
    doc["nodes"].append(node)
    scene["nodes"].append(len(doc["nodes"]) - 1)

js = json.dumps(doc, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
body = struct.pack("<II", len(js), 0x4E4F534A) + js + rest
open(dst, "wb").write(struct.pack("<III", 0x46546C67, 2, 12 + len(body)) + body)
