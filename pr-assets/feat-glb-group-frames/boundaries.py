"""Exercise the strict CLI on root transforms of the Blender cabinet."""
import json
import math
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

source = Path("cabinet.glb").read_bytes()
end = 20 + struct.unpack_from("<I", source, 12)[0]
# Column-major rotation +90 degrees around glTF Z with a nonzero translation.
rigid = [0,1,0,0, -1,0,0,0, 0,0,1,0, 1,2,3,1]
shear = rigid.copy()
shear[5] = 0.25
cases = [
    ("reflection", {"scale":[-1,1,1]}, "rigid"),
    ("singular", {"scale":[0,1,1]}, "rigid"),
    ("shear", {"matrix":shear}, "rigid"),
    ("path_separator", {"name":"Room/Cabinet"}, "named parents"),
    ("parent_mesh", {"mesh":0}, "mesh-free"),
    ("rigid_matrix", {"matrix":rigid}, None),
]
for name, fields, reason in cases:
    doc = json.loads(source[20:end])
    root = doc["nodes"][doc["scenes"][0]["nodes"][0]]
    assert root["name"] == "Cabinet"
    if "matrix" in fields:
        del root["rotation"], root["translation"]
    root.update(fields)
    text = json.dumps(doc, separators=(",",":")).encode()
    text += b" " * (-len(text) % 4)
    data = struct.pack("<4s4I", b"glTF",2,20+len(text)+len(source)-end,len(text),0x4e4f534a)
    with TemporaryDirectory() as work:
        before = Path(work, "input.glb")
        after = Path(work, "result.glb")
        before.write_bytes(data + text + source[end:])
        proc = subprocess.run([os.environ["HEAD"], "eval", "--strict", "--scene", "--out", after.name],
                              input='load_scene("input.glb", frames=true)\n',
                              text=True, capture_output=True, cwd=work)
        print(name, "exit", proc.returncode, "output", after.exists())
        if reason:
            msg = proc.stderr + proc.stdout
            print(msg[:300].strip())
            assert proc.returncode != 0 and reason in msg and not after.exists()
        else:
            assert proc.returncode == 0, proc.stderr
            b = after.read_bytes()
            glb = json.loads(b[20:20+struct.unpack_from("<I",b,12)[0]])
            group, = [n for n in glb["nodes"] if n["name"] == "Cabinet"]
            assert group["translation"] == [1,2,3]
            x,y,z,w = group["rotation"]
            assert abs(x)+abs(y) < 1e-6 and abs(z-w) < 1e-6 and abs(abs(w)-math.sqrt(0.5)) < 1e-6
            print(json.dumps(group, sort_keys=True))
