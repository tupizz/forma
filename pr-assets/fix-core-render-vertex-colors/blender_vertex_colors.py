# Render a GLB's vertex colours in Blender (Workbench, colour attribute shading, no lights)
# with the same camera as camera.json.
# usage: blender --background --factory-startup --python blender_vertex_colors.py -- in.glb camera.json out.png
import bpy, json, sys, math
from mathutils import Vector
glb, cam_json, out = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
c = json.load(open(cam_json))
scene = bpy.context.scene
# Sculta is Z-up and its glTF export is Y-up; the Blender importer turns it back to Z-up.
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.location = Vector(c["eye"])
cam.rotation_euler = (Vector(c["target"]) - Vector(c["eye"])).to_track_quat("-Z", "Y").to_euler()
cam.data.sensor_fit = "VERTICAL"
cam.data.angle = math.radians(c["fov_y_degrees"])
scene.camera = cam
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "FLAT"
scene.display.shading.color_type = "VERTEX"
scene.render.resolution_x, scene.render.resolution_y = c["width"], c["height"]
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
