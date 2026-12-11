"""Blender script: import a GLB into an empty scene, write it as FBX, then read the FBX back and print what survived.

usage: blender --background --factory-startup --python glb_to_fbx.py -- in.glb out.fbx
"""
import sys
import bpy

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]


def summary(tag):
    meshes = sorted((o for o in bpy.context.scene.objects if o.type == "MESH"), key=lambda o: o.name)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
    mats = sorted({s.material.name for o in meshes for s in o.material_slots if s.material})
    print(f"{tag}: objects={len(meshes)} triangles={tris} materials={len(mats)}")
    for o in meshes:
        d = o.dimensions
        print(f"  {o.name}: dims=({d.x:.3f}, {d.y:.3f}, {d.z:.3f}) loc=({o.matrix_world.translation.x:.3f}, {o.matrix_world.translation.y:.3f}, {o.matrix_world.translation.z:.3f})")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
summary("glb")
bpy.ops.export_scene.fbx(filepath=dst, use_selection=False, apply_unit_scale=True, bake_space_transform=False, object_types={"MESH", "EMPTY"})
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=dst)
summary("fbx")
