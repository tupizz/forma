"""Blender background check. No writes to any GLB."""
import bpy as b
from mathutils import Matrix, Vector
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
import json, math, os

out = Path("out")
tol = 1e-5
results = {"tolerance_m": tol, "Blender": b.app.version_string}
def load(path=None):
    b.ops.wm.read_factory_settings(use_empty=True)
    if path:
        b.ops.import_scene.gltf(filepath=os.path.abspath(path))
    b.context.view_layer.update()

def center(o):
    return o.matrix_world @ (sum(map(Vector, o.bound_box), Vector()) / 8)

def vertices(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]

def compare(a,b):
    return max(max(min((u-v).length for u in x) for v in y) for x,y in [(a,b),(b,a)])

def near(a,b):
    assert (Vector(a)-Vector(b)).length < tol, (a,b)

def turn(o,degrees):
    o.matrix_basis = o.matrix_basis @ Matrix.Rotation(math.radians(degrees),4,"Z")
    b.context.view_layer.update()

def tint(o, rgb):
    mat = b.data.materials.new(o.name)
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb,1)
    o.data = o.data.copy()
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.material_index = 0

def render(tag,kind,point):
    if os.getenv("MEASURE_ONLY"):
        return
    s=b.context.scene
    s.render.engine="CYCLES"
    s.cycles.samples=8
    s.cycles.seed=42
    s.cycles.use_denoising=True
    s.render.resolution_x,s.render.resolution_y=900,740
    s.render.resolution_percentage=100
    s.world=b.data.worlds.new("studio")
    s.world.color=(.50,.53,.60)
    s.view_settings.view_transform="AgX"
    s.view_settings.look="AgX - Medium High Contrast"
    focus,eye,width,power={
        "monitor":((1.4,.24,.27),(5,-7,6),3.55,420),
        "bay":((-.85,1.22,1.5),(9,-5,10),9.5,1400),
        "hinge":((1.37,.8,1),(5,-5,3),3.0,360)
    }[kind]
    if kind=="bay":
        for o in list(s.objects):
            if o.type=="MESH":
                if o.parent.name!="Bay1":
                    o.hide_render=True
                elif o.name=="Panel1":
                    tint(o,(1,.23,.015))
                elif o.name=="Deck1":
                    tint(o,(.06,.21,.27))
                else:
                    tint(o,(.10,.15,.23))
    else:
        for o in list(s.objects):
            if o.type=="MESH":
                tint(o,{"stand":(.035,.065,.12),"screen":(.015,.34,.58),
                    "leaf":(.02,.32,.44),"handle":(1,.26,.03),"post":(.06,.085,.135)}.get(o.name,(.64,.48,.30)))
    if kind=="monitor":
        b.ops.mesh.primitive_torus_add(major_radius=.235,minor_radius=.012, location=(2,0,.014))
        tint(b.context.object,(1,.18,.015))
    b.ops.mesh.primitive_plane_add(size=100,location=(0,0,{"monitor":-.45,"bay":-.28,"hinge":-.01}[kind]))
    tint(b.context.object,(.45,.49,.56))
    b.ops.object.camera_add(location=Vector(focus)+Vector(eye))
    cam=s.camera=b.context.object
    cam.rotation_euler=(-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=width
    b.ops.object.light_add(type='AREA',location=Vector(focus)+Vector((-3,-4,7)))
    l=b.context.object
    l.data.energy=power
    l.data.size=5
    l.rotation_euler=(Vector(focus)-l.location).to_track_quat('-Z','Y').to_euler()
    b.context.view_layer.update()
    p=world_to_camera_view(s,cam,Vector(point))
    results.setdefault("screen_px",{})[tag]=[round(p.x*900), round((1-p.y)*740)]
    s.render.filepath=os.path.abspath(out/(tag+".png"))
    b.ops.render.render(write_still=True)

# Independently place the reference in Blender with explicit bottom pivots.
def reference():
    b.ops.object.empty_add(location=(2,0,0))
    parent=b.context.object
    parent.name="monitor"
    for name,dims,base in [("stand",(.3,.2,.4),0),("screen",(.8,.05,.5),.4),("desk",(3,1,.1),-.1)]:
        b.ops.mesh.primitive_cube_add(size=1)
        o=b.context.object
        o.name=name
        for v in o.data.vertices:
            v.co=Vector((v.co.x*dims[0],v.co.y*dims[1],(v.co.z+.5)*dims[2]))
        if name!="desk":
            o.parent=parent
        o.location=(1.5 if name=="desk" else 0,0,base)
    b.context.view_layer.update()

ref={}
for tag in ["reference","monitor-main","monitor-base"]:
    for angle in [0,30]:
        load(None if tag=="reference" else out/(tag+".glb"))
        if tag=="reference":
            reference()
        parent=b.data.objects["monitor"]
        near(parent.matrix_world.translation,(0 if tag=="monitor-main" else 2,0,0))
        turn(parent,angle)
        key=tag+"-"+str(angle)
        data=results[key]={"pivot":list(parent.matrix_world.translation)}
        for o in list(b.context.scene.objects):
            if o.type!="MESH": continue
            name=o.name.split(".")[0]
            if name!="desk":
                assert o.parent==parent
                near(o.location,(2 if tag=="monitor-main" else 0,0,.4 if name=="screen" else 0))
            vs=vertices(o)
            if tag=="reference": ref[angle,name]=(vs,center(o),o.matrix_world.translation.copy())
            rv,rc,ro=ref[angle,name]
            err=compare(vs,rv)
            delta=(center(o)-rc).length
            data[name]=dict(center=list(center(o)),local=list(o.location),origin=list(o.matrix_world.translation),
                max_vertex_error=err,center_error=delta,origin_error=(o.matrix_world.translation-ro).length)
            if tag=="monitor-main" and angle and name!="desk":
                assert abs(delta-4*math.sin(math.pi/12))<tol
            else:
                assert err<tol and delta<tol
                near(o.matrix_world.translation,ro)
        assert set(data)=={"desk","stand","screen","pivot"}
        render(key,"monitor",b.data.objects["stand"].matrix_world.translation)

for tag in ["kit24","corridor-main","corridor-bay"]:
    load("kit24.glb" if tag=="kit24" else out/(tag+".glb"))
    objects=b.context.scene.objects
    tree={o.name:o.parent.name if o.parent else None for o in objects}
    if tag=="kit24": results["parents"]=tree
    assert tree==results["parents"] and len(tree)==37
    bay,panel=objects["Bay1"],objects["Panel1"]
    data=results[tag]=dict(pivot=list(bay.matrix_world.translation),rest=list(center(panel)),
        axes=[list(row) for row in bay.matrix_world.to_3x3()])
    for angle in [0,90]:
        if angle: turn(bay,angle)
        errors={}
        for o in objects:
            if o.type!="MESH": continue
            vs=vertices(o)
            if tag=="kit24": ref[angle,o.name]=vs
            errors[o.name]=compare(vs,ref[angle,o.name])
        data["vertices_"+str(angle)]=errors
        if not angle or tag!="corridor-main":
            assert max(errors.values())<tol,errors
    data["turned"]=list(center(panel))
    data["sign_error"]=(center(panel)-Vector(results["kit24"]["turned"])).length
    near(data["rest"],results["kit24"]["rest"])
    if tag=="corridor-main":
        assert abs(data["sign_error"]-2.965)<.001
    else:
        near(data["pivot"],results["kit24"]["pivot"])
        assert data["sign_error"]<tol
    render(tag,"bay",center(panel))

for angle in [0,90]:
    load(out/"hinge.glb")
    door=b.data.objects["door"]
    near(door.matrix_world.translation,(1,.5,0))
    near(door.location,(.05,0,0))
    turn(door,angle)
    handle=center(b.data.objects["handle"])
    near(handle,(1.075,1.3,1) if angle else (1.8,.425,1))
    near(center(b.data.objects["post"]),(.95,.5,1.05))
    key="hinge-"+str(angle)
    results[key]=dict(handle=list(handle),pivot=list(door.matrix_world.translation),local=list(door.location))
    render(key,"hinge",handle)
(out/"measurements.json").write_text(json.dumps(results,indent=2)+"\n")
print("PASS monitor, corridor, hinge",tol)
