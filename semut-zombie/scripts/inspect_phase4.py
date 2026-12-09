"""Reopen Phase-4 .blend files headless; check actions, controls and claim-critical behaviour. Prints JSON.
blender -b -P scripts/inspect_phase4.py"""
import json, math, pathlib
import bpy

A = pathlib.Path(__file__).resolve().parents[1] / "assets"
rep = {}


def ev():
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    return dg


bpy.ops.wm.open_mainfile(filepath=str(A / "CHR_ant_actions.blend"))
rep["CHR_ant_actions"] = {a.name: {"range": list(a.frame_range), "cyclic": a.use_cyclic, "fake_user": a.use_fake_user}
                          for a in bpy.data.actions}

bpy.ops.wm.open_mainfile(filepath=str(A / "CHR_ant_dead_stalk.blend"))
rig = bpy.data.objects["RIG_ant"]; r = {}
bite = bpy.data.objects["ATT_bite_vein"].matrix_world.translation
for s in (0.0, 0.5, 1.0):
    rig["fungus_stage"] = s; rig.update_tag(); dg = ev()
    st = bpy.data.objects["fungus_stalk"].evaluated_get(dg)
    asc = bpy.data.objects["fungus_ascoma"].evaluated_get(dg)
    myc = bpy.data.objects["myc_neck"].evaluated_get(dg)
    r[f"stage_{s}"] = {"stalk_grow": round(st["stalk_grow"], 3), "mycelium": round(myc["mycelium"], 3),
                       "ascoma_scale_z": round(asc.matrix_world.to_scale().z, 4)}
tips = [bpy.data.objects[n].evaluated_get(dg).matrix_world.translation for n in ("ATT_mandible_tip.L", "ATT_mandible_tip.R")]
r["jaw_to_bite_dist_bu"] = round(((tips[0] + tips[1]) / 2 - bite).length, 4)
r["bite_height_bu"] = round(bite.z, 2)
hb = bpy.data.objects["ATT_head_back"].evaluated_get(dg).matrix_world.translation
st = bpy.data.objects["fungus_stalk"]
root_ring = [st.matrix_world @ v.co for v in st.data.vertices[:12]]
r["stalk_root_to_head_back_bu"] = round((sum(root_ring, root_ring[0] * 0) / 12 - hb).length, 4)
r["mandible_open"] = rig["mandible_open"] if "mandible_open" in rig.keys() else None
rep["CHR_ant_dead_stalk"] = r

bpy.ops.wm.open_mainfile(filepath=str(A / "FX_spores.blend"))
r = {}
for n in ("FX_spores_discharge", "FX_spores_drift"):
    o = bpy.data.objects[n]; out = []
    for t in (0.0, 1.0, 3.0, 10.0):
        o["spore_time"] = t; o.update_tag(); dg = ev()
        e = o.evaluated_get(dg); m = e.to_mesh(); zs = [v.co.z for v in m.vertices]
        out.append({"t": t, "verts": len(zs), "min_z": round(min(zs), 2) if zs else None}); e.to_mesh_clear()
    r[n] = out
rep["FX_spores"] = r

bpy.ops.wm.open_mainfile(filepath=str(A / "CHR_ant_signal.blend"))
rig = bpy.data.objects["RIG_ant"]
hz = bpy.data.objects["pulse_haze_front.L"]
vals = []
for p, d in ((0.5, 1.0), (1.15, 1.0), (1.15, 0.0)):
    rig["pulse_t"] = p; rig["doubt"] = d; rig.update_tag(); dg = ev()
    vals.append({"pulse_t": p, "doubt": d, "haze": round(hz.evaluated_get(dg)["haze"], 3)})
src_objs = [o.name for o in bpy.data.collections["FX_signal_pulse"].objects if o.name.startswith("pulse_body")]
rep["CHR_ant_signal"] = {"haze_response": vals, "pulse_paths_from_thorax": len(src_objs),
                         "paths_parented_to_head": sum(1 for o in bpy.data.collections["FX_signal_pulse"].objects if o.parent_bone == "head")}

bpy.ops.wm.open_mainfile(filepath=str(A / "FX_daynight.blend"))
c = bpy.data.objects["CTRL_daynight"]; s = bpy.data.objects["LGT_sun"]; out = []
for t in (0.0, 0.5, 1.0, 1.5):
    c["day_time"] = t; c.update_tag(); dg = ev()
    out.append({"t": t, "sun_from_zenith_deg": round(math.degrees(s.evaluated_get(dg).rotation_euler.x)), "sun_energy": round(s.data.energy, 2)})
rep["FX_daynight"] = out
print("INSPECT4 " + json.dumps(rep, indent=1))
