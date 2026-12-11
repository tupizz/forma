#!/usr/bin/env python3
"""Copy the first image of one GLB onto the first material of another, to check that its UVs still fit.

Standard library only. usage: python3 reattach_image.py image_from.glb uvs_from.glb out.glb
"""
import json, struct, sys

def read(path):
    data = open(path, "rb").read()
    jlen = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + jlen])
    blen = struct.unpack_from("<I", data, 20 + jlen)[0]
    return doc, bytearray(data[28 + jlen:28 + jlen + blen])

src, src_bin = read(sys.argv[1])
doc, binary = read(sys.argv[2])
img = src["images"][0]
view = src["bufferViews"][img["bufferView"]]
pixels = src_bin[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]]
binary += b"\x00" * (-len(binary) % 4)
doc.setdefault("bufferViews", []).append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(pixels)})
binary += pixels + b"\x00" * (-len(pixels) % 4)
doc["buffers"][0]["byteLength"] = len(binary)
doc["images"] = [{"bufferView": len(doc["bufferViews"]) - 1, "mimeType": img["mimeType"]}]
doc["samplers"] = src.get("samplers", [{}])[:1]
doc["textures"] = [{"source": 0, "sampler": 0}]
pbr = doc["materials"][0].setdefault("pbrMetallicRoughness", {})
pbr["baseColorTexture"] = {"index": 0}
pbr.pop("baseColorFactor", None)
js = json.dumps(doc, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
out = struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(binary))
out += struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(binary), b"BIN\x00") + bytes(binary)
open(sys.argv[3], "wb").write(out)
