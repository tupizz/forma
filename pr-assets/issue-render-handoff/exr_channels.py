#!/usr/bin/env python3
"""Print the channel list and Cryptomatte attributes of an OpenEXR file (standard library only)."""
import struct, sys
d = open(sys.argv[1], "rb").read()
assert d[:4] == b"\x76\x2f\x31\x01", "not an OpenEXR file"
i, attrs = 8, {}
while d[i] != 0:
    n = d.index(b"\0", i); name = d[i:n].decode(); i = n + 1
    t = d.index(b"\0", i); i = t + 1
    size = struct.unpack_from("<i", d, i)[0]; i += 4
    attrs[name] = d[i:i + size]; i += size
ch, j, names = attrs["channels"], 0, []
while ch[j] != 0:
    k = ch.index(b"\0", j)
    names.append(f"{ch[j:k].decode()}:{['uint', 'half', 'float'][struct.unpack_from('<i', ch, k + 1)[0]]}")
    j = k + 1 + 16
print("channels:", ", ".join(names))
for k, v in attrs.items():
    if k.startswith("cryptomatte/"):
        print(k, v.decode(errors="replace"))
