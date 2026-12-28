"""Phase 6 look-dev renders of the observable responses. Never saves. blender -b --python preview_phase6.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import scene_phase6 as S
OUT = S.P / "previews" / "phase6"; OUT.mkdir(parents=True, exist_ok=True)
sc, cam, ctrl, mount, spot = S.build()
O = bpy.data.objects

def shot(name, off, toff, lens, t=1.0, approach=0.0, press=0.0, lid=0.0, boost=0.0, frame=30, hand=False):
    mount["show"] = 1 if hand else 0
    import rc_response as RR; RR.lid_open_steam(lid > 0.5)
    ctrl["cook_t"] = t; ctrl["steam_boost"] = boost; O["RC_Root"]["lid_open"] = lid
    mount["approach"], mount["press"] = approach, press
    S.refresh(sc, frame)
    cam.data.lens = lens; cam.location = spot + Vector(off)
    cam.rotation_euler = (spot + Vector(toff) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True); print("WROTE", name, flush=True)

shot("01_hand_approach_warm", (0.20, -0.48, 0.24), (0, -0.15, 0.07), 40, approach=0.55, hand=True)
shot("02_hand_press_cook", (0.20, -0.48, 0.24), (0, -0.15, 0.07), 40, approach=1.0, press=1.0, hand=True)
shot("03_lamp_warm_closeup", (0.07, -0.34, 0.12), (0, -0.15, 0.104), 85)
shot("04_lid_open_steam_top", (0.0, -0.16, 0.62), (0, 0.0, 0.12), 32, lid=1.0, boost=1.0)
shot("05_kitchen_cooking_steam", (0.50, -1.30, 0.42), (0, 0, 0.18), 35, t=0.40, frame=40)
shot("06_kitchen_warm", (0.50, -1.30, 0.42), (0, 0, 0.18), 35, t=1.0, frame=40)
print("PREVIEW6_DONE", flush=True)
