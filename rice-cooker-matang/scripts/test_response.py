"""Phase 6 numeric test: lever press by the hand re-attaches the magnet without rewinding the cook; lid-open steam;
lamps; hand-pad contact.  blender -b --python test_response.py -- OUT.json"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import scene_phase6 as S
import rc_behavior as RB
out = sys.argv[sys.argv.index("--") + 1]
sc, cam, ctrl, mount, spot = S.build()
O = bpy.data.objects
res = {"errors": [], "samples": {}}

def snap(tag):
    S.refresh(sc, 30)
    e = S.ev
    pad = O["FINGER_TouchPoint"].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation.copy()
    lev = e(O["ANCHOR_LeverPress"]).matrix_world.translation.copy()
    mag = e(O["SENS_MagnetN"]).matrix_world.translation.z
    disc = e(O["SENS_SpecialMetal"]).matrix_world.translation.z
    s = {"cook_t": ctrl["cook_t"], "approach": mount["approach"], "press": mount["press"],
         "ctrl_press": e(ctrl)["press"], "attached": e(O["SENS_Root"])["attached"], "lever_down": e(O["RC_Root"])["lever_down"],
         "lamp_cook": e(O["RC_Root"])["lamp_cook"], "lamp_warm": e(O["RC_Root"])["lamp_warm"],
         "water_level": e(O["FOOD_Root"])["water_level"], "rice_swell": e(O["FOOD_Root"])["rice_swell"],
         "pad_to_lever_mm": round((pad - lev).length * 1000, 2), "magnet_disc_dz_mm": round((disc - mag) * 1000, 2),
         "lamp_light_cook_W": round(O["LGT_lamp_cook"].data.evaluated_get(bpy.context.evaluated_depsgraph_get()).energy, 4)}
    res["samples"][tag] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()}
    return s

ctrl["cook_t"] = 1.0
mount["approach"], mount["press"] = 0.0, 0.0; a = snap("warm_hand_away")
mount["approach"], mount["press"] = 1.0, 0.0; b = snap("hand_touching")
mount["approach"], mount["press"] = 1.0, 1.0; c = snap("hand_pressed")
if a["attached"] > 0.01 or a["lamp_warm"] < 0.99: res["errors"].append("warm state wrong before press")
if b["pad_to_lever_mm"] > 3.0: res["errors"].append(f"pad not on lever at touch: {b['pad_to_lever_mm']} mm")
if c["attached"] < 0.99 or c["lever_down"] < 0.99 or c["lamp_cook"] < 0.99: res["errors"].append("press did not re-attach/turn cook on")
if abs(c["water_level"] - 0.0) > 1e-4 or abs(c["rice_swell"] - 1.0) > 1e-4: res["errors"].append("press rewound the cooking story")
if c["pad_to_lever_mm"] > 6.0: res["errors"].append(f"pad left the lever while pressing: {c['pad_to_lever_mm']} mm")
if c["lamp_light_cook_W"] <= 0: res["errors"].append("cook lamp light off while cooking")
# lid-open steam burst + vent emitter rides on the lid
ctrl["steam_boost"] = 1.0; O["RC_Root"]["lid_open"] = 1.0; mount["approach"], mount["press"] = 0.0, 0.0
S.refresh(sc, 30)
st = S.ev(O["STEAM_Root"])["steam"]
em_z = S.ev(O["STEAM_Vent_Emitter"]).matrix_world.translation.copy()
res["samples"]["lid_open"] = {"steam": round(st, 3), "vent_emitter": [round(x, 4) for x in em_z]}
if st < 0.99: res["errors"].append("steam_boost not reaching STEAM_Root")
O["RC_Root"]["lid_open"] = 0.0; S.refresh(sc, 30)
closed = S.ev(O["STEAM_Vent_Emitter"]).matrix_world.translation.copy()
if (em_z - closed).length < 0.05: res["errors"].append("vent steam emitter does not follow the lid")
res["expected_press_formula"] = RB.evaluate(1.0, press=1.0)
json.dump(res, open(out, "w"), indent=1)
print("RESPONSE_TEST errors:", len(res["errors"]), res["errors"][:5], flush=True)
print("SAMPLES", json.dumps(res["samples"]), flush=True)
