"""In Blender, apply local rotations to two levels in order, then restore them."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Matrix
from mathutils import Vector
from mathutils.kdtree import KDTree

source, received = map(Path, sys.argv[-2:])
cases = {
    "cabinet": ("cabinet.glb", "Frame", "Left", 0.00001),
    "corridor": ("kit24.glb", "Transit", "Bay1", 0.00001),
    "hall": ("hall.glb", "Row21", "Cell21_7", 0.00005),
}


def points(scene):
    return {o.name: [o.matrix_world @ v.co for v in o.data.vertices] for o in scene if o.type == "MESH"}


def render_corridor(path):
    """Diagnostic colours only. Keep the measured geometry, pose and common camera."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.seed = 4242
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 900
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (.36, .4, .43)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    for obj in list(scene.objects):
        if obj.type != "MESH":
            continue
        active = obj.parent and obj.parent.name == "Bay1"
        color = (.035, .33, .30) if active else (.53, .47, .38)
        if obj.name.startswith(("Deck", "Door", "Guard")):
            color = (.08, .16, .20) if not active else (.055, .22, .23)
        if obj.name.startswith(("Panel", "Sign")):
            color = (.85, .27, .04)
        mat = bpy.data.materials.new(obj.name)
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
        obj.data = obj.data.copy()
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        for poly in obj.data.polygons:
            poly.material_index = 0
    focus = Vector((.6, 2.0, 1.25))
    offset = Vector((8, -12, 7))
    bpy.ops.object.camera_add(location=focus + offset)
    camera = bpy.context.object
    camera.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 10.8
    scene.camera = camera
    bpy.ops.object.light_add(type="AREA", location=(-2, -3, 11))
    light = bpy.context.object
    light.data.energy = 1800
    light.data.size = 6
    light.rotation_euler = (focus - light.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(Path(__file__).parent / (path.stem + ".png"))
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    # Diagnostic control, after all pose measurements. Never write an edited GLB.
    if path.stem != "received-corridor-default":
        deck = scene.objects["Deck1"]
        basis = deck.matrix_world.copy()
        basis.translation += basis.to_3x3().col[2].normalized() * .002
        deck.matrix_world = basis
        bpy.context.view_layer.update()
        scene.render.filepath = str(Path(__file__).parent / (path.stem + "-raised.png"))
        bpy.ops.render.render(write_still=True)
        # The track and rails sit above the deck. Move the whole bay for a second control.
        deck.matrix_world = Matrix.Translation(-basis.to_3x3().col[2].normalized() * .002) @ basis
        bpy.context.view_layer.update()
        bay = scene.objects["Bay1"]
        bay.matrix_basis = bay.matrix_basis @ Matrix.Translation((0, 0, .002))
        bpy.context.view_layer.update()
        scene.render.filepath = str(Path(__file__).parent / (path.stem + "-bay.png"))
        bpy.ops.render.render(write_still=True)


def inspect(path, parent, child, render=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(path)) == {"FINISHED"}
    bpy.context.view_layer.update()
    scene = bpy.context.scene.objects
    links = {o.name: o.parent.name if o.parent else None for o in scene}
    assert links[child] == parent
    saved = {key: scene[key].matrix_basis.copy() for key in (parent, child)}
    samples = {"rest": points(scene)}
    for group, axis, degrees, key in ((parent, "Y", 12.5, "tilt"), (child, "Z", -37, "nested")):
        scene[group].matrix_basis = saved[group] @ Matrix.Rotation(math.radians(degrees), 4, axis)
        bpy.context.view_layer.update()
        samples[key] = points(scene)
    for key, matrix in saved.items():
        scene[key].matrix_basis = matrix
    bpy.context.view_layer.update()
    samples["reset"] = points(scene)
    if render:
        for group, axis, degrees in ((parent, "Y", 12.5), (child, "Z", -37)):
            scene[group].matrix_basis = saved[group] @ Matrix.Rotation(math.radians(degrees), 4, axis)
            bpy.context.view_layer.update()
        assert compare(samples["nested"], points(scene))["max_m"] < 1e-6
        render_corridor(path)
    return links, samples


def directed(left, right):
    kd = KDTree(len(right))
    for i, v in enumerate(right):
        kd.insert(v, i)
    kd.balance()
    return max(kd.find(v)[2] for v in left)


def compare(ref, actual):
    assert ref.keys() == actual.keys()
    by_part = {k: max(directed(v, actual[k]), directed(actual[k], v)) for k, v in ref.items()}
    worst = max(by_part, key=by_part.get)
    return {"worst": worst, "max_m": by_part[worst]}


report = {"version": bpy.app.version_string}
for scene, (original, parent, child, tolerance) in cases.items():
    hierarchy, ref = inspect(source / original, parent, child, scene == "corridor")
    info = {"nodes": len(hierarchy), "parts": len(ref["rest"]), "parent": parent,
            "child": child, "tolerance_m": tolerance}
    for mode in ("default", "frames"):
        links, samples = inspect(received / f"received-{scene}-{mode}.glb", parent, child, scene == "corridor")
        assert links == hierarchy
        readings = {key: compare(pts, samples[key]) for key, pts in ref.items()}
        print(scene, mode, readings, flush=True)
        assert max(readings[k]["max_m"] for k in ("rest", "reset")) < tolerance
        if mode == "frames":
            assert max(v["max_m"] for v in readings.values()) < tolerance
        else:
            assert readings["nested"]["max_m"] > 0.01
        info[mode] = readings
    report[scene] = info
(received / "observed.json").write_text(json.dumps(report, indent=2))
