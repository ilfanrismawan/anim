"""Numerical test: controller -> wired asset roots follow rc_behavior.FORMULAS, and frame scrubbing is deterministic.
blender -b --python test_behavior.py -- OUT.json"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import rc_behavior as RB
A = pathlib.Path(__file__).resolve().parents[1] / "assets"
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for f, c in (("rice_cooker_body", "ASSET_RiceCookerBody"), ("heater_plate", "ASSET_HeaterPlate"),
             ("thermo_sensor", "ASSET_ThermoSensor"), ("water_rice", "ASSET_WaterRice"), ("steam_fx", "ASSET_SteamFX"),
             ("circuit_tracer", "ASSET_CircuitTracer")):
    with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (src, dst):
        dst.collections = [c]
    sc.collection.children.link(dst.collections[0])
O = bpy.data.objects
ctrl = RB.make_controller(sc.collection)
wired = RB.wire(ctrl)

def ev(o):
    return o.evaluated_get(bpy.context.evaluated_depsgraph_get())

def at(t, frame=30):
    ctrl["cook_t"] = t
    for o in O: o.update_tag()
    sc.frame_set(frame); bpy.context.view_layer.update()
    f, s, r, h, st = ev(O["FOOD_Root"]), ev(O["SENS_Root"]), ev(O["RC_Root"]), ev(O["HEAT_Root"]), ev(O["STEAM_Root"])
    return {"water_level": f["water_level"], "rice_swell": f["rice_swell"], "boil": f["boil"], "attached": s["attached"],
            "lever_down": r["lever_down"], "lamp_warm": r["lamp_warm"], "glow": h["glow"], "steam": st["steam"], "flow": ev(O["TRACE_Root"])["flow"],
            "water_top_z": round(ev(O["FOOD_Water"]).matrix_world.to_scale().z + O["FOOD_Water"].matrix_world.translation.z, 5),
            "magnet_z": round(ev(O["SENS_MagnetN"]).matrix_world.translation.z, 5)}

res = {"wired": wired, "samples": {}, "errors": []}
for t in (0.0, 0.05, 0.12, 0.3, 0.45, 0.6, 0.75, 0.80, 0.84, 0.86, 0.90, 1.0):
    got = at(t); exp = RB.evaluate(t)
    res["samples"][str(t)] = {"got": {k: round(v, 4) for k, v in got.items()}, "expected": {k: round(v, 4) for k, v in exp.items()}}
    for k in ("water_level", "rice_swell", "boil", "attached", "steam"):
        if abs(got[k] - exp[k]) > 1e-4:
            res["errors"].append(f"t={t} {k}: got {got[k]:.4f} expected {exp[k]:.4f}")
    if abs(got["lever_down"] - exp["attached"]) > 1e-4 or abs(got["glow"] - exp["attached"]) > 1e-4 or abs(got["flow"] - exp["attached"]) > 1e-4:
        res["errors"].append(f"t={t} lever/glow/flow not following attached")
# causal order checks (claims C1-C4): water gone before trip; trip only after temp > plateau
ts = [i / 200 for i in range(201)]
e = [RB.evaluate(t) for t in ts]
t_dry = next(t for t, s in zip(ts, e) if s["water_level"] <= 0)
t_trip = next(t for t, s in zip(ts, e) if s["attached"] < 0.5)
res["causal"] = {"t_water_gone": t_dry, "t_trip": t_trip, "temp_at_plateau_max": max(s["temp"] for t, s in zip(ts, e) if 0.15 <= t <= 0.75),
                 "temp_at_trip": [s["temp"] for t, s in zip(ts, e) if t == t_trip][0]}
if not t_dry < t_trip: res["errors"].append("trip happens before water is gone")
# determinism: bubbles/steam depend only on frame
a = at(0.4, 17); b = at(0.4, 63); c = at(0.4, 17)
p1 = [tuple(round(x, 6) for x in ev(o).matrix_world.translation) for o in O if o.name.startswith(("FOOD_Bubble", "STEAM_Vent_"))]
at(0.4, 63); at(0.4, 17)
p2 = [tuple(round(x, 6) for x in ev(o).matrix_world.translation) for o in O if o.name.startswith(("FOOD_Bubble", "STEAM_Vent_"))]
res["frame_deterministic"] = p1 == p2
if p1 != p2: res["errors"].append("bubble/steam positions not deterministic per frame")
json.dump(res, open(out, "w"), indent=1)
print("BEHAVIOR_TEST", "errors:", len(res["errors"]), res["causal"], "det:", res["frame_deterministic"], flush=True)
