"""FX_hair_strands: tambalan bulu halus + kulit bintil untuk tengkuk (nape) dan lengan (arm). Blender 5.2, Eevee.

blender -b -P scripts/build_hair_strands.py

Dua objek tambalan dalam satu file (skala nyata anak, meter):
  HAIR_Nape  ±6 x 4 cm, bulu halus (vellus) terang-tipis, untuk S01/S04/S17 (extreme macro tengkuk)
  HAIR_Arm   ±10 x 5 cm, bulu lengan, untuk S16 (lengan merinding)
Masing-masing punya root empty (HAIR_Nape_Root / HAIR_Arm_Root) dengan kontrol:
  stand    0..1  bulu rebah -> berdiri
  stagger  0..1  0 = serempak, 1 = berdiri satu per satu (4 gelombang)
  bumps    0..1  bintil kulit naik (biasanya = stand)
Bulu panjangnya distilisasi (lebih panjang & tebal dari aslinya) supaya terbaca di layar HP.
Penempatan di CHR_kid dilakukan di scene shot (parent ke tulang leher/lengan), bukan di file ini.
"""
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bk_common as C  # noqa: E402

GROUPS = 4
sc = C.reset()
coll = C.collection("FX_hair_strands")
M_SKIN = C.principled("MAT_Hair_KidSkin", (0.66, 0.45, 0.32), rough=0.55)  # = CHR_kid skin tone
M_VELLUS = C.principled("MAT_Hair_Vellus", (0.58, 0.44, 0.32), rough=0.35)
M_ARMHAIR = C.principled("MAT_Hair_Arm", (0.16, 0.10, 0.07), rough=0.4)


