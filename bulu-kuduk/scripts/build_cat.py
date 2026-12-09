"""CHR_cat: kucing oranye stilistik (gaya bentuk halus seperti CHR_kid). Blender 5.2, Eevee.

blender -b -P scripts/build_cat.py

Skala nyata (meter): panjang badan ±0,45 m, tinggi bahu ±0,25 m. Kepala menghadap +X, berdiri di z=0.
Kontrol di CAT_Root:
  puff    0..1  takut: bulu badan & ekor mengembang, punggung melengkung, kaki menegak, telinga ke belakang
  loaf    0..1  duduk melingkar (di pangkuan / lantai): kaki terlipat, badan turun
  look_x -1..1  kepala menoleh (kiri/kanan)
  blink   0..1  mata menutup
Siluet saat puff=1 dipakai untuk bayangan di pintu (S02) dan reveal (S11), jadi jaga telinga & ekor tetap terbaca.
"""
import math
import pathlib
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bk_common as C  # noqa: E402

sc = C.reset()
coll = C.collection("CHR_cat")
root = C.empty("CAT_Root", coll, kind="ARROWS", size=0.2)
C.prop(root, "puff", 0.0, "0 = santai, 1 = takut: bulu mengembang, punggung melengkung", 0.0, 1.0)
C.prop(root, "loaf", 0.0, "0 = berdiri, 1 = duduk melingkar (kaki terlipat)", 0.0, 1.0)
C.prop(root, "look_x", 0.0, "kepala menoleh -1 kanan .. 1 kiri", -1.0, 1.0)
C.prop(root, "blink", 0.0, "mata menutup", 0.0, 1.0)

FUR = C.principled("MAT_Cat_Fur", (0.62, 0.30, 0.09), rough=0.75)
FUR.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.4
WHITE = C.principled("MAT_Cat_White", (0.86, 0.82, 0.76), rough=0.8)
PINK = C.principled("MAT_Cat_Pink", (0.85, 0.48, 0.50), rough=0.6)
EYE = C.principled("MAT_Cat_Eye", (0.55, 0.62, 0.15), rough=0.15, emit=(0.6, 0.7, 0.2), emit_strength=0.15)
PUPIL = C.principled("MAT_Cat_Pupil", (0.01, 0.01, 0.01), rough=0.1)

H = 0.21      # tinggi pinggul/bahu (alas badan) saat berdiri
ARCH = 0.07   # badan naik saat puff
import os
ARCH_EXPR = os.environ.get("CAT_ARCH_EXPR", "radians(28)*var")  # punggung melengkung
DROP = 0.15   # badan turun saat loaf

body_grp = C.empty("CAT_BodyGroup", coll, loc=(0, 0, 0), parent=root, size=0.1)
C.drive(body_grp, "location", 2, root, "puff", f"var*{ARCH}")
fc = body_grp.driver_add("location", 2)
d = fc.driver
d.type = "SCRIPTED"
for nm, pth in (("p", '["puff"]'), ("l", '["loaf"]')):
    v = d.variables.new()
    v.name = nm
    v.targets[0].id = root
    v.targets[0].data_path = pth
d.expression = f"p*{ARCH}*(1-l) - l*{DROP}"


arch_o = C.empty("CAT_ArchOrigin", coll, loc=(0, 0, H + 0.07), parent=body_grp, size=0.05)


def bend(o, axis_angle_expr):
    m = o.modifiers.new("Arch", "SIMPLE_DEFORM")
    m.deform_method = "BEND"
    m.deform_axis = "Y"
    m.origin = arch_o
    C.drive(m, "angle", None, root, "puff", axis_angle_expr)
    return m


