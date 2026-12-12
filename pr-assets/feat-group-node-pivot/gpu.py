"""Read the binary GLB translation accessors without using the Sculta importer."""
import json, struct
from pathlib import Path
from collections import Counter

for case in ("named","gpu","separate"):
    raw=Path(case+".glb").read_bytes()
    end=20+struct.unpack_from("<I",raw,12)[0]
    doc=json.loads(raw[20:end])
    nodes=doc["nodes"]
    parents={i:n for n in nodes for i in n.get("children",[])}
    actual=[]
    batches=[]
    def add(a,b):
        return [x+y for x,y in zip(a,b)]
    def values(index):
        a=doc["accessors"][index]
        v=doc["bufferViews"][a["bufferView"]]
        assert a["type"]=="VEC3" and a["componentType"]==5126
        at=end+8+v.get("byteOffset",0)+a.get("byteOffset",0)
        for i in range(a["count"]):
            yield struct.unpack_from("<fff",raw,at+i*v.get("byteStride",12))
    origins={"bank":[120,1,-2],"B":[126,1.5,-13],"C":[-12,3,-23]}
    for i,n in enumerate(nodes):
        if "mesh" not in n:
            assert n["translation"]==([120,1,-2] if n["name"]=="bank" else add(origins[n["name"]],[-120,-1,2]))
            continue
        parent=parents[i]["name"]
        ext=n.get("extensions",{}).get("EXT_mesh_gpu_instancing")
        if ext:
            assert "translation" not in n
            offsets=list(values(ext["attributes"]["TRANSLATION"]))
            batches.append((parent,len(offsets)))
        else:
            offsets=[n.get("translation",[0,0,0])]
        for p in offsets:
            actual.append((parent,*add(origins[parent],p)))
    expected=[(parent,4*i,3,z) for parent,z in [("bank",-1),("B",-11)] for i in range(64)]+[("C",-12,3,-21)]
    assert Counter(actual)==Counter(expected)
    assert bool(batches)==(case!="named")
    print(case,len(actual),"world translations matched, meshes",len(doc["meshes"]),"GPU batches",batches)
