"""Render series characters (Assets/characters/CHR_Seri.blend) as transparent PNGs for subscriber stickers.

Usage: blender -b --python sticker-langganan/scripts/render_stickers.py [-- ID ...]
Output: sticker-langganan/raw/<ID>.png (1024x1024 RGBA). Text + outline: compose_stickers.py.
"""
import pathlib
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, r"D:\Anim\video\foto-bertiga\scripts")
import build_characters as BC  # noqa: E402  (pose/expression API, works on CHR_Seri object names)

HERE = pathlib.Path(__file__).resolve().parents[2] / "Assets/sticker-langganan"
RAW = HERE / "raw"
RAW.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sticker_list import STICKERS  # noqa: E402

LIB = pathlib.Path(r"D:\Anim\Assets\characters\CHR_Seri.blend")
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

COLS = {  # chr -> collections to show
    "MANEH": ["CHR_maneh"], "JULE": ["CHR_jule"], "JULEK": ["CHR_jule_kerudung"], "ASEP": ["CHR_asep"],
    "INDUNG": ["CHR_indung"], "ABEL": ["CHR_Abel", "PROP_GehuDipegang"], "WOWO": ["CHR_PakWowo", "PROP_Centong"],
    "SUNDEL": ["CHR_Sundel_Baddie", "PROP_Helm_Bogo"], "KUNTI": ["CHR_Kunti_Baddie"], "MIE": ["CHR_MieAyam"],
}
CLAY = {"MANEH", "JULE", "JULEK", "ASEP", "INDUNG"}
FX_ALL = ("sweat", "finger_up", "headset", "eyebag1", "eyebag2", "eyebag3",
          "coret_alis", "coret_jenggot", "coret_kacamata", "coret_kumis", "coret_pipi")


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def all_objects(col):
    out = set(col.objects)
    for c in col.children_recursive:
        out |= set(c.objects)
    return out


bpy.ops.wm.open_mainfile(filepath=str(LIB))
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = sc.render.resolution_y = 1024
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.eevee.taa_render_samples = 64
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = -1.25

for ob in [o for o in sc.objects if o.type in ("LIGHT", "CAMERA")]:
    ob.hide_render = True
for nm, loc, en, size, colr in (("Key", (-2.5, -4, 4.5), 700, 3, (1.0, 0.95, 0.88)),
                                ("Fill", (3.5, -3, 2.5), 320, 4, (0.86, 0.9, 1.0)),
                                ("Rim", (0.5, 3, 3.5), 600, 2.5, (1.0, 1.0, 1.0))):
    ld = bpy.data.lights.new(nm, "AREA")
    ld.energy, ld.size, ld.color = en, size, colr
    lo = bpy.data.objects.new(f"STK_{nm}", ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    look_at(lo, (0, 0, 1.1))
w = bpy.data.worlds.new("STK_World")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
sc.world = w

cd = bpy.data.cameras.new("STK_Cam")
cd.lens = 70
cam = bpy.data.objects.new("STK_Cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam

# remember original state of rigged chars so props reset between stickers
orig_props = {}
for P in CLAY | {"ABEL", "WOWO", "SUNDEL", "KUNTI", "MIE"}:
    r = bpy.data.objects.get(f"{P}_Root")
    if r is not None:
        orig_props[P] = {k: r[k] for k in r.keys() if isinstance(r[k], float)}
orig_hide = {o.name: o.hide_render for o in bpy.data.objects}


def show_only(P):
    keep = set(COLS[P])
    for c in bpy.data.collections:
        if c.name.startswith(("CHR_", "PROP_")):
            c.hide_render = c.name not in keep
    for name, h in orig_hide.items():
        ob = bpy.data.objects[name]
        if ob.type not in ("LIGHT", "CAMERA"):
            ob.hide_render = h


def visible_top(P):
    dg = bpy.context.evaluated_depsgraph_get()
    zs = []
    for cn in COLS[P][:1]:
        for ob in all_objects(bpy.data.collections[cn]):
            if ob.type != "MESH" or ob.hide_render:
                continue
            ev = ob.evaluated_get(dg)
            zs += [(ev.matrix_world @ Vector(c)).z for c in ev.bound_box]
    return max(zs)


for s in STICKERS:
    if only and s["id"] not in only:
        continue
    P = s["chr"]
    show_only(P)
    root = bpy.data.objects[f"{P}_Root"]
    root.location.x = 0
    if P in CLAY:
        BC.apply_pose(P, s["pose"])
        BC.set_expression(P, s["expr"])
        for fx in FX_ALL:
            BC.set_fx(P, fx, fx in s.get("fx", []))
    else:
        for k, v in orig_props[P].items():
            root[k] = v
        for k, v in s.get("props", {}).items():
            root[k] = float(v)
        rig = bpy.data.objects.get(f"{P}_Rig")
        if rig is not None and s.get("action"):
            rig.animation_data_create()
            rig.animation_data.action = bpy.data.actions[s["action"]]
    sc.frame_set(1)
    root.update_tag()
    bpy.context.view_layer.update()

    h = visible_top(P)
    dist = 2.75 * h / 1.65
    cam.location = (s.get("cam_x", 0.45) * h / 1.65, -dist, 0.836 * h)
    look_at(cam, (0, 0, s.get("aim", 0.727) * h))
    sc.render.filepath = str(RAW / f"{s['id']}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", s["id"], "top", round(h, 3))
