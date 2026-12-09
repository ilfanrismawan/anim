"""Shared pieces for the polish stage: asset list, preview shots (same cameras as build_duo_assets.py), inspect, render."""
import math
from pathlib import Path

import bpy
from mathutils import Vector

ASSETS = {
    "duo_exterior": {"collection": "ASSET_Duo", "root": "DUO_Root", "controls": ["fold", "inner_glow", "outer_glow"]},
    "fold_layers_concept": {"collection": "ASSET_FoldLayers", "root": "FOLD_Root", "controls": ["fold", "adhesive_glow", "panel_glow"]},
    "hinge_concept": {"collection": "ASSET_Hinge", "root": "HINGE_Root", "controls": ["fold", "magnet_glow"]},
}
# (preview name, props, camera position, target, lens) - identical to the original build script
SHOTS = {
    "duo_exterior": [("duo_exterior_open", {"fold": 0}, (0.10, -0.26, 0.24), (0, 0, 0), 50),
                     ("duo_exterior_half", {"fold": 0.5}, (0.14, -0.28, 0.16), (0, 0, 0.03), 50),
                     ("duo_exterior_closed", {"fold": 1}, (0.20, -0.22, 0.10), (0, 0, 0.04), 60)],
    "fold_layers_concept": [("fold_layers_flat", {"fold": 0}, (0.0, -4.6, 1.2), (0, 0, 0), 30),
                            ("fold_layers_half", {"fold": 0.5}, (0.0, -5.4, 0.75), (0.05, 0, 0.55), 30),
                            ("fold_layers_folded", {"fold": 1, "adhesive_glow": 1.5}, (0.0, -5.4, 0.75), (0.05, 0, 0.55), 30),
                            ("fold_layers_folded_closeup", {"fold": 1}, (0.9, -2.2, 1.9), (0.25, 0, 1.25), 40)],
    "hinge_concept": [("hinge_open", {"fold": 0}, (1.6, -3.4, 2.6), (0, 0, 0), 28),
                      ("hinge_half", {"fold": 0.5, "magnet_glow": 0.5}, (1.4, -4.0, 1.9), (0, 0, 0.45), 28),
                      ("hinge_closed", {"fold": 1, "magnet_glow": 1.5}, (1.6, -4.2, 1.6), (0, 0, 0.65), 28)],
}


def setp(root, **props):
    for k, v in props.items():
        root[k] = float(v)
    root.update_tag()
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()


def eevee(scene, res=(540, 960), samples=32):
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue
    assert "EEVEE" in scene.render.engine
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = res[0], res[1], 100
    try:
        scene.eevee.taa_render_samples = samples
    except Exception:
        pass


def old_lighting(scene, sky=(0.05, 0.06, 0.09)):
    """The original (before) preview lighting: two suns on a dark blue world."""
    world = bpy.data.worlds.new("PREVIEW_World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1)
    scene.world = world
    for name, energy, rot in (("Key", 3.0, (48, 0, -35)), ("Fill", 1.4, (62, 0, 150))):
        L = bpy.data.objects.new(f"PREVIEW_{name}", bpy.data.lights.new(f"PREVIEW_{name}", "SUN"))
        L.data.energy, L.rotation_euler = energy, tuple(math.radians(a) for a in rot)
        scene.collection.objects.link(L)


def make_cam(scene):
    cam = bpy.data.objects.new("PREVIEW_Cam", bpy.data.cameras.new("PREVIEW_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def aim(cam, pos, target, lens):
    cam.location, cam.data.lens = pos, lens
    cam.data.clip_start, cam.data.clip_end = 0.002, 200
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


def _drv(fc):
    return [(v.targets[0].id.name if v.targets[0].id else None, v.targets[0].data_path) for v in fc.driver.variables]


def _mods(fc):
    return [(m.type, [round(c, 5) for c in getattr(m, "coefficients", [])]) for m in fc.modifiers]


def _keys(fc):
    return [(round(k.co[0], 4), round(k.co[1], 4)) for k in fc.keyframe_points]


def inspect(asset_id):
    info = ASSETS[asset_id]
    root = bpy.data.objects[info["root"]]
    out = {"collections": sorted(c.name for c in bpy.data.collections), "root": root.name, "objects": [], "controls": {}, "anchors": [],
           "drivers": [], "shape_keys": {}, "materials": sorted(m.name for m in bpy.data.materials)}
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        row = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None}
        if o.type == "MESH":
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            me.calc_loop_triangles()
            n = len(me.loop_triangles)
            e.to_mesh_clear()
            row["tris"] = n
            tris += n
            row["dims"] = [round(x, 5) for x in o.dimensions]
            row["modifiers"] = [m.type for m in o.modifiers]
            row["hide_render"] = o.hide_render
        if o.type == "EMPTY":
            out["anchors"].append(o.name)
        out["objects"].append(row)
        if o.animation_data:
            for fc in o.animation_data.drivers:
                out["drivers"].append({"id": o.name, "path": fc.data_path, "idx": fc.array_index, "vars": _drv(fc), "mods": _mods(fc), "keys": _keys(fc)})
        if o.type == "MESH" and o.data.shape_keys:
            sk = o.data.shape_keys
            out["shape_keys"][o.name] = [k.name for k in sk.key_blocks]
            if sk.animation_data:
                for fc in sk.animation_data.drivers:
                    out["drivers"].append({"id": o.name + ":shape_keys", "path": fc.data_path, "idx": fc.array_index, "vars": _drv(fc), "mods": _mods(fc), "keys": _keys(fc)})
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data:
            for fc in m.node_tree.animation_data.drivers:
                out["drivers"].append({"id": "mat:" + m.name, "path": fc.data_path, "idx": fc.array_index, "vars": _drv(fc), "mods": _mods(fc), "keys": _keys(fc)})
    for k in root.keys():
        if k.startswith("_"):
            continue
        ui = root.id_properties_ui(k).as_dict()
        out["controls"][k] = {"value": root[k], "min": ui.get("min"), "max": ui.get("max"), "default": ui.get("default")}
    out["tris_total"] = tris
    out["mesh_objects"] = sum(o.type == "MESH" for o in bpy.data.objects)
    out["object_count"] = len(bpy.data.objects)
    bb = {}
    for pos in (0.0, 1.0):
        dg = setp(root, fold=pos)
        pts = []
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.hide_render:
                e = o.evaluated_get(dg)
                pts += [e.matrix_world @ Vector(c) for c in e.bound_box]
        bb[f"fold={pos}"] = {"min": [round(min(p[i] for p in pts), 4) for i in range(3)], "max": [round(max(p[i] for p in pts), 4) for i in range(3)]}
    setp(root, fold=0.0)
    out["bbox_world"] = bb
    out["anchor_world"] = {a: [round(x, 4) for x in bpy.data.objects[a].matrix_world.translation] for a in out["anchors"]}
    return out
