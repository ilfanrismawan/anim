"""Phase 3 previews: render stills of ASSET_eye_cutaway / ASSET_retina_cells from shot-like camera presets.
Run: blender -b ASSET.blend -P scripts/preview_mechanism.py -- --asset eye|retina [--only name] [--res 540]
Cameras are created only in memory (the .blend is not saved). Output: previews/assets/<asset>_<view>.png
"""
import math
import os
import sys
import pathlib

import bpy
from mathutils import Vector

PROJECT = pathlib.Path(__file__).resolve().parents[1]
OUT = PROJECT / "previews" / "assets"
deg = math.radians

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    return args[args.index(name) + 1] if name in args else default


ASSET = arg("--asset", "eye")
ONLY = arg("--only")
RES = int(arg("--res", "540"))


def anchor(n):
    return bpy.data.objects[n].matrix_world.translation.copy()


# view name -> (cam location, look-at, lens mm, control overrides)
def eye_views():
    pc = anchor("ANCHOR_PupilCenter")
    return {
        "eye_01_approach": (anchor("ANCHOR_CamApproach"), pc, 50, {"pupil": 0.6}),
        "eye_02_pupilfill": (anchor("ANCHOR_CamPupilFill"), pc, 50, {"pupil": 0.6, "inner_glow": 0.15}),
        "eye_03_inside": (anchor("ANCHOR_CamInside"), anchor("ANCHOR_Fovea") + Vector((-0.1, 0, 0)), 24, {"inner_glow": 1.0, "lens_on": 0}),
        "eye_04_lookout": (anchor("ANCHOR_CamLookOut"), pc, 35, {"inner_glow": 0.3, "outside": 1.0, "pupil": 0.6}),
        "eye_05_overview": (Vector((2.6, -2.6, 1.3)), Vector((0, -0.3, 0)), 50, {"inner_glow": 0.0}),
    }


def retina_views():
    return {
        "retina_01_topdown_high": (Vector((0, 0, 24)), Vector((0, 0.01, 0)), 35, {"light_level": 1.0, "sweep_mix": 0.0}),
        "retina_02_topdown_low": (Vector((0, -0.5, 5.5)), Vector((0, 0.0, 0)), 35, {"light_level": 1.0, "sweep_mix": 0.0}),
        "retina_03_eyelevel_day": (anchor("ANCHOR_CamEyeLevel"), anchor("ANCHOR_CamEyeLevel") + Vector((0, 6, -1.7)), 35, {"light_level": 1.0, "sweep_mix": 0.0}),
        "retina_04_eyelevel_mesopic": (anchor("ANCHOR_CamEyeLevel"), anchor("ANCHOR_CamEyeLevel") + Vector((0, 6, -1.7)), 35, {"light_level": 0.5, "sweep_mix": 0.0}),
        "retina_05_eyelevel_night": (anchor("ANCHOR_CamEyeLevel"), anchor("ANCHOR_CamEyeLevel") + Vector((0, 6, -1.7)), 35, {"light_level": 0.0, "sweep_mix": 0.0}),
        "retina_06_sweep_pullback": (anchor("ANCHOR_CamPullback"), Vector((0, 0, 0)), 30, {"sweep_mix": 1.0, "sweep_pos": 0.0}),
    }


def main():
    sc = bpy.context.scene
    ctrl = bpy.data.objects.get("CTRL_Eye") or bpy.data.objects.get("CTRL_Shift")
    views = eye_views() if ASSET == "eye" else retina_views()
    defaults = {k: ctrl[k] for k in ctrl.keys() if not k.startswith("_")}
    sc.render.resolution_x, sc.render.resolution_y = RES, int(RES * 16 / 9)
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = 24
    sc.render.image_settings.file_format = "PNG"
    cam_d = bpy.data.cameras.new("CAM_Preview"); cam_d.clip_start = 0.005; cam_d.sensor_fit = "VERTICAL"
    cam = bpy.data.objects.new("CAM_Preview", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (loc, look, lens, over) in views.items():
        if ONLY and ONLY not in name:
            continue
        for k, v in defaults.items():
            ctrl[k] = v
        for k, v in over.items():
            ctrl[k] = v
        cam.location = loc
        cam.rotation_euler = (look - loc).to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = lens
        bpy.context.view_layer.update()
        sc.frame_set(sc.frame_current)  # re-evaluate drivers
        sc.render.filepath = os.path.abspath(str(OUT / f"{name}.png"))
        bpy.ops.render.render(write_still=True)
        print("PREVIEW", sc.render.filepath)


main()
