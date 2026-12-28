"""SET_kebun_kuburan: kebun pisang dekat kuburan (S09 pagi berkabut, S16-S18 malam pencarian).
Run: blender -b -P scripts/build_kebun_kuburan.py
Base = objects APPENDED (copied) from banaspati-folklore/assets/SET_village_swamp_graveyard.blend (source untouched).
Swamp water hidden; banana trees + bushes added around the graves; two light rigs switched by
CTRL_TimeOfDay["time"]: 0 = malam (pencarian), 1 = pagi berkabut (anak ditemukan).
"""
import math
import random
import sys
import pathlib

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402

A = C.ASSETS
SRC = C.PROJECT.parent / "banaspati-folklore" / "assets" / "SET_village_swamp_graveyard.blend"
deg = math.radians
rng = random.Random(5)


def instance_prop(blend, coll_name, name, coll, loc, rot_z=0.0, scale=1.0, parent=None):
    src = bpy.data.collections.get(coll_name)
    if src is None:
        with bpy.data.libraries.load(str(A / blend), link=False) as (df, dt):
            dt.collections = [coll_name]
        src = bpy.data.collections[coll_name]
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"; e.instance_collection = src
    e.location = loc; e.rotation_euler = (0, 0, rot_z); e.scale = (scale,) * 3
    coll.objects.link(e)
    if parent:
        C.keep_parent(e, parent)
    return e


