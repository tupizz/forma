"""Negative control. A translated empty still lacks the source frame's yaw."""
import bpy as b
from pathlib import Path
import json,math
from mathutils import Matrix, Vector

controls={}
for name in ["kit24.glb","out/corridor-bay.glb"]:
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(Path(name).resolve()))
    bay=b.data.objects["Bay1"]
    panel=b.data.objects["Panel1"]
    b.context.view_layer.update()
    axis=bay.matrix_world.to_3x3() @ Vector((1,0,0))
    bay.matrix_basis = bay.matrix_basis @ Matrix.Rotation(math.pi/2,4,"X")
    b.context.view_layer.update()
    point=panel.matrix_world @ (sum(map(Vector,panel.bound_box),Vector())/8)
    controls[name]=dict(local_x_world=list(axis),sign_after_local_x_90=list(point))
a,c=controls.values()
controls["distance_m"]=(Vector(a["sign_after_local_x_90"])-Vector(c["sign_after_local_x_90"])).length
assert controls["distance_m"] > .1
print(json.dumps(controls,indent=2))
Path("out/axes.json").write_text(json.dumps(controls,indent=2)+"\n")
