"""Render a GLB as a glTF viewer sees it: Blender's glTF importer, Workbench, texture colours, fixed camera.

usage: blender -b --factory-startup -P render_glb.py -- in.glb out.png
"""
import os
import sys
import bpy
from mathutils import Vector

src, out = (os.path.abspath(p) for p in sys.argv[sys.argv.index("--") + 1:][:2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "TEXTURE"
scene.display.shading.show_object_outline = False
scene.render.resolution_x, scene.render.resolution_y = 800, 600
scene.render.film_transparent = False
scene.display.shading.background_type = "VIEWPORT"
scene.display.shading.background_color = (0.86, 0.87, 0.89)
scene.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = Vector((4.6, -5.4, 4.2))
cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
scene.render.dither_intensity = 0
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.compression = 100
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
