"""Polish phase helper: re-run every control test from the earlier phase reports (read-only).

Run:  blender --background --python scripts/polish_controls.py -- <project_dir> <out_json> [suffix]
Tests are copied verbatim from preview_master_assets.py, preview_mechanism_assets.py and
preview_support_assets.py so the numbers are directly comparable with reports/*_validation.json.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT, OUT = Path(argv[0]).resolve(), Path(argv[1])
SUFFIX = argv[2] if len(argv) > 2 else ""
T = {}


def open_asset(stem):
    p = PROJECT / "assets" / f"{stem}{SUFFIX}.blend"
    if not p.is_file():  # assets intentionally not polished are tested from their original file
        p = PROJECT / "assets" / f"{stem}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(p))


def setp(root, **props):
    for k, v in props.items():
        root[k] = float(v)
    root.update_tag()


def ev():
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()


def bsdf_in(mat_name, socket, dg):
    m = bpy.data.materials[mat_name].evaluated_get(dg)
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[socket].default_value


def O(name, dg):
    return bpy.data.objects[name].evaluated_get(dg)


def need(names):
    return [n for n in names if n not in bpy.data.objects]


# ---- master assets
open_asset("phone_exterior")
root = bpy.data.objects["PHONE_Root"]
root["shell_opacity"], root["screen_glow"] = 0.25, 4.0
root.update_tag()
dg = ev()
T["phone_exterior: shell_opacity=0.25 -> frame alpha"] = round(bsdf_in("PHONE_Mat_Frame", "Alpha", dg), 3)
T["phone_exterior: screen_glow=4 -> emission strength"] = round(bsdf_in("PHONE_Mat_Screen", "Emission Strength", dg), 3)

open_asset("car_stylized")
root = bpy.data.objects["CAR_Root"]
root["wheel_rotation"] = 1.5
root.update_tag()
dg = ev()
T["car_stylized: wheel_rotation=1.5 -> wheel Y rotation"] = round(O("CAR_Wheel_FL", dg).rotation_euler[1], 3)
setp(root, headlight_glow=7)
dg = ev()
T["car_stylized: headlight_glow=7 -> emission (new check)"] = round(bsdf_in("CAR_Mat_Headlight", "Emission Strength", dg), 3)

open_asset("road_set")
face = bpy.data.objects["ANCHOR_BarrierFace"].matrix_world.translation
stop = bpy.data.objects["ANCHOR_CarStop"].matrix_world.translation
T["road_set: barrier face x - car stop x (expect 2.12 = bumper anchor)"] = round(face.x - stop.x, 4)

# ---- mechanism assets
open_asset("phone_interior_concept")
root = bpy.data.objects["PHONEINT_Root"]
setp(root, glow_accel=5)
dg = ev()
T["phone_interior_concept: glow_accel=5 -> emission strength"] = round(bsdf_in("PHONEINT_Mat_Sensor_Accel", "Emission Strength", dg), 3)
pts = [O(o.name, dg).matrix_world @ Vector(c) for o in bpy.data.collections["ASSET_PhoneInterior"].all_objects if o.type == "MESH" and not o.hide_render for c in o.bound_box]
lo = [round(min(p[i] for p in pts), 4) for i in range(3)]
hi = [round(max(p[i] for p in pts), 4) for i in range(3)]
shell = ((-0.03575, -0.0039, -0.07335), (0.03575, 0.0039, 0.07335))
T["phone_interior_concept: fits_inside_phone_shell"] = all(lo[i] >= shell[0][i] - 1e-5 and hi[i] <= shell[1][i] + 1e-5 for i in range(3))

open_asset("sensor_accel_concept")
root = bpy.data.objects["ACCEL_Root"]
setp(root, displacement=1)
dg = ev()
T["sensor_accel: displacement=1 -> mass x (expect 0.38)"] = round(O("ACCEL_Mass", dg).matrix_world.translation.x, 3)
T["sensor_accel: displacement=1 -> west spring length (expect 1.03)"] = round(O("ACCEL_Spring_WN", dg).scale.x, 3)
T["sensor_accel: displacement=1 -> east spring length (expect 0.27)"] = round(O("ACCEL_Spring_EN", dg).scale.x, 3)
tip = O("ACCEL_MovingFinger_NE1", dg).matrix_world.translation.x + 0.50
T["sensor_accel: displacement=1 -> clearance moving finger tip to fixed block (must be > 0)"] = round(0.94 - tip, 3)

open_asset("sensor_gyro_concept")
root = bpy.data.objects["GYRO_Root"]
setp(root, twist=1, vibration=1)
dg = ev()
r = O("GYRO_Rotor", dg)
T["sensor_gyro: twist=1 -> rotor Z degrees (expect 40)"] = round(math.degrees(r.rotation_euler.z), 2)
T["sensor_gyro: vibration=1 -> rotor scale x,y (expect 1.14, 0.86)"] = [round(r.scale.x, 3), round(r.scale.y, 3)]

open_asset("sensor_baro_concept")
root = bpy.data.objects["BARO_Root"]
setp(root, pressure=1)
dg = ev()
ob = O("BARO_Membrane", dg)
me = ob.to_mesh()
T["sensor_baro: pressure=1 -> lowest membrane point, local z (expect about -0.33)"] = round(min(v.co.z for v in me.vertices), 3)
ob.to_mesh_clear()

# ---- support assets
open_asset("car_interior_dash")
T["dash missing"] = need(["DASH_Root", "ANCHOR_PhoneMount", "ANCHOR_DriverEye", "CAM_Target_Dash"])
T["dash mount rotation z deg (expect -90)"] = round(math.degrees(bpy.data.objects["ANCHOR_PhoneMount"].rotation_euler.z), 1)
setp(bpy.data.objects["DASH_Root"], gauge_glow=3)
dg = ev()
T["dash gauge_glow=3 -> gauge emission (new check)"] = round(bsdf_in("DASH_Mat_Gauge", "Emission Strength", dg), 3)

open_asset("car_cutaway")
T["cutaway missing"] = need(["CUT_Root", "ANCHOR_Dash", "ANCHOR_WaveStart", "ANCHOR_CabinCenter", "CAM_Target_Cutaway"])
ys = [(o.matrix_world @ Vector(c)).y for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]
T["cutaway y range (expect open side at about 0)"] = [round(min(ys), 3), round(max(ys), 3)]

open_asset("phone_ui_screens")
r = bpy.data.objects["PHONEUI_Root"]
dg = ev()
T["ui default: alert/call group scale (expect 0, 0)"] = [round(O("PHONEUI_AlertGroup", dg).scale.x, 3), round(O("PHONEUI_CallGroup", dg).scale.x, 3)]
setp(r, alert_visible=1, countdown=0.5)
dg = ev()
T["ui alert_visible=1 -> alert scale (expect 1)"] = round(O("PHONEUI_AlertGroup", dg).scale.x, 3)
T["ui countdown=0.5 -> dot 3, dot 7, dot 9 emission (expect 3, 0.1, 0.1)"] = [round(bsdf_in(f"PHONEUI_Mat_CountDot_{i:02d}", "Emission Strength", dg), 3) for i in (3, 7, 9)]
ui_y = [(o.matrix_world @ Vector(c)).y for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]
T["ui sits in front of the screen: y range (screen front is -0.00427)"] = [round(min(ui_y), 5), round(max(ui_y), 5)]
setp(r, call_visible=1, ui_glow=4)
dg = ev()
T["ui call_visible=1 -> call scale; ui_glow=4 -> call bg emission (new check)"] = [round(O("PHONEUI_CallGroup", dg).scale.x, 3), round(bsdf_in("PHONEUI_Mat_CallBg", "Emission Strength", dg), 3)]

open_asset("fx_schematics")
T["fx missing"] = need(["FXWAVE_Root", "FXSOUND_Root", "FXCALL_Root", "FXGPS_Root", "FXSIG_Root", "ANCHOR_SignalEnd"])
setp(bpy.data.objects["FXWAVE_Root"], travel=1)
setp(bpy.data.objects["FXSOUND_Root"], phase=1)
setp(bpy.data.objects["FXCALL_Root"], phase=1)
setp(bpy.data.objects["FXGPS_Root"], progress=0.5)
setp(bpy.data.objects["FXSIG_Root"], flow=1)
dg = ev()
T["wave travel=1 -> mover x (expect 1.0)"] = round(O("FXWAVE_Mover", dg).location.x, 3)
T["sound phase=1 -> ring 1 scale (expect 0.08)"] = round(O("FXSOUND_Ring_1", dg).scale.x, 3)
T["call phase=1 -> arc 1 z, scale (expect 0.6, 1.8)"] = [round(O("FXCALL_Arc_1", dg).location.z, 3), round(O("FXCALL_Arc_1", dg).scale.x, 3)]
T["gps progress=0.5 -> dot 7, dot 8, dot 9 scale (expect 1, 0, 0)"] = [round(O(f"FXGPS_Dot_{i:02d}", dg).scale.x, 3) for i in (7, 8, 9)]
T["signal flow=1 -> baro pulse x,z (expect -0.0285, 0.031)"] = [round(O("FXSIG_Pulse_baro", dg).location.x, 4), round(O("FXSIG_Pulse_baro", dg).location.z, 4)]
setp(bpy.data.objects["FXSIG_Root"], flow=0.5)
dg = ev()
T["signal flow=0.5 -> mic pulse x,z (expect -0.0105, about -0.0165)"] = [round(O("FXSIG_Pulse_mic", dg).location.x, 4), round(O("FXSIG_Pulse_mic", dg).location.z, 4)]
setp(bpy.data.objects["FXGPS_Root"], progress=1)
dg = ev()
T["gps progress=1 -> last dot scale (new check, expect 1)"] = round(O("FXGPS_Dot_14", dg).scale.x, 3)

open_asset("mini_cars")
r = bpy.data.objects["MINI_Root"]
dg = ev()
x_n0, x_c0 = O("MINI_Car_1_1", dg).location.x, O("MINI_CrashCar_4_3", dg).location.x
setp(r, drive=1)
dg = ev()
T["mini drive=1 -> normal car moved (expect 1.5)"] = round(O("MINI_Car_1_1", dg).location.x - x_n0, 3)
T["mini drive=1 -> marked car moved (expect 0.9, stopped early)"] = round(O("MINI_CrashCar_4_3", dg).location.x - x_c0, 3)
T["mini drive=1 -> marked car emission (expect 6)"] = round(bsdf_in("MINI_Mat_CrashCar", "Emission Strength", dg), 3)
T["mini car objects"] = sum(o.name.startswith(("MINI_Car_", "MINI_CrashCar_")) for o in bpy.data.objects)

open_asset("schematic_effects")
root = bpy.data.objects["SCHEMATIC_Root"]
setp(root, effect_glow=9)
dg = ev()
T["schematic_effects: anchors missing"] = need(["SCHEMATIC_Root", "ANCHOR_Effect_Pressure", "ANCHOR_Effect_Sound", "ANCHOR_Effect_Gps",
                                                 "ANCHOR_Effect_Tracers", "ANCHOR_Effect_MiniCars", "ANCHOR_Effect_CallWave"])

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({"blender": bpy.app.version_string, "suffix": SUFFIX, "tests": T}, indent=1) + "\n", encoding="utf-8")
print("CONTROLS_DONE", json.dumps(T, indent=1))
