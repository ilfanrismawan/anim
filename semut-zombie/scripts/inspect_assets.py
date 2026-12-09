"""Reopen every Phase-2/3 .blend headless and check expected collections, anchors, controls. Prints JSON.
blender -b -P scripts/inspect_assets.py
"""
import json, pathlib
import bpy

A = pathlib.Path(__file__).resolve().parents[1] / "assets"
EXPECT = {
    "CHR_ant.blend": {"collections": ["CHR_ant"], "objects": ["RIG_ant", "ATT_head_back", "ATT_brain_center", "ATT_body_center",
                       "ATT_mandible_tip.L", "ATT_mandible_tip.R", "ant_head", "ant_gaster"],
                      "props": {"RIG_ant": ["mandible_open", "antenna_lift", "gaster_tilt", "infection"]}},
    "PROP_sapling.blend": {"collections": ["PROP_sapling"], "objects": ["LEAF_target", "LEAF_target_midrib", "ATT_bite_vein", "ATT_stem_base", "PROP_sapling_root"], "props": {}},
    "PROP_ruler.blend": {"collections": ["PROP_ruler"], "objects": ["ruler_body", "ruler_ticks", "ruler_numbers"], "props": {}},
    "SET_forest_floor.blend": {"collections": ["SET_forest_floor", "SET_rainforest_bg"],
                               "objects": ["forest_soil", "PATH_ant_trail", "ATT_trail_start", "ATT_trail_end", "ATT_nest_entrance", "ATT_sapling_spot", "bg_ground"], "props": {}},
    "CHR_ant_cutaway.blend": {"collections": ["CHR_ant", "CHR_ant_internal", "ASSET_ant_brain", "FX_fungus_cells"],
                              "objects": ["RIG_ant", "brain_central", "ant_mandible_muscle.L", "ant_mandible_muscle.R", "fungus_brain_border", "fungus_head_muscle"],
                              "props": {"RIG_ant": ["shell_reveal", "explode", "fungus_amount", "muscle_atrophy", "brain_glow", "mandible_open"]}},
    "ASSET_muscle_fungus_network.blend": {"collections": ["ASSET_muscle_fungus_network"],
                                          "objects": ["CTRL_network", "hyphal_bodies", "cat_tubes", "fiber_F2", "PATH_flythrough", "ATT_window"],
                                          "props": {"CTRL_network": ["network_growth", "cell_glow", "connected_fraction", "fungus_volume_share"]}},
}
report = {}
for fn, exp in EXPECT.items():
    bpy.ops.wm.open_mainfile(filepath=str(A / fn))
    sc = bpy.context.scene
    r = {"engine": sc.render.engine, "res": [sc.render.resolution_x, sc.render.resolution_y], "fps": sc.render.fps,
         "missing_collections": [c for c in exp["collections"] if c not in bpy.data.collections],
         "missing_objects": [o for o in exp["objects"] if o not in bpy.data.objects],
         "missing_props": [f"{o}.{p}" for o, ps in exp["props"].items() for p in ps if p not in bpy.data.objects[o].keys()],
         "objects": len(bpy.data.objects),
         "verts": sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"),
         "missing_images": [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file]}
    if fn == "CHR_ant.blend":
        rig = bpy.data.objects["RIG_ant"]
        r["bones"] = len(rig.data.bones)
        r["drivers"] = len(rig.animation_data.drivers) if rig.animation_data else 0
        # control test: mandible_open moves the mandible tip
        att = bpy.data.objects["ATT_mandible_tip.L"]
        def tip(v):
            rig["mandible_open"] = v; rig.update_tag(); sc.frame_set(1)
            dg = bpy.context.evaluated_depsgraph_get(); dg.update()
            return att.evaluated_get(dg).matrix_world.translation.copy()
        t0, t1 = tip(0.0), tip(1.0)
        r["mandible_tip_moves_bu"] = round((t1 - t0).length, 4)
        r["ground_min_z"] = round(min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices), 3)
    if fn == "PROP_sapling.blend":
        r["bite_height_bu"] = round(bpy.data.objects["ATT_bite_vein"].matrix_world.translation.z, 2)
    if fn == "CHR_ant_cutaway.blend":
        import math
        from mathutils import Vector
        lobes = [(o.matrix_world.translation.copy(), tuple(o.matrix_world.to_scale())) for o in bpy.data.collections["ASSET_ant_brain"].objects]
        def q(p, c, s):
            d = p - c
            return (d.x / s[0]) ** 2 + (d.y / s[1]) ** 2 + (d.z / s[2]) ** 2
        n_in = 0; n_tot = 0
        for o in bpy.data.collections["FX_fungus_cells"].objects:
            for v in o.data.vertices:
                n_tot += 1
                if min(q(o.matrix_world @ v.co, c, s) for c, s in lobes) < 1.0:
                    n_in += 1
        r["fungus_vertices_total"] = n_tot
        r["fungus_vertices_inside_brain"] = n_in  # claim c06: must be 0
        rig = bpy.data.objects["RIG_ant"]
        mus = bpy.data.objects["ant_mandible_muscle.L"]
        def msc(v):
            rig["muscle_atrophy"] = v; rig.update_tag(); sc.frame_set(1)
            dg = bpy.context.evaluated_depsgraph_get(); dg.update()
            return round(mus.evaluated_get(dg).matrix_world.to_scale().x, 4)
        r["mandible_muscle_scale_atrophy0_1"] = [msc(0.0), msc(1.0)]
        r["source_CHR_ant_untouched"] = "see sha256 check in manifest"
    if fn == "ASSET_muscle_fungus_network.blend":
        c = bpy.data.objects["CTRL_network"]
        r["connected_fraction"] = c["connected_fraction"]; r["fungus_volume_share"] = c["fungus_volume_share"]
    report[fn] = r
print("INSPECT " + json.dumps(report, indent=1))
