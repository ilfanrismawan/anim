"""Phase 4 previews: put each FX into its target set (in memory only; no .blend is saved) and render stills.
Run: blender -b -P scripts/preview_fx.py -- --fx purkinje|shadow|particles|trails [--res 540]
Output: previews/assets/fx_<name>_*.png
"""
import math
import os
import sys
import pathlib

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402
import fx_purkinje  # noqa: E402

A = C.ASSETS
OUT = C.PROJECT / "previews" / "assets"
deg = math.radians
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FX = args[args.index("--fx") + 1] if "--fx" in args else "purkinje"
RES = int(args[args.index("--res") + 1]) if "--res" in args else 540


def open_set(name):
    bpy.ops.wm.open_mainfile(filepath=str(A / name))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RES, int(RES * 16 / 9), 100
    sc.eevee.taa_render_samples = 24
    sc.render.image_settings.file_format = "PNG"
    return sc


def append_coll(blend, name):
    with bpy.data.libraries.load(str(A / blend), link=False) as (df, dt):
        dt.collections = [name]
    c = dt.collections[0]
    bpy.context.scene.collection.children.link(c)
    return c


def camera(sc, loc, look, lens):
    d = bpy.data.cameras.new("CAM_Preview"); d.lens = lens; d.sensor_fit = "VERTICAL"; d.clip_start = 0.02
    o = bpy.data.objects.new("CAM_Preview", d); sc.collection.objects.link(o); sc.camera = o
    o.location = Vector(loc); o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def shoot(sc, name, frame=None):
    if frame is not None:
        sc.frame_set(frame)
    else:
        sc.frame_set(sc.frame_current)
    sc.render.filepath = os.path.abspath(str(OUT / f"fx_{name}.png"))
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath)


def ob(n):
    return bpy.data.objects[n]


def purkinje():
    sc = open_set("SET_gang_senja.blend")
    append_coll("CHR_kid_kelong.blend", "CHR_kid")
    kid = ob("KID_Root"); kid.location = (0.55, 9.6, 0); kid.rotation_euler = (0, 0, deg(-15))
    camera(sc, (-0.2, 5.2, 1.35), (0.5, 12.0, 1.15), 26)
    fx_purkinje.apply(sc)
    dusk = ob("CTRL_Dusk")
    for tag, d, v in (("a_normal", 0.35, 1.0), ("b_red_first", 0.6, 0.62), ("c_mesopic", 0.8, 0.38), ("d_rod", 1.0, 0.1)):
        dusk["dusk"] = d; sc["purkinje_vision"] = v
        shoot(sc, f"purkinje_{tag}")


def shadow():
    sc = open_set("SET_gang_senja.blend")
    append_coll("FX_kelong_shadow.blend", "FX_kelong_shadow")
    ctrl = ob("CTRL_KelongShadow"); dusk = ob("CTRL_Dusk"); dusk["dusk"] = 0.55
    rig = ob("FX_KelongShadow_Root")
    # S03: soft silhouette deep at the end of the gang, beside the bush
    rig.location = ob("ANCHOR_BushEnd").matrix_world.translation + Vector((-1.3, 0.2, -0.8))
    ctrl["presence"] = 0.85; ctrl["caster_only"] = 0
    camera(sc, (0.1, 6.0, 1.0), (-0.4, 31.0, 1.5), 55)
    shoot(sc, "shadow_s03_endofgang", 30)
    # S05: invisible caster, only its long shadow slides along the path (aerial)
    ctrl["caster_only"] = 1; ctrl["presence"] = 1.0; ctrl["cast_light"] = 1.0; dusk["dusk"] = 0.3
    sc.frame_set(30)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            print("SUNCHK", o.name, round(o.data.energy, 3), [round(math.degrees(a), 1) for a in o.matrix_world.to_euler()], o.data.use_shadow)
    rig.location = (-0.2, 22.0, 0)
    camera(sc, (5.0, 6.0, 22.0), (0, 15.0, 0), 32)
    shoot(sc, "shadow_s05_aerial", 30)


def particles():
    sc = open_set("ASSET_retina_cells.blend")
    append_coll("FX_light_particles.blend", "FX_light_particles")
    shift = ob("CTRL_Shift"); ph = ob("CTRL_Photons")
    shift["light_level"] = 1.0; ph["density"] = 1.0
    camera(sc, (0, -1.0, 9.0), (0, 0.6, 0), 30)
    shoot(sc, "particles_s12_day", 40)
    camera(sc, (0.3, -15.2, 1.7), (0.3, -9.2, 0.0), 35)
    shoot(sc, "particles_eyelevel_day", 40)
    shift["light_level"] = 0.45; ph["density"] = 0.3
    shoot(sc, "particles_eyelevel_dusk", 40)


def trails():
    sc = open_set("SET_kebun_kuburan.blend")
    append_coll("FX_flashlight_trails.blend", "FX_flashlight_trails")
    append_coll("CHR_kid_kelong.blend", "CHR_kid")
    hide = ob("ANCHOR_KidHide").matrix_world.translation
    kid = ob("KID_Root"); kid.location = hide; kid.scale = (0.8,) * 3
    ob("CTRL_TimeOfDay")["time"] = 0.0
    ctrl = ob("CTRL_Trails")
    for tag, p, cam in (("a_mid", 0.45, ((1.5, -6.0, 7.0), (-1.5, 3.5, 0))), ("b_full_aerial", 1.0, ((-1.0, 1.0, 22.0), (-1.2, 3.4, 0)))):
        ctrl["progress"] = p
        camera(sc, cam[0], cam[1], 28)
        shoot(sc, f"trails_{tag}")


{"purkinje": purkinje, "shadow": shadow, "particles": particles, "trails": trails}[FX]()
