"""PROP_earphone: earphone kabel sederhana (S16: anak mendengar lagu yang mengharukan). Blender 5.2, Eevee.

blender -b -P scripts/build_earphone.py
Skala nyata. Dua earbud (EAR_Bud_L/R) dengan empty penempel EAR_Attach_L/R untuk di-parent ke telinga CHR_kid
di scene shot. Kabel: kurva bezier dengan hook ke tiap earbud, jadi kabel ikut saat earbud dipindah.
Kontrol EAR_Root.led 0..1: lampu kecil di splitter (opsional, penanda musik menyala; tanpa teks/logo).
"""
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bk_common as C  # noqa: E402

sc = C.reset()
coll = C.collection("PROP_earphone")
root = C.empty("EAR_Root", coll, kind="ARROWS", size=0.03)
C.prop(root, "led", 0.0, "lampu kecil di splitter menyala", 0.0, 1.0)
WHITE = C.principled("MAT_Ear_Plastic", (0.9, 0.9, 0.88), rough=0.25, coat=0.4)
GREY = C.principled("MAT_Ear_Tip", (0.55, 0.56, 0.58), rough=0.6)
LED = C.principled("MAT_Ear_LED", (0.2, 0.5, 1.0), rough=0.3, emit=(0.3, 0.6, 1.0), emit_strength=0.0)
C.drive(LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "led", "var*8")

buds = {}
for side, x in (("L", 0.035), ("R", -0.035)):
    att = C.empty(f"EAR_Attach_{side}", coll, loc=(x, 0, 0.30), parent=root, size=0.01)
    bud = C.prim("sphere", f"EAR_Bud_{side}", coll, segments=24, ring_count=12, radius=0.009, location=(x, 0, 0.30))
    bud.scale = (1, 0.85, 1)
    C.assign(bud, WHITE)
    C.keep_parent(bud, att)
    tip = C.prim("sphere", f"EAR_Tip_{side}", coll, segments=16, ring_count=8, radius=0.0055,
                 location=(x + (0.007 if x > 0 else -0.007), 0, 0.30))
    C.assign(tip, GREY)
    C.keep_parent(tip, att)
    stem = C.prim("cyl", f"EAR_Stem_{side}", coll, vertices=12, radius=0.0028, depth=0.018, location=(x, 0, 0.289))
    C.assign(stem, WHITE)
    C.keep_parent(stem, att)
    buds[side] = att

split = C.empty("EAR_Split", coll, loc=(0, -0.01, 0.17), parent=root, size=0.01)
sp_o = C.prim("cyl", "EAR_Splitter", coll, vertices=12, radius=0.004, depth=0.014, location=(0, -0.01, 0.17))
C.assign(sp_o, WHITE)
C.keep_parent(sp_o, split)
led = C.prim("sphere", "EAR_LED", coll, segments=8, ring_count=4, radius=0.0012, location=(0, -0.0142, 0.172))
C.assign(led, LED)
C.keep_parent(led, split)


def cable(name, pts, hooks):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0011
    cu.bevel_resolution = 2
    spl = cu.splines.new("BEZIER")
    spl.bezier_points.add(len(pts) - 1)
    for bp, co in zip(spl.bezier_points, pts):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    coll.objects.link(o)
    o.parent = root
    C.assign(o, WHITE)
    bpy.context.view_layer.update()
    for idx, emp in hooks:
        h = o.modifiers.new(f"Hook_{emp.name}", "HOOK")
        h.object = emp
        h.matrix_inverse = emp.matrix_world.inverted()
        h.vertex_indices_set([idx * 3, idx * 3 + 1, idx * 3 + 2])  # titik bezier = 3 vertex (handle kiri, titik, handle kanan)
    return o


cable("EAR_Cable_L", [(0.035, 0, 0.281), (0.03, -0.012, 0.23), (0, -0.01, 0.177)], [(0, buds["L"]), (2, split)])
cable("EAR_Cable_R", [(-0.035, 0, 0.281), (-0.03, -0.012, 0.23), (0, -0.01, 0.177)], [(0, buds["R"]), (2, split)])
cable("EAR_Cable_Main", [(0, -0.01, 0.163), (0.01, -0.03, 0.08), (0.02, -0.05, 0.0)], [(0, split)])
C.stats(coll)
C.save(C.PROJECT / "assets" / "PROP_earphone.blend")