def build_patch(name, size, count, length, radius, mat, offset_x, seed):
    random.seed(seed)
    root = C.empty(f"{name}_Root", coll, loc=(offset_x, 0, 0), kind="ARROWS", size=0.02)
    C.prop(root, "stand", 0.0, "0 = bulu rebah, 1 = berdiri (merinding)", 0.0, 1.0)
    C.prop(root, "stagger", 0.0, "0 = serempak, 1 = berdiri satu per satu (4 gelombang)", 0.0, 1.0)
    C.prop(root, "bumps", 0.0, "bintil kulit naik", 0.0, 1.0)
    sx, sy = size
    # ---- titik bulu (jitter grid) ----
    pts = []
    n_x = int(math.sqrt(count * sx / sy))
    n_y = max(1, count // n_x)
    for i in range(n_x):
        for j in range(n_y):
            x = (i + 0.5 + random.uniform(-0.4, 0.4)) / n_x * sx - sx / 2
            y = (j + 0.5 + random.uniform(-0.4, 0.4)) / n_y * sy - sy / 2
            # tepi tambalan memudar: bulu lebih jarang di pinggir supaya menyatu dengan kulit CHR_kid
            edge = min(abs(x) / (sx / 2), 1.0) ** 4 + min(abs(y) / (sy / 2), 1.0) ** 4
            if random.random() < edge * 0.9:
                continue
            pts.append((x, y))
    # ---- kulit dengan bintil ----
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=90, y_segments=60, size=0.5)
    me = bpy.data.meshes.new(f"{name}_Skin")
    bm.to_mesh(me)
    bm.free()
    skin = bpy.data.objects.new(f"{name}_Skin", me)
    coll.objects.link(skin)
    for v in me.vertices:
        v.co.x *= sx
        v.co.y *= sy
    skin.shape_key_add(name="Basis")
    kb = skin.shape_key_add(name="Bumps")
    bh, br = radius * 5.0, radius * 9.0
    for k, v in enumerate(me.vertices):
        h = 0.0
        for (x, y) in pts:
            dx, dy = v.co.x - x, v.co.y - y
            if abs(dx) < br * 3 and abs(dy) < br * 3:
                h += bh * math.exp(-(dx * dx + dy * dy) / (2 * br * br))
        kb.data[k].co.z = min(h, bh * 1.4)
    C.drive(kb, "value", None, root, "bumps")
    C.assign(skin, M_SKIN)
    for p in me.polygons:
        p.use_smooth = True
    skin.parent = root
    # ---- bulu: satu mesh, shape key per gelombang ----
    bm = bmesh.new()
    rest_co, up_co, group_of = [], [], []
    SEG, SIDES = 4, 4
    for (x, y) in pts:
        g = random.randrange(GROUPS)
        L = length * random.uniform(0.7, 1.15)
        yaw = math.radians(random.uniform(-14, 14))           # arah rebah ±(+X)
        rest_a = math.radians(random.uniform(12, 20))         # sudut dari permukaan saat rebah
        up_a = math.radians(random.uniform(72, 86))           # saat berdiri
        curl = random.uniform(-0.25, 0.25)
        base = Vector((x, y, 0.0))
        ring_prev = None
        first = None
        for s in range(SEG + 1):
            t = s / SEG
            r = radius * (1.0 - 0.85 * t)
            ring = []
            for side in range(SIDES):
                ang = 2 * math.pi * side / SIDES
                local = Vector((0.0, math.cos(ang) * r, math.sin(ang) * r))

                def pose(a):
                    # bulu sedikit melengkung: sudut bertambah sepanjang batang
                    aa = a + curl * t * 0.6
                    d = Vector((math.cos(aa), 0.0, math.sin(aa)))
                    rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(-(aa), 3, "Y")
                    return base + Matrix.Rotation(yaw, 3, "Z") @ (d * L * t) + rot @ local

                v = bm.verts.new(pose(rest_a))
                rest_co.append(pose(rest_a))
                up_co.append(pose(up_a))
                group_of.append(g)
                ring.append(v)
            if ring_prev:
                for side in range(SIDES):
                    a, b = ring_prev[side], ring_prev[(side + 1) % SIDES]
                    c, d = ring[(side + 1) % SIDES], ring[side]
                    bm.faces.new([a, b, c, d])
            else:
                first = ring
            ring_prev = ring
        bm.faces.new(list(reversed(first)))
        bm.faces.new(ring_prev)
    me = bpy.data.meshes.new(f"{name}_Hairs")
    bm.to_mesh(me)
    bm.free()
    hairs = bpy.data.objects.new(f"{name}_Hairs", me)
    coll.objects.link(hairs)
    hairs.shape_key_add(name="Basis")
    for g in range(GROUPS):
        k = hairs.shape_key_add(name=f"Stand_g{g}")
        for i, v in enumerate(me.vertices):
            k.data[i].co = up_co[i] if group_of[i] == g else rest_co[i]
        fc = k.driver_add("value")
        d = fc.driver
        d.type = "SCRIPTED"
        for nm, pth in (("s", '["stand"]'), ("st", '["stagger"]')):
            var = d.variables.new()
            var.name = nm
            var.targets[0].id = root
            var.targets[0].data_path = pth
        # gelombang g mulai di g/GROUPS * stagger; semua selesai saat stand = 1
        d.expression = f"smoothstep(0, 1, clamp((s - {g / GROUPS:.3f}*st) / (1 - {g / GROUPS:.3f}*st + 1e-4), 0, 1))"
    # bintil mengangkat pangkal bulu juga
    hairs.parent = root
    C.drive(hairs, "location", 2, root, "bumps", f"var*{bh * 0.7:.5f}")
    C.assign(hairs, mat)
    for p in me.polygons:
        p.use_smooth = True
    print(f"{name}: {len(pts)} bulu")
    return root


build_patch("HAIR_Nape", (0.06, 0.04), 520, 0.0068, 0.00011, M_VELLUS, 0.0, 11)
build_patch("HAIR_Arm", (0.10, 0.05), 260, 0.009, 0.00022, M_ARMHAIR, 0.12, 12)
C.stats(coll)
C.save(C.PROJECT / "assets" / "FX_hair_strands.blend")