def main():
    sc = C.reset()
    root_c = C.collection("SET_kebun_kuburan")
    base_c = C.collection("KEBUN_Base_fromBanaspati", root_c)
    veg_c = C.collection("KEBUN_Vegetation", root_c)
    night_c = C.collection("KEBUN_LightsNight", root_c)
    morn_c = C.collection("KEBUN_LightsMorning", root_c)
    anc_c = C.collection("KEBUN_Anchors", root_c)
    R = C.empty("SET_kebun_kuburan_Root", root_c, kind="ARROWS", size=1.0)
    R["source"] = "Objek disalin dari banaspati-folklore/assets/SET_village_swamp_graveyard.blend (file sumber tidak diubah)."

    with bpy.data.libraries.load(str(SRC), link=False) as (df, dt):
        dt.objects = list(df.objects)
    for o in dt.objects:
        if o is None:
            continue
        (night_c if o.type == "LIGHT" else base_c).objects.link(o)
    src_root = bpy.data.objects["SET_Root"]; src_root.parent = R
    water = bpy.data.objects.get("ENV_SwampWater")
    if water:
        water.hide_render = True; water.hide_viewport = True
        water["kebun_note"] = "Disembunyikan: kebun, bukan rawa."

    terrain = bpy.data.objects["ENV_Terrain"]
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def ground(x, y):
        """Terrain height at (x, y) via ray cast on the evaluated terrain (sets sit ON the surface)."""
        hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, 50)), Vector((0, 0, -1)))
        return loc.z if hit else 0.0

    def free(x, y):  # keep camera corridors (S09 high-angle, S16 OTS) clear of trunks
        return y > 1.2 and not (-1.2 < x < 2.4 and y < 4.0)

    instance_prop("PROP_banana_tree.blend", "PROP_banana_tree", "KEBUN_Banana_Hero", veg_c, (-2.4, 3.2, ground(-2.4, 3.2)), deg(20), 1.0, R)
    placed = 0
    while placed < 9:
        x, y = rng.uniform(-9, 9), rng.uniform(1.5, 11)
        if not free(x, y) or (abs(x + 2.4) < 1.5 and abs(y - 3.2) < 1.5):
            continue
        instance_prop("PROP_banana_tree.blend", "PROP_banana_tree", f"KEBUN_Banana_{placed}", veg_c,
                      (x, y, ground(x, y)), rng.uniform(0, 6.28), rng.uniform(0.8, 1.15), R)
        placed += 1
    for i, (x, y) in enumerate([(-1.7, 3.8), (-3.4, 2.4), (3.5, 5.5), (-5.0, 7.0), (5.5, 2.5)]):
        instance_prop("PROP_bush.blend", "PROP_bush", f"KEBUN_Bush_{i}", veg_c, (x, y, ground(x, y)), rng.uniform(0, 6.28), rng.uniform(0.7, 1.0), R)
    gz = ground(-2.4, 2.75)

    # anchors (camera presets used by previews + shot builders)
    for n, p in {"ANCHOR_KidSit": (-2.4, 2.75, gz), "ANCHOR_KidHide": (-2.0, 3.55, ground(-2.0, 3.55)),
                 "ANCHOR_Cam_S09": (-0.2, -2.6, 3.2), "ANCHOR_Look_S09": (-2.4, 3.0, 0.9),
                 "ANCHOR_Cam_S16": (1.6, -1.2, 1.6), "ANCHOR_Look_S16": (-2.2, 3.3, 0.8),
                 "ANCHOR_SearchPathA": (3.0, -2.0, 0.6), "ANCHOR_SearchPathB": (-4.0, 6.0, 0.6)}.items():
        C.empty(n, anc_c, loc=p, parent=R)

    # world + morning rig + time-of-day control
    w = bpy.data.worlds.new("WORLD_Kebun"); sc.world = w; w.use_nodes = True
    nt, L = w.node_tree, w.node_tree.links
    bg = nt.nodes["Background"]
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.name = "WORLD_TimeMix"
    mix.inputs["A"].default_value = (0.012, 0.018, 0.045, 1)   # malam
    mix.inputs["B"].default_value = (0.62, 0.68, 0.72, 1)      # pagi berkabut
    L.new(mix.outputs["Result"], bg.inputs["Color"])
    sun_d = bpy.data.lights.new("SUN_MorningMist", "SUN"); sun_d.color = (1.0, 0.86, 0.68); sun_d.angle = deg(8)
    sun = bpy.data.objects.new("SUN_MorningMist", sun_d); morn_c.objects.link(sun); C.keep_parent(sun, R)
    sun.rotation_euler = (deg(70), 0, deg(-35))
    vol = bpy.data.materials.new("MAT_MorningFog"); vol.use_nodes = True
    vnt = vol.node_tree; vnt.nodes.remove(vnt.nodes["Principled BSDF"])
    pv = vnt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.85, 0.88, 0.9, 1)
    vnt.links.new(pv.outputs[0], vnt.nodes["Material Output"].inputs["Volume"])
    fog = C.prim("cube", "KEBUN_FogVolume", morn_c, size=1, location=(0, 4, 2.5)); fog.scale = (30, 30, 5); C.assign(fog, vol)
    C.keep_parent(fog, R)
    ctrl = C.empty("CTRL_TimeOfDay", anc_c, loc=(0, -6, 2), parent=R, kind="SPHERE", size=0.4)
    C.prop(ctrl, "time", 0.0, "0 = malam (pencarian, senter) .. 1 = pagi berkabut (anak ditemukan)", 0.0, 1.0)
    C.drive(mix.inputs["Factor"], "default_value", None, ctrl, "time")
    C.drive(bg.inputs["Strength"], "default_value", None, ctrl, "time", "0.6 + 0.35*var")
    C.drive(sun_d, "energy", None, ctrl, "time", "2.2*var")
    C.drive(pv.inputs["Density"], "default_value", None, ctrl, "time", "0.012*var")
    for o in night_c.objects:  # banaspati moon rig fades out in the morning
        base = o.data.energy
        C.drive(o.data, "energy", None, ctrl, "time", f"{base}*(1-var)")
    moon = bpy.data.objects.get("EXT_MoonDisc")
    if moon:
        C.drive(moon, "hide_render", None, ctrl, "time", "var > 0.5")

    sc.eevee.taa_render_samples = 32
    C.stats(root_c)
    C.save(A / "SET_kebun_kuburan.blend")


main()