# badan (sumbu panjang X)
body = C.prim("sphere", "CAT_Body", coll, segments=48, ring_count=24, radius=1.0, location=(0, 0, H + 0.07))
body.scale = (0.22, 0.105, 0.105)
C.apply_scale(body)
C.assign(body, FUR)
C.keep_parent(body, body_grp)
belly = C.prim("sphere", "CAT_Chest", coll, segments=32, ring_count=16, radius=1.0, location=(0.15, 0, H + 0.05))
belly.scale = (0.09, 0.08, 0.1)
C.apply_scale(belly)
C.assign(belly, WHITE)
C.keep_parent(belly, body_grp)

# cangkang bulu: lebih besar + berduri saat puff (Displace tekstur awan)
shell = body.copy()
shell.data = body.data.copy()
shell.name = shell.data.name = "CAT_FurShell"
coll.objects.link(shell)
shell.parent = body_grp
tex = bpy.data.textures.new("TEX_CatFluff", "CLOUDS")
tex.noise_scale = 0.018
tex.noise_depth = 1
dp = shell.modifiers.new("Fluff", "DISPLACE")
dp.texture = tex
dp.texture_coords = "LOCAL"
C.drive(dp, "strength", None, root, "puff", "0.004 + 0.045*var")
dp.mid_level = 0.3
for i in range(3):
    C.drive(shell, "scale", i, root, "puff", "1.0 + 0.16*var" if i else "1.0 + 0.06*var")
C.assign(shell, FUR)
for o in (body, shell, belly):
    bend(o, ARCH_EXPR)
    C.subsurf(o, 1)

# kepala
head_grp = C.empty("CAT_HeadGroup", coll, loc=(0.2, 0, H + 0.13), parent=body_grp, size=0.08)
C.drive(head_grp, "rotation_euler", 2, root, "look_x", "radians(40)*var")
C.drive(head_grp, "rotation_euler", 1, root, "puff", "radians(18)*var")  # kepala menunduk saat siaga
head = C.prim("sphere", "CAT_Head", coll, segments=40, ring_count=20, radius=1.0, location=(0.27, 0, H + 0.17))
head.scale = (0.085, 0.092, 0.08)
C.apply_scale(head)
C.assign(head, FUR)
C.keep_parent(head, head_grp)
C.subsurf(head, 1)
muzzle = C.prim("sphere", "CAT_Muzzle", coll, segments=24, ring_count=12, radius=1.0, location=(0.335, 0, H + 0.145))
muzzle.scale = (0.035, 0.05, 0.03)
C.apply_scale(muzzle)
C.assign(muzzle, WHITE)
C.keep_parent(muzzle, head_grp)
nose = C.prim("sphere", "CAT_Nose", coll, segments=12, ring_count=6, radius=0.009, location=(0.368, 0, H + 0.162))
C.assign(nose, PINK)
C.keep_parent(nose, head_grp)
for side in (1, -1):
    s = "L" if side > 0 else "R"
    ear_p = C.empty(f"CAT_EarPivot_{s}", coll, loc=(0.06, side * 0.05, 0.105), parent=head_grp, size=0.03)  # lokal thd head_grp
    ear_p.rotation_euler = (math.radians(-12 * side), 0, 0)
    C.drive(ear_p, "rotation_euler", 1, root, "puff", "radians(-28)*var")  # telinga ke belakang
    ear = C.prim("cone", f"CAT_Ear_{s}", coll, vertices=4, radius1=0.035, radius2=0.002, depth=0.07,
                 location=(0.26, side * 0.05, H + 0.27), smooth=False)
    ear.rotation_euler = (0, 0, math.radians(45))
    C.assign(ear, FUR)
    C.keep_parent(ear, ear_p)
    inner = C.prim("cone", f"CAT_EarInner_{s}", coll, vertices=4, radius1=0.022, radius2=0.002, depth=0.05,
                   location=(0.275, side * 0.05, H + 0.262), smooth=False)
    inner.rotation_euler = (0, 0, math.radians(45))
    C.assign(inner, PINK)
    C.keep_parent(inner, ear_p)
    eye = C.prim("sphere", f"CAT_Eye_{s}", coll, segments=20, ring_count=10, radius=0.017,
                 location=(0.335, side * 0.036, H + 0.19))
    eye.scale = (0.7, 1, 1)
    C.assign(eye, EYE)
    C.keep_parent(eye, head_grp)
    C.drive(eye, "scale", 2, root, "blink", "max(0.08, 1 - var)")
    pupil = C.prim("sphere", f"CAT_Pupil_{s}", coll, segments=12, ring_count=6, radius=1.0,
                   location=(0.347, side * 0.036, H + 0.19))
    pupil.scale = (0.004, 0.005, 0.012)
    C.assign(pupil, PUPIL)
    C.keep_parent(pupil, eye)
    # pupil melebar saat takut
    C.drive(pupil, "scale", 1, root, "puff", "0.005 + 0.007*var")

