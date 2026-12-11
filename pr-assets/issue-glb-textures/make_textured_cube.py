#!/usr/bin/env python3
"""Write textured-cube.glb: a 2 m cube whose six faces each map one cell of a PNG atlas.

Standard library only. Each cell has its own colour, a white corner square and a dark bar,
so a missing, mirrored or rotated UV layout is visible in any glTF viewer.
usage: python3 make_textured_cube.py out.glb
"""
import json, struct, sys, zlib

W, H = 512, 256  # 4 x 2 cells of 128 px; the six faces use the left 3 x 2
CELLS = [(214, 69, 65), (242, 161, 52), (90, 170, 90), (60, 130, 200), (140, 90, 190), (230, 210, 80)]

def png(width, height, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * width * 3:(y + 1) * width * 3]) for y in range(height))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def atlas():
    px = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            if x >= 384:
                px[(y * W + x) * 3:(y * W + x) * 3 + 3] = bytes((128, 128, 128))
                continue
            c = (y // 128) * 3 + x // 128
            lx, ly = x % 128, y % 128
            col = CELLS[c]
            if lx < 36 and ly < 36:
                col = (255, 255, 255)          # white square in the cell's top-left corner
            elif 56 <= ly < 72 and 20 <= lx < 108:
                col = (30, 30, 40)             # dark bar across the middle
            if lx in (0, 127) or ly in (0, 127):
                col = (20, 20, 20)             # cell outline
            px[(y * W + x) * 3:(y * W + x) * 3 + 3] = bytes(col)
    return png(W, H, px)

# Faces of a 2 m cube (glTF is Y-up): normal, then four corners counter-clockwise seen from outside.
FACES = [
    ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
    ((1, 0, 0), [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)]),
    ((0, 0, -1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)]),
    ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
    ((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)]),
    ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
]

def main(out):
    pos, nrm, uv, idx = [], [], [], []
    for f, (n, corners) in enumerate(FACES):
        u0, v0 = (f % 3) / 4, (f // 3) / 2      # cell origin in glTF UV space (V down, origin top-left)
        cell_uv = [(u0, v0 + 0.5), (u0 + 0.25, v0 + 0.5), (u0 + 0.25, v0), (u0, v0)]
        base = len(pos)
        for c, t in zip(corners, cell_uv):
            pos.append(c); nrm.append(n); uv.append(t)
        idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    image = atlas()
    def floats(rows):
        return b"".join(struct.pack("<%df" % len(r), *r) for r in rows)
    parts = [floats(pos), floats(nrm), floats(uv), struct.pack("<%dH" % len(idx), *idx)]
    parts[-1] += b"\x00" * (-len(parts[-1]) % 4)
    parts.append(image + b"\x00" * (-len(image) % 4))
    views, off = [], 0
    for i, p in enumerate(parts):
        length = len(p) if i < 4 else len(image)
        view = {"buffer": 0, "byteOffset": off, "byteLength": length}
        if i < 3:
            view["target"] = 34962
        elif i == 3:
            view["target"] = 34963
            view["byteLength"] = len(idx) * 2
        views.append(view)
        off += len(p)
    gltf = {
        "asset": {"version": "2.0", "generator": "make_textured_cube.py"},
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"name": "cube", "mesh": 0}],
        "meshes": [{"name": "cube", "primitives": [{
            "attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}],
        "materials": [{"name": "atlas", "pbrMetallicRoughness": {
            "baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": 0.8}}],
        "textures": [{"sampler": 0, "source": 0}],
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}],
        "images": [{"bufferView": 4, "mimeType": "image/png"}],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": 24, "type": "VEC3", "min": [-1, -1, -1], "max": [1, 1, 1]},
            {"bufferView": 1, "componentType": 5126, "count": 24, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": 24, "type": "VEC2"},
            {"bufferView": 3, "componentType": 5123, "count": len(idx), "type": "SCALAR"},
        ],
        "bufferViews": views,
        "buffers": [{"byteLength": off}],
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    binary = b"".join(parts)
    glb = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(binary))
    glb += struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(binary), b"BIN\x00") + binary
    open(out, "wb").write(glb)

if __name__ == "__main__":
    main(sys.argv[1])
