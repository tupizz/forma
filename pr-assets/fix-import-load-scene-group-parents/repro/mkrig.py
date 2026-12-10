import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = bpy.data.objects.new("Rig", None); bpy.context.scene.collection.objects.link(rig); rig.location = (2, 0, 0)
arm = bpy.data.objects.new("Arm", None); bpy.context.scene.collection.objects.link(arm); arm.parent = rig; arm.location = (0, 0, 1)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); body = bpy.context.object; body.name = "Body"; body.parent = rig
bpy.ops.mesh.primitive_cube_add(size=0.5, location=(0, 0, 0)); hand = bpy.context.object; hand.name = "Hand"; hand.parent = arm
bpy.ops.mesh.primitive_cube_add(size=0.5, location=(-3, 0, 0)); bpy.context.object.name = "Free"
bpy.ops.export_scene.gltf(filepath=sys.argv[-1], export_format="GLB")
