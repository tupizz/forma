"""Freeze evaluated mesh geometry in a newly imported GLB for static clearance checks.

Run only on a disposable Blender scene. The output is a measurement copy, not a rig.
Only mesh objects remain. Mesh coordinates are evaluated in world space.
"""
import bpy
from pathlib import Path
import sys


def read(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(path.resolve())) == {'FINISHED'}
    bpy.context.view_layer.update()
    return bpy.context.scene


def export(path, only_selected=False):
    result = bpy.ops.export_scene.gltf(filepath=str(path.resolve()), export_format='GLB',
        export_animations=False, export_morph=True, export_morph_normal=False,
        export_cameras=False, export_lights=False, use_selection=only_selected)
    assert result == {'FINISHED'}


def snapshot(path, frame=None):
    scene = bpy.context.scene
    if frame is not None:
        scene.frame_set(int(frame))
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    records = []
    for ob in list(scene.objects):
        if ob.type != 'MESH':
            continue
        ev = ob.evaluated_get(deps)
        m = bpy.data.meshes.new_from_object(ev, depsgraph=deps)
        m.transform(ev.matrix_world)
        if ev.matrix_world.to_3x3().determinant() < 0:
            m.flip_normals()
        m.update()
        records.append((ob, ob.name, m))
    if not records:
        raise ValueError('no meshes')
    bpy.ops.object.select_all(action='DESELECT')
    for ob, name, mesh in records:
        ob.name = '__source_' + name
        copy = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(copy)
        copy.select_set(True)
    bpy.context.view_layer.update()
    export(path, only_selected=True)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    src, dst = map(Path, args[:2])
    if dst.exists() or src.resolve() == dst.resolve() or dst.suffix.lower() != '.glb':
        raise ValueError('choose a new .glb output file')
    read(src)
    snapshot(dst, args[2] if len(args) > 2 else None)
