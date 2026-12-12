"""Blender independent oracle. Every scene reopened from disk. Render only after measurement."""
import bpy as b
from pathlib import Path
from mathutils import Vector,Matrix
import math,json,os
out=Path('out')
tol=1e-5
metrics=dict(tolerance_m=tol,blender=b.app.version_string)
def load(file):
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(Path(file).resolve()))
    b.context.view_layer.update()
    return b.context.scene.objects
def tree(objects):
    return {o.name:o.parent.name if o.parent else None for o in objects}
def verts(objects):
    return {o.name:[o.matrix_world@v.co for v in o.data.vertices] for o in objects if o.type=='MESH'}
def distance(a,c):
    return max(max(min((u-v).length for v in y) for u in x) for x,y in [(a,c),(c,a)])
def compare(a,c):
    assert a.keys()==c.keys()
    return {k:distance(a[k],c[k]) for k in a}
def sample(file,group,edit=None):
    objects=load(file)
    if edit:
        o=objects[edit]
        o.matrix_world=Matrix.Translation((.06,-.02,.03))@o.matrix_world
        b.context.view_layer.update()
    frames={o.name:o.matrix_world.copy() for o in objects if o.type=='EMPTY'}
    g=objects[group]
    rest=g.matrix_basis.copy()
    states={'rest':verts(objects)}
    for axis in 'XYZ':
        g.matrix_basis=rest@Matrix.Rotation(math.pi/2,4,axis)
        b.context.view_layer.update()
        states[axis]=verts(objects)
    g.matrix_basis=rest@Matrix.Rotation(math.radians(-65),4,"Z")
    b.context.view_layer.update()
    states["open"]=verts(objects)
    return tree(objects),frames,states
def render(file,tag,source=False):
    objects=load(file)
    if source:
        o=objects['HandleLeft']
        o.matrix_world=Matrix.Translation((.06,-.02,.03))@o.matrix_world
        b.context.view_layer.update()
    g=objects['Left']
    g.matrix_basis=g.matrix_basis@Matrix.Rotation(math.radians(-65),4,'Z')
    b.context.view_layer.update()
    s=b.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=12
    s.cycles.seed=42
    s.cycles.use_denoising=True
    s.render.resolution_x,s.render.resolution_y=720,640
    s.render.resolution_percentage=100
    s.world=b.data.worlds.new('Studio')
    s.world.color=(.48,.51,.58)
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    for o in list(objects):
        if o.type!='MESH':continue
        color={'DoorLeft':(.05,.4,.49),'DoorRight':(.16,.23,.35),'HandleLeft':(1,.22,.02),'HandleRight':(.9,.62,.28)}.get(o.name,(.46,.35,.24))
        m=b.data.materials.new(o.name)
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
        o.data=o.data.copy()
        o.data.materials.clear()
        o.data.materials.append(m)
        for f in o.data.polygons:f.material_index=0
    focus=Vector((.36,.28,1.12))
    eye=Vector((-3,-8,4))
    b.ops.object.camera_add(location=focus+eye)
    cam=s.camera=b.context.object
    cam.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=3.8
    b.ops.object.light_add(type='AREA',location=focus+Vector((-3,-4,6)))
    l=b.context.object
    l.data.energy=560
    l.data.size=4
    l.rotation_euler=(focus-l.location).to_track_quat('-Z','Y').to_euler()
    b.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    points=[world_to_camera_view(s,cam,v) for vs in verts(objects).values() for v in vs]
    metrics[tag+'_bounds']=[[min(p[i] for p in points),max(p[i] for p in points)] for i in range(2)]
    s.render.filepath=str((out/(tag+'.png')).resolve())
    b.ops.render.render(write_still=True)
for name,src,g,part in [('cabinet','cabinet.glb','Left','HandleLeft'),('corridor','kit24.glb','Bay1','Panel1')]:
    for edit in (False,True):
        parents,frames,expected=sample(src,g,part if edit else None)
        metrics[name+'_parents']=parents
        modes=['edit-main','edit'] if edit else ['main','default','frames','second']
        if name=='cabinet' and edit:modes+=['mm']
        if name=='corridor' and not edit:modes+=['bay']
        for mode in modes:
            tag=name+'-'+mode
            actual,f,v=sample(out/(tag+'.glb'),g)
            assert parents==actual,(parents,actual)
            errors={k:compare(expected[k],v[k]) for k in expected}
            frame_errors={k:max(abs(a-bb) for r,t in zip(frames[k],f[k]) for a,bb in zip(r,t)) for k in frames}
            maxima={k:max(x.values()) for k,x in errors.items()}
            print(tag,maxima,flush=True)
            metrics[tag]=dict(errors=errors,frames=frame_errors,max_m=maxima)
            assert maxima['rest']<tol
            if mode in ['main','default','edit-main','bay']:
                assert maxima['X']>.05
            else:
                assert max(maxima.values())<tol and max(frame_errors.values())<tol
original=verts(load('cabinet.glb'))
objects=load(out/'regroup.glb')
assert objects['HandleLeft'].parent.name=='Right' and objects['Pin'].parent.parent.name=='Left'
vs=verts(objects)
pin=vs.pop('Pin')
assert (sum(pin,Vector())/len(pin)-Vector((1,2,3))).length<tol
metrics['regroup']=compare(original,vs)
assert max(metrics['regroup'].values())<tol
if not os.getenv('MEASURE_ONLY'):
    render('cabinet.glb','source',True)
    render(out/'cabinet-edit-main.glb','baked')
    render(out/'cabinet-edit.glb','restored')
(out/'metrics.json').write_text(json.dumps(metrics,indent=2))
print('PASS')
