"""FX_ancestor_shadow: cangkang berbulu yang TIDAK terlihat kamera tetapi MENJATUHKAN BAYANGAN (S15). Blender 5.2, Eevee.

blender -b -P scripts/build_fx_ancestor_shadow.py

Metafora (c08): bayangan anak di dinding perlahan menebal berbulu lalu kembali tipis = "sisa warisan nenek moyang
yang lebih berbulu". BUKAN rekonstruksi spesies tertentu dan tidak menggambar urutan evolusi.

Dibuat di ruang rest CHR_kid (berdiri, menghadap -Y). Tiap bagian punya custom prop 'bone' (nama tulang KID_Rig).
Di scene shot, panggil scripts/bk_fx.py: attach_ancestor_shadow() -> parent tiap bagian ke tulangnya,
jadi cangkang ikut pose anak (mis. duduk di kasur).
Kontrol ANC_Root.furry 0..1: 0 = cangkang di dalam tubuh (bayangan normal), 1 = bayangan tebal berbulu.
Semua bagian: visible_camera = False, visible_shadow = True.
"""
import pathlib
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bk_common as C  # noqa: E402

sc = C.reset()
coll = C.collection("FX_ancestor_shadow")
root = C.empty("ANC_Root", coll, kind="ARROWS", size=0.1)
C.prop(root, "furry", 0.0, "0 = bayangan normal, 1 = bayangan tebal berbulu", 0.0, 1.0)
C.prop(root, "spike", 1.0, "seberapa runcing/berbulu tepi bayangan", 0.0, 2.0)
M = C.principled("MAT_Anc_ShadowOnly", (0.05, 0.05, 0.05), rough=1.0)

tex = bpy.data.textures.new("TEX_AncFur", "CLOUDS")
tex.noise_scale = 0.012
tex.noise_depth = 2
tex.noise_basis = "VORONOI_F2_F1"

# (nama, tulang, titik a, titik b, radius x, radius y) ruang rest CHR_kid
PARTS = [
    ("Head", "head", (0, 0, 0.92), (0, 0, 1.12), 0.135, 0.13),
    ("Neck", "neck", (0, 0, 0.83), (0, 0, 0.9), 0.06, 0.06),
    ("Torso", "spine", (0, 0, 0.6), (0, 0, 0.84), 0.12, 0.085),
    ("UpperArm.L", "upperarm.L", (0.135, 0, 0.83), (0.17, 0.01, 0.66), 0.04, 0.04),
    ("Forearm.L", "forearm.L", (0.17, 0.01, 0.66), (0.19, 0, 0.5), 0.034, 0.034),
    ("Hand.L", "hand.L", (0.19, 0, 0.5), (0.2, -0.005, 0.42), 0.032, 0.02),
    ("UpperArm.R", "upperarm.R", (-0.135, 0, 0.83), (-0.17, 0.01, 0.66), 0.04, 0.04),
    ("Forearm.R", "forearm.R", (-0.17, 0.01, 0.66), (-0.19, 0, 0.5), 0.034, 0.034),
    ("Hand.R", "hand.R", (-0.19, 0, 0.5), (-0.2, -0.005, 0.42), 0.032, 0.02),
    ("Thigh.L", "thigh.L", (0.068, 0, 0.58), (0.072, -0.01, 0.32), 0.055, 0.055),
    ("Shin.L", "shin.L", (0.072, -0.01, 0.32), (0.072, 0, 0.06), 0.042, 0.042),
    ("Thigh.R", "thigh.R", (-0.068, 0, 0.58), (-0.072, -0.01, 0.32), 0.055, 0.055),
    ("Shin.R", "shin.R", (-0.072, -0.01, 0.32), (-0.072, 0, 0.06), 0.042, 0.042),
]

for name, bone, a, b, rx, ry in PARTS:
    a, b = Vector(a), Vector(b)
    o = C.prim("ico", f"ANC_{name}", coll, subdivisions=5, radius=1.0, location=(a + b) / 2)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    o.scale = (rx, ry, (b - a).length / 2 + min(rx, ry) * 0.4)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o["bone"] = bone
    o.parent = root
    # skala dari titik tengah bagian: 0.9 (di dalam tubuh) -> 1.32 (tebal)
    for i in range(3):
        C.drive(o, "scale", i, root, "furry", "0.9 + 0.42*var")
    dp = o.modifiers.new("Fur", "DISPLACE")
    dp.texture = tex
    dp.texture_coords = "GLOBAL"
    dp.mid_level = 0.15
    fc = dp.driver_add("strength")
    d = fc.driver
    d.type = "SCRIPTED"
    for nm, pth in (("f", '["furry"]'), ("s", '["spike"]')):
        v = d.variables.new()
        v.name = nm
        v.targets[0].id = root
        v.targets[0].data_path = pth
    d.expression = "0.035*f*s"
    C.assign(o, M)
    o.visible_camera = False
    o.visible_diffuse = False
    o.visible_glossy = False
    o.visible_volume_scatter = False
    o.visible_shadow = True

C.stats(coll)
C.save(C.PROJECT / "assets" / "FX_ancestor_shadow.blend")