# kaki: origin di telapak, tumbuh ke atas; panjang mengikuti tinggi badan
for fx in (0.14, -0.14):
    for fy in (0.055, -0.055):
        nm = f"CAT_Leg_{'F' if fx > 0 else 'B'}{'L' if fy > 0 else 'R'}"
        leg = C.prim("cyl", nm, coll, vertices=16, radius=0.026, depth=1.0, location=(fx, fy, 0.5))
        for v in leg.data.vertices:
            v.co.z += 0.5
            if v.co.z > 0.5:
                v.co.xy *= 1.25  # paha sedikit lebih tebal
        leg.location = (fx, fy, 0.0)
        leg.scale = (1, 1, H + 0.02)
        leg.parent = root
        C.assign(leg, FUR if fx < 0 else WHITE)
        fc = leg.driver_add("scale", 2)
        d = fc.driver
        d.type = "SCRIPTED"
        for vn, pth in (("p", '["puff"]'), ("l", '["loaf"]')):
            var = d.variables.new()
            var.name = vn
            var.targets[0].id = root
            var.targets[0].data_path = pth
        d.expression = f"max(0.02, {H + 0.02} + p*{ARCH * 0.55}*(1-l) - l*{DROP + 0.04})"
        paw = C.prim("sphere", nm + "_Paw", coll, segments=16, ring_count=8, radius=1.0, location=(fx + 0.01, fy, 0.015))
        paw.scale = (0.035, 0.028, 0.018)
        C.assign(paw, WHITE)
        paw.parent = root
        paw.location = (fx + 0.01, fy, 0.015)
        paw.matrix_parent_inverse.identity()

# ekor: kurva bezier, tebal & tegak saat puff
cu = bpy.data.curves.new("CAT_Tail", "CURVE")
cu.dimensions = "3D"
cu.bevel_resolution = 4
cu.use_fill_caps = True
sp = cu.splines.new("BEZIER")
sp.bezier_points.add(3)
pts = [(0, 0, 0), (-0.09, 0, 0.03), (-0.16, 0.02, 0.1), (-0.19, 0.04, 0.2)]
for bp, co in zip(sp.bezier_points, pts):
    bp.co = co
    bp.handle_left_type = bp.handle_right_type = "AUTO"
for i, bp in enumerate(sp.bezier_points):
    bp.radius = 1.0 - 0.45 * i / 3
tail = bpy.data.objects.new("CAT_Tail", cu)
coll.objects.link(tail)
tail.location = (-0.2, 0, H + 0.08)
tail.parent = body_grp
C.drive(cu, "bevel_depth", None, root, "puff", "0.02 + 0.03*var")
C.drive(tail, "rotation_euler", 1, root, "puff", "radians(40)*var")  # ekor naik tegak
fc = tail.driver_add("rotation_euler", 2)
fc.driver.type = "SCRIPTED"
v = fc.driver.variables.new()
v.name = "l"
v.targets[0].id = root
v.targets[0].data_path = '["loaf"]'
fc.driver.expression = "radians(110)*l"  # ekor melingkar ke samping saat loaf
C.assign(tail, FUR)

C.stats(coll)
C.save(C.PROJECT / "assets" / "CHR_cat.blend")
