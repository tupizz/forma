"""Render a GLB or FBX with Blender's own importer, Workbench, material colours and one fixed camera.

usage: blender -b --factory-startup -P render_model.py -- in.glb|in.fbx out.png
"""
import os
import sys
import bpy
from mathutils import Vector

src, out = (os.path.abspath(p) for p in sys.argv[sys.argv.index("--") + 1:][:2])
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith(".fbx"):
    bpy.ops.import_scene.fbx(filepath=src)
else:
    bpy.ops.import_scene.gltf(filepath=src)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_object_outline = False
scene.render.resolution_x, scene.render.resolution_y = 600, 450
scene.display.shading.background_type = "VIEWPORT"
scene.display.shading.background_color = (0.86, 0.87, 0.89)
scene.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0.0, -0.1, 0.55))
cam.location = Vector((2.2, -2.6, 1.9))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 40
scene.render.dither_intensity = 0
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.compression = 100
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
