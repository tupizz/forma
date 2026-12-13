"""Independent camera rays in Blender for the physical exposure of the left edge."""
import bpy,json,sys,re
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(sys.argv[-1]).resolve()
records=json.loads((root/'metrics.json').read_text())
output={}
for key,record in records.items():
    if key.endswith('glass') or key.startswith('long-'):continue
    cam=json.loads((root/key/'cam.json').read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    eye=Vector(cam['eye'])
    target=Vector(cam['target'])
    ortho='ortho_height' in cam
    faces=[]
    vertices=[]
    for line in (root/key/'control.sculta').read_text().splitlines():
        dims,origin=re.search(r'box\(([^)]+)\).*move\(([^)]+)\)',line).groups()
        bpy.ops.mesh.primitive_cube_add(size=1,location=tuple(map(float,origin.split(','))))
        obj=bpy.context.object
        obj.dimensions=tuple(map(float,dims.split(',')))
        bpy.context.view_layer.update()
        offset=len(vertices)
        vertices.extend([obj.matrix_world @ v.co for v in obj.data.vertices])
        faces.extend([tuple(i+offset for i in poly.vertices) for poly in obj.data.polygons])
    tree=BVHTree.FromPolygons(vertices,faces)
    hits=0
    front=4.9 if key.endswith('flush') else 4.921
    for i in range(100):
        z=(i-49.5)*.009
        p=Vector((0,front,z))
        o=Vector((0,0,z)) if ortho else eye
        ray=p-o
        _,_,_,distance=tree.ray_cast(o,ray.normalized())
        hits+=int(distance is None or distance>=ray.length-1.e-5)
    expected=record.get('exposed',not key.endswith('covered'))
    output[key]=dict(visible=hits,expected=100*int(expected))
    print('RAYS',key,hits,100*int(expected))
(root/'blender-rays.json').write_text(json.dumps(output,indent=2))
assert all(v['visible']==v['expected'] for v in output.values())
