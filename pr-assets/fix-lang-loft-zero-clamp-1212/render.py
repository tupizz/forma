"""Blender background proof. Run beside main-8.glb and fixed-0.glb."""
import bpy, bmesh, json
from pathlib import Path
from mathutils import Vector

base = [(-20,-20),(0,-20),(20,-20),(20,0),(20,20),(0,20),(-20,20),(-20,0)]
top = [(-9,-9),(0,-13),(9,-9),(13,0),(9,9),(0,13),(-9,9),(-13,0)]
points = [(x/1000,y/1000,z) for loop,z in [(base,0),(top,.042)] for x,y in loop]

def target(scene):
    mesh = bpy.data.meshes.new("target")
    faces = [tuple(reversed(range(8))),tuple(range(8,16))]
    for i in range(8):
        j = (i+1)%8
        faces.append((i,j,j+8,i+8))
    mesh.from_pydata(points,[],faces)
    mesh.update()
    scene.collection.objects.link(bpy.data.objects.new("target",mesh))
    mat = bpy.data.materials.new("paint")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = tuple(((x+.055)/1.055)**2.4 for x in (.71,.25,.15))+(1,)
    mesh.materials.append(mat)

def inspect(scene):
    ob, = [o for o in scene.objects if o.type=='MESH']
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    raw = len(bm.verts)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-9)
    vs = [v.co.copy() for v in bm.verts]
    sizes = [max(v[i] for v in vs)-min(v[i] for v in vs) for i in range(3)]
    error = max(min((v-Vector(p)).length for v in vs) for p in points)
    left = set(bm.verts)
    components = 0
    while left:
        components += 1
        stack = [left.pop()]
        while stack:
            v = stack.pop()
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in left:
                    left.remove(w)
                    stack.append(w)
    d = dict(size_m=sizes,raw_vertices=raw,positions=len(vs),edges=len(bm.edges),
             faces=len(bm.faces),components=components,chi=len(vs)-len(bm.edges)+len(bm.faces),
             max_target_error_m=error,volume_mm3=bm.calc_volume(signed=True)*1e9,
             boundary=sum(e.is_boundary for e in bm.edges),
             bad_edges=sum(not e.is_manifold for e in bm.edges),
             bad_vertices=sum(not v.is_manifold for v in bm.verts),
             winding=sum(not e.is_contiguous for e in bm.edges),
             degenerate=sum(f.calc_area()==0 for f in bm.faces))
    # Blender's loop triangles represent the rendered surface.
    ob.data.calc_loop_triangles()
    triangles = [[ob.matrix_world @ ob.data.vertices[i].co for i in tri.vertices]
                 for tri in ob.data.loop_triangles]
    d['render_volume_mm3'] = sum(a.dot(b.cross(c)) for a,b,c in triangles)*1e9/6
    def index(v):
        return min(range(16),key=lambda i:(v-Vector(points[i])).length)
    d['side_triangles'] = sorted(sorted(map(index,t)) for t in triangles
                                 if max(v.z for v in t)-min(v.z for v in t)>.02)
    bm.free()
    print(d,flush=True)
    assert components==1 and d['chi']==2 and d['volume_mm3']>0 and len(vs)==16 and error<1e-8
    assert not any(d[k] for k in ('boundary','bad_edges','bad_vertices','winding','degenerate'))
    return d, vs

def render(path,overhead):
    scene=bpy.context.scene
    center=Vector((0,0,.020))
    direction=Vector((0,0,1) if overhead else (4,-6,4)).normalized()
    size=.055 if overhead else .070
    orientation=(-direction).to_track_quat('-Z','Y')
    right,up=(orientation@Vector(axis) for axis in ((1,0,0),(0,1,0)))
    camera = bpy.data.cameras.new("Studio camera")
    camera.type = "ORTHO"
    camera.ortho_scale = size
    camera.clip_start = size / 1000
    camera.clip_end = size * 20
    cam = bpy.data.objects.new(camera.name, camera)
    scene.collection.objects.link(cam)
    cam.location = center + direction * size * 3
    cam.rotation_euler = orientation.to_euler()
    scene.camera = cam

    def area(name, offset, diameter, energy):
        light = bpy.data.lights.new(name, "AREA")
        light.shape = "DISK"
        light.size = diameter * size
        light.energy = energy * size * size
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        obj.location = center + size * (right * offset[0] + up * offset[1] + direction * offset[2])
        obj.rotation_euler = (center - obj.location).to_track_quat("-Z", "Y").to_euler()

    area("Key softbox", (-1.3, 1.7, 1.4), 1.6, 190)
    area("Fill softbox", (1.3, 0.4, 1.0), 1.3, 95)
    area("Rim softbox", (0.7, 1.1, -1.0), 1.0, 210)
    world = bpy.data.worlds.new("Studio")
    scene.world = world
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.27, 0.29, 0.32, 1)
    background.inputs["Strength"].default_value = 0.8
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 720
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = str(path.resolve())
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True)
    for obj in list(scene.objects):
        if obj.type=='LIGHT': bpy.data.objects.remove(obj,do_unlink=True)

metrics = {}
for name in ('target','fixed-0','main-8'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1
    if name=='target': target(scene)
    else: bpy.ops.import_scene.gltf(filepath=str(Path(name+'.glb').resolve()))
    bpy.context.view_layer.update()
    metrics[name],verts = inspect(scene)
    render(Path(name+'.png'),False)
    # Mark measured positions only after inspecting and rendering the untouched mesh.
    for p in verts:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.00105,location=p)
        marker=bpy.data.materials.new('ring')
        color=(.008,.10,.19,1) if p.z<.01 else (1,.72,.16,1)
        marker.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=color
        bpy.context.object.data.materials.append(marker)
    render(Path(name+'-plan.png'),True)
Path('measurements.json').write_text(json.dumps(metrics,indent=2))
