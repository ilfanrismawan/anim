"""Tokoh pendukung -> assets/chr_pendukung/CHR_Pendukung.blend
blender -b --factory-startup --python-exit-code 1 -P scripts/build_pendukung.py
Isi (semua dipakai ulang, file sumber tidak diubah):
  CHR_cat   dari bulu-kuduk (kontrol CAT_Root: puff = bulu berdiri/shock, loaf = tidur, look_x, blink). Kepala ke +X.
            + CAT_Kacamata (kacamata hitam, anak CAT_HeadGroup) dan CAT_Seragam (kerah putih + dasi merah), keduanya
            disembunyikan; scene builder menyalakan per segmen.
  CHR_bapak dari pocong-ketuk-panto = Pak RT (sudah berpeci dan bersarung) + tetangga.
  CHR_ibu   dari pocong-ketuk-panto = tetangga / ibu-ibu pemotret.
Posisi: kucing x 0, bapak x 1, ibu x 2."""
import math
from pathlib import Path
import bpy
from mathutils import Vector as V

OUT = Path(__file__).resolve().parents[1] / "assets" / "chr_pendukung"
SRC = {"CHR_cat": r"D:\Anim\video\bulu-kuduk\assets\CHR_cat.blend",
       "CHR_bapak": r"D:\Anim\video\pocong-ketuk-panto\assets\CHR_bapak.blend",
       "CHR_ibu": r"D:\Anim\video\pocong-ketuk-panto\assets\CHR_ibu.blend"}
TAU = 2 * math.pi

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = 60
for col, f in SRC.items():
    with bpy.data.libraries.load(f, link=False) as (src, dst):
        dst.collections = [col]
    S.collection.children.link(bpy.data.collections[col])
bpy.data.objects["BPK_Root"].location.x = 1.0
bpy.data.objects["IBU_Root"].location.x = 2.0
bpy.context.view_layer.update()


def mat(n, c, rough=.4, metal=0., coat=0.):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    return m


def ellip(n, c, r, m, col, seg=24):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    for v in bm.verts:
        v.co = V((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(n, me)
    col.objects.link(o)
    o.location = c
    return o


def box(n, c, s, m, col):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = V((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(n, me)
    col.objects.link(o)
    o.location = c
    o.modifiers.new("Bevel", "BEVEL").width = min(s) * .3
    return o


def parent_keep(o, p):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = p
    o.matrix_world = mw


cat = bpy.data.collections["CHR_cat"]
hg = bpy.data.objects["CAT_HeadGroup"]
bg = bpy.data.objects["CAT_BodyGroup"]
# ---------------------------------------------------------------- kacamata (kepala menghadap +X)
ck = bpy.data.collections.new("CAT_Kacamata")
cat.children.link(ck)
m_l = mat("CatKacamata_Lensa_Glass", (.01, .01, .012), .05, coat=1)
m_f = mat("CatKacamata_Frame_Plastic", (.015, .015, .02), .3)
for s in (-1, 1):
    o = ellip(f"CatKacamata_Lensa{'L' if s > 0 else 'R'}", (.362, s * .036, .405), (.006, .027, .02), m_l, ck)
    parent_keep(o, hg)
o = box("CatKacamata_Jembatan", (.364, 0, .412), (.006, .02, .005), m_f, ck)
parent_keep(o, hg)
for s in (-1, 1):
    o = box(f"CatKacamata_Gagang{'L' if s > 0 else 'R'}", (.31, s * .064, .41), (.1, .005, .005), m_f, ck)
    parent_keep(o, hg)
# ---------------------------------------------------------------- seragam (kerah + dasi)
cs = bpy.data.collections.new("CAT_Seragam")
cat.children.link(cs)
m_w = mat("CatSeragam_Kerah_Fabric", (.92, .92, .9), .8)
m_r = mat("CatSeragam_Dasi_Fabric", (.7, .05, .06), .7)
ring = bpy.data.meshes.new("CatSeragam_Kerah")
import bmesh
bm = bmesh.new()
n, k = 24, 8
for i in range(n):
    a = TAU * i / n
    for j in range(k):
        b = TAU * j / k
        rr = .085 + .014 * math.cos(b)
        bm.verts.new((.0 + .014 * math.sin(b), rr * math.cos(a), rr * math.sin(a)))
bm.verts.ensure_lookup_table()
for i in range(n):
    for j in range(k):
        q = [bm.verts[(i * k + j)], bm.verts[(i * k + (j + 1) % k)], bm.verts[(((i + 1) % n) * k + (j + 1) % k)], bm.verts[(((i + 1) % n) * k + j)]]
        bm.faces.new(q)
bm.to_mesh(ring)
bm.free()
for p in ring.polygons:
    p.use_smooth = True
ring.materials.append(m_w)
o = bpy.data.objects.new("CatSeragam_Kerah", ring)
cs.objects.link(o)
o.location = (.2, 0, .33)
o.rotation_euler.y = math.radians(-35)
parent_keep(o, bg)
o = box("CatSeragam_Dasi", (.27, 0, .25), (.012, .03, .09), m_r, cs)
o.rotation_euler.y = math.radians(-20)
parent_keep(o, bg)
for c in (ck, cs):
    c.hide_render = True
    c.hide_viewport = True

OUT.mkdir(parents=True, exist_ok=True)
for i in bpy.data.images:
    if i.source == "FILE":
        try:
            i.pack()
        except RuntimeError:
            pass
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "CHR_Pendukung.blend"), compress=True)
print("BUILT", [c.name for c in S.collection.children])
