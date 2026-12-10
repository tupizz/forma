"""Turn one named node of a GLB about the vertical axis, as an editor or engine would.

This stands in for an artist selecting the group node and rotating it; it is only for the picture.
usage: turn_node.py <in.glb> <out.glb> <node name> <degrees>
Prints whether the node exists. When it does not, the file is copied unchanged.
"""
import json
import math
import struct
import sys

src, dst, name, deg = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
data = open(src, "rb").read()
magic, version, _ = struct.unpack_from("<III", data, 0)
assert magic == 0x46546C67 and version == 2, "not a GLB 2.0 file"
json_len, json_type = struct.unpack_from("<II", data, 12)
assert json_type == 0x4E4F534A
doc = json.loads(data[20:20 + json_len])
rest = data[20 + json_len:]

found = [n for n in doc.get("nodes", []) if n.get("name") == name]
if found:
    # glTF is Y-up: a turn about the vertical axis is a rotation about +Y.
    h = math.radians(deg) / 2
    for n in found:
        assert "matrix" not in n and "rotation" not in n, "node already has a rotation; extend this script"
        n["rotation"] = [0.0, math.sin(h), 0.0, math.cos(h)]
    print(f"{src}: turned node '{name}' by {deg:g} degrees")
else:
    print(f"{src}: no node named '{name}'; nothing to turn")

js = json.dumps(doc, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
out = struct.pack("<II", len(js), 0x4E4F534A) + js + rest
open(dst, "wb").write(struct.pack("<III", 0x46546C67, 2, 12 + len(out)) + out)
