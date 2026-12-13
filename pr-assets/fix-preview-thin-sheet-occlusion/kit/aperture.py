"""Measure projected red area through a sheet in a 640x360 pinhole camera."""
import bpy,math,re,json,sys
from pathlib import Path
from mathutils import Vector
src,out=map(lambda x:Path(x).resolve(),sys.argv[-2:])
out.mkdir()
camera=json.loads((src/'cam.json').read_text())
for width in [0,.004,.02,.08]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=128
    scene.cycles.seed=93
    scene.cycles.use_adaptive_sampling=False
    scene.cycles.use_denoising=False
    scene.cycles.pixel_filter_type='BOX'
    scene.cycles.max_bounces=0
    scene.render.dither_intensity=0
    scene.view_settings.view_transform='Raw'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.resolution_x=camera['width']
    scene.render.resolution_y=camera['height']
    scene.render.resolution_percentage=100
    scene.render.use_border=True
    scene.render.use_crop_to_border=False
    scene.render.border_min_x=304/640
    scene.render.border_max_x=336/640
    scene.render.border_min_y=96/360
    scene.render.border_max_y=264/360
    bpy.ops.object.camera_add(location=camera['eye'])
    c=bpy.context.object
    scene.camera=c
    aim=Vector(camera['target'])-Vector(camera['eye'])
    c.rotation_euler=aim.to_track_quat('-Z','Y').to_euler()
    c.data.sensor_fit='VERTICAL'
    c.data.lens=c.data.sensor_height*.5/math.tan(math.radians(camera['fov_y_degrees']/2))
    c.data.clip_start=aim.length*.0001
    source=(src/f'w{width}-test.sculta').read_text().splitlines()
    assert source[:-1]==(src/f'w{width}-control.sculta').read_text().splitlines()
    for line in source:
        tag,size,center=re.fullmatch(r'(\w+)=box\(([^)]+)\) \| move\(([^)]+)\)',line).groups()
        bpy.ops.mesh.primitive_cube_add(size=1,location=tuple(map(float,center.split(','))))
        obj=bpy.context.object
        obj.name=tag
        obj.dimensions=tuple(map(float,size.split(',')))
        mat=bpy.data.materials.new('mask_'+tag)
        mat.use_nodes=True
        tree=mat.node_tree
        node=tree.nodes.new('ShaderNodeEmission')
        node.inputs[0].default_value=(float(tag=='Module'),0.,0.,1.)
        tree.links.new(node.outputs[0],tree.nodes.get('Material Output').inputs[0])
        obj.data.materials.append(mat)
    print('CASE',width,scene.cycles.pixel_filter_type,scene.cycles.samples,flush=True)
    for state in ('control','test'):
        bpy.data.objects['Module'].hide_render=(state=='control')
        scene.render.filepath=str(out/f'w{width}-{state}.png')
        bpy.ops.render.render(write_still=True)
