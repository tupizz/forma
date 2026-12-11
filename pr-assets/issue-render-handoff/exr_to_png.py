#!/usr/bin/env python3
"""Turn the label channels of an uncompressed scanline OpenEXR (as Jolteon writes it) into grey or flat-colour PNGs (standard library only).

usage: exr_to_png.py file.exr out-prefix
Writes <prefix>-depth.png (Z, near is light), <prefix>-instance.png (one flat colour per CryptoObject00 ID)
and one PNG per normal.* channel present (<prefix>-normal-Z.png and so on, -1..1 mapped to 0..255).
Pixels that no part covers are black in every output.
"""
import struct, sys, zlib


def write_png(path, w, h, rows):
    raw = b"".join(b"\0" + bytes(r) for r in rows)
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


src, prefix = sys.argv[1:3]
d = open(src, "rb").read()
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
planes = {name: [] for name, _ in chans}
for row in range(h):
    p = offsets[row] + 8
    for name, ty in chans:
        fmt, bpp = ("e", 2) if ty == 1 else (("I", 4) if name.startswith("Crypto") else ("f", 4))
        planes[name].append(struct.unpack_from(f"<{w}{fmt}", d, p))
        p += w * bpp
ids = planes["CryptoObject00.R"]
z = planes["Z"]
hit = [z[r][c] for r in range(h) for c in range(w) if ids[r][c]]
zmin, zmax = min(hit), max(hit)
grey = lambda v: [v, v, v]
rows = []
for r in range(h):
    row = []
    for c in range(w):
        if not ids[r][c]:
            row += [0, 0, 0]
        else:
            row += grey(int(255 - 215 * (z[r][c] - zmin) / max(zmax - zmin, 1e-9)))
    rows.append(row)
write_png(f"{prefix}-depth.png", w, h, rows)
palette = [(230, 159, 0), (86, 180, 233), (0, 158, 115), (240, 228, 66), (0, 114, 178), (213, 94, 0), (204, 121, 167)]
order = {}
rows = []
for r in range(h):
    row = []
    for c in range(w):
        v = ids[r][c]
        if not v:
            row += [0, 0, 0]
        else:
            row += palette[order.setdefault(v, len(order)) % len(palette)]
    rows.append(row)
write_png(f"{prefix}-instance.png", w, h, rows)
for name, _ in chans:
    if name.startswith("normal."):
        rows = [[x for c in range(w) for x in (grey(max(0, min(255, int((planes[name][r][c] + 1) * 127.5)))) if ids[r][c] else [0, 0, 0])] for r in range(h)]
        write_png(f"{prefix}-normal-{name.split('.')[1]}.png", w, h, rows)
