#!/usr/bin/env python3
"""Read pixels from an uncompressed scanline OpenEXR (as Jolteon writes it) and report depth and Cryptomatte IDs (standard library only).

usage: exr_probe.py file.exr
Prints, per Cryptomatte ID found in CryptoObject00.R, the part name from the manifest, its pixel count and its depth range (Z).
"""
import json, struct, sys

d = open(sys.argv[1], "rb").read()
assert d[:4] == b"\x76\x2f\x31\x01", "not an OpenEXR file"
i, attrs = 8, {}
while d[i] != 0:
    n = d.index(b"\0", i); name = d[i:n].decode(); i = n + 1
    t = d.index(b"\0", i); i = t + 1
    size = struct.unpack_from("<i", d, i)[0]; i += 4
    attrs[name] = d[i:i + size]; i += size
i += 1
assert attrs["compression"] == b"\0", "only uncompressed files are supported"
ch, j, chans = attrs["channels"], 0, []
while ch[j] != 0:
    k = ch.index(b"\0", j)
    chans.append((ch[j:k].decode(), struct.unpack_from("<i", ch, k + 1)[0]))
    j = k + 1 + 16
x0, y0, x1, y1 = struct.unpack("<4i", attrs["dataWindow"])
w, h = x1 - x0 + 1, y1 - y0 + 1
offsets = struct.unpack_from(f"<{h}Q", d, i)
manifest = {}
for k, v in attrs.items():
    if k.startswith("cryptomatte/") and k.endswith("/manifest"):
        manifest = {int(hx, 16): name for name, hx in json.loads(v).items()}
stats = {}
for row in range(h):
    p = offsets[row] + 8
    cols = {}
    for name, ty in chans:
        bpp = 2 if ty == 1 else 4
        if name in ("Z", "CryptoObject00.R"):
            cols[name] = d[p:p + w * bpp]
        p += w * bpp
    for x in range(w):
        idv = struct.unpack_from("<I", cols["CryptoObject00.R"], x * 4)[0]
        z = struct.unpack_from("<f", cols["Z"], x * 4)[0]
        if idv == 0:
            continue
        s = stats.setdefault(idv, [0, float("inf"), 0.0])
        s[0] += 1; s[1] = min(s[1], z); s[2] = max(s[2], z)
print(f"{w}x{h} channels={len(chans)}")
for idv, (count, zmin, zmax) in sorted(stats.items(), key=lambda kv: -kv[1][0]):
    print(f"id={idv:08x} part={manifest.get(idv, '?')} pixels={count} Z=[{zmin:.3f}..{zmax:.3f}]")
