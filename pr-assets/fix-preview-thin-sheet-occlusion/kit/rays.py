# Run in Blender. Query the middle of the continuous line, independently of pixel centres.
import ast,math,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
src=Path(sys.argv[-1])
focal=180/math.tan(math.radians(21))
for name in ['originals/fold','originals/ridge','originals/slope4','originals/slope8']:
    s=(src/(name+'.sculta')).read_text()
    xy=ast.literal_eval(s[s.index('['):s.index(']')+1])
    points=[(x,y,z) for z in [-1,1] for x,y in xy]
    mesh=BVHTree.FromPolygons(points,[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)])
    depths=[mesh.ray_cast(Vector((0,0,0)),Vector((0,1,(180-y)/focal)).normalized())[0] for y in range(100,260)]
    good=sum(p is not None and abs(p.y-xy[1][1])<1e-5 for p in depths)
    print(name,'central first hits at expected depth',xy[1][1],good,'of',len(depths))
    assert good==160
