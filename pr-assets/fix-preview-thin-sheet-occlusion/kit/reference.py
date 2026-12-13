import bpy,sys,json,math,hashlib
from mathutils import Vector
from pathlib import Path
src,dest=map(lambda v:Path(v).resolve(),sys.argv[-2:])
dest.mkdir()
for name in ['front','yaw30','yaw60','open0','open30']:
    folder=src/name
    cam=json.loads((folder/'cam.json').read_text())
    geom=json.loads((folder/'geometry.json').read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=1
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=False
    sc.render.dither_intensity=0
    sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=cam['width'],cam['height'],100
    sc.render.image_settings.file_format='PNG'
    bpy.ops.object.camera_add(location=cam['eye'])
    c=bpy.context.object
    sc.camera=c
    v=Vector(cam['target'])-Vector(cam['eye'])
    c.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
    c.data.sensor_fit='VERTICAL'
    c.data.lens=.5*c.data.sensor_height/math.tan(math.radians(cam['fov_y_degrees']/2))
    c.data.clip_start=.0001*v.length
    for k,(size,center,color) in geom.items():
        bpy.ops.mesh.primitive_cube_add(size=1,location=center)
        p=bpy.context.object
        p.name=k
        p.dimensions=size
        m=bpy.data.materials.new(k)
        m.use_nodes=True
        n=m.node_tree.nodes.new('ShaderNodeEmission')
        n.inputs[0].default_value=(*color,1)
        m.node_tree.links.new(n.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
        p.data.materials.append(m)
    for key in ['test','control']:
        bpy.data.objects['Module'].hide_render=key=='control'
        path=dest/(name+'-'+key+'.png')
        sc.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        print('REFERENCE',path.name,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
