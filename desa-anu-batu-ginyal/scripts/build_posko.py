"""CHR_KepalaDesa.blend (turunan CHR_bapak: seragam cokelat, peci, papan nama) dan PROP_Posko.blend (posko KKN + papan larangan).
blender -b --factory-startup --python-exit-code 1 -P scripts/build_posko.py"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from da_lib import *  # noqa: E402,F403

# ------------------------------------------------------------------ kepala desa (prefix BPK dipertahankan supaya driver wajahnya utuh)
C.clear_scene()
with bpy.data.libraries.load(r"D:\Anim\Assets\pocong-ketuk-panto\assets\CHR_bapak.blend", link=False) as (a, b):
    b.collections = ["CHR_bapak"]
K = b.collections[0]
K.name = "CHR_KepalaDesa"
bpy.context.scene.collection.children.link(K)
O = bpy.data.objects
KHAKI, KHAKI2 = clay("KD_Seragam", (.34, .23, .10), .75, .02), clay("KD_SeragamTua", (.22, .14, .06), .75, .02)
for o in K.objects:
    if o.type == "MESH":
        for s in o.material_slots:
            if s.material and s.material.name.startswith("MAT_Bpk_Shirt"):
                s.material = KHAKI2 if "Rib" in s.material.name else KHAKI
            elif s.material and s.material.name.startswith("MAT_Bpk_Pants"):
                s.material = KHAKI2
bpy.data.objects.remove(O["BPK_Sarung"], do_unlink=True)
KULIT = (.50, .26, .145, 1)                       # sawo matang; warna asli bapak terlihat pucat seperti hantu di siang hari
for n in ("MAT_Bpk_Skin", "MAT_Bpk_SkinFace"):
    for q in bpy.data.materials[n].node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED":
            q.inputs["Base Color"].default_value = KULIT
        elif q.type in ("MIX", "MIX_RGB"):
            w = [i for i in q.inputs if i.type == "RGBA"]
            w[0].default_value, w[1].default_value = KULIT, (.62, .22, .16, 1)
G = O["BPK_Rig"]
bpy.context.view_layer.update()


def ke_tulang(o, bone):
    mw = o.matrix_world.copy()
    o.parent, o.parent_type, o.parent_bone = G, "BONE", bone
    bpy.context.view_layer.update()
    o.matrix_world = mw


PUTIH, HITAM = clay("KD_Putih", (.85, .84, .80), .5, 0), clay("KD_Hitam", (.02, .02, .025), .5, 0)
EMAS = clay("KD_Emas", (.85, .55, .10), .35, 0)
baru = [C.box("KD_PapanNama", (0, -.152, 1.155), (.25, .016, .085), HITAM, K, bevel=.004)]
bpy.context.view_layer.update()
for t, z, s in (("KEPALA", 1.174, .040), ("DESA", 1.136, .040)):
    baru.append(C.text_obj(f"KD_Teks{t}", t, (0, -.1615, z), (R(90), 0, 0), s, PUTIH, K, None, .0008))
baru.append(C.cylinder("KD_Lencana", (.085, -.125, 1.245), (R(90), 0, 0), .026, .014, EMAS, None, K, verts=20))
bpy.context.view_layer.update()
for o in baru:
    ke_tulang(o, "spine")
save(ASET / "CHR_KepalaDesa.blend")

# ------------------------------------------------------------------ posko + papan larangan (asal = titik kepala, lantai atas z=0)
C.clear_scene()
C._MAT_CACHE.clear()
with bpy.data.libraries.load(str(ASET / "SET_DesaAnu.blend"), link=False) as (a, b):
    b.materials = ["DA_Bilik", "DA_Genteng"]
BILIK, GENTENG = b.materials
C.APPLY_BOX_SCALE = True
S = newcol("PROP_Posko")
r = C.empty("POSKO_Root", (0, 0, 0), None, S)
BAMBU, KAYU, KAYU2 = clay("PK_Bambu", (.55, .44, .18), .6, 0), clay("PK_Kayu", (.23, .12, .055), .75, 0), clay("PK_KayuMuda", (.42, .26, .12), .75, 0)
PUTIH, MERAH, HITAM = clay("PK_Putih", (.82, .80, .74), .7, 0), clay("PK_Merah", (.62, .04, .03), .6, 0), clay("PK_Hitam", (.03, .03, .035), .6, 0)
HIJAU, BIRU = clay("PK_Hijau", (.05, .22, .13), .6, 0), clay("PK_Biru", (.08, .22, .55), .6, 0)
Y0, Y1, XW = -.17, 2.05, 1.12
B = lambda n, l, s, m, **k: C.box(f"PK_{n}", l, s, m, S, r, **k)  # noqa: E731
n = 16
for i in range(n):
    B(f"Papan{i}", (-XW + (i + .5) * 2 * XW / n, (Y0 + Y1) / 2, -.025), (2 * XW / n - .012, Y1 - Y0, .05), KAYU2, bevel=.006)
B("Rangka", (0, (Y0 + Y1) / 2, -.10), (2 * XW, Y1 - Y0 - .04, .09), KAYU)
for sx in (-1, 1):
    for y in (Y0 + .06, Y1 - .06):
        C.cylinder(f"PK_Tiang{sx}{y:.1f}", (sx * (XW - .06), y, .95), (0, 0, 0), .045, 2.35, BAMBU, r, S, verts=14)
B("DindingBlk", (0, Y1 - .05, .62), (2 * XW - .1, .05, 1.15), BILIK)
B("DindingKiri", (-XW + .06, 1.0, .42), (.05, 1.95, .75), BILIK)
for sg in (-1, 1):
    B(f"Atap{sg}", (0, .94 + sg * .72, 2.28), (2.9, 1.66, .07), GENTENG, rot=(R(-sg * 24), 0, 0))
B("Bubungan", (0, .94, 2.62), (2.95, .14, .10), KAYU)
B("Plang", (0, Y0 - .02, 1.78), (1.55, .05, .34), BIRU)
C.text_obj("PK_TeksPlang", "POSKO KKN", (0, Y0 - .05, 1.78), (R(90), 0, 0), .22, PUTIH, S, r, .006)
B("PlangSisi", (XW + .02, .75, 1.72), (.05, 1.25, .32), BIRU)
C.text_obj("PK_TeksSisi", "POSKO KKN", (XW + .05, .75, 1.72), (R(90), 0, R(90)), .19, PUTIH, S, r, .006)


def anyam(nt, b):
    ck = tex(nt, "ShaderNodeTexChecker", 14)
    ck.inputs[1].default_value, ck.inputs[2].default_value = (.62, .42, .16, 1), (.45, .10, .07, 1)
    nt.links.new(ck.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .85


B("Tikar", (0, .86, .006), (1.0, 1.98, .012), pmat("PK_Tikar", anyam), bevel=0)
C.cylinder("PK_Gelas", (.72, .45, .06), (0, 0, 0), .042, .11, clay("PK_Kopi", (.12, .05, .02), .3, 0), r, S, verts=20)
C.cylinder("PK_Piring", (.72, .45, .008), (0, 0, 0), .085, .012, PUTIH, r, S, verts=28)
C.cylinder("PK_Galon", (-.78, 1.62, .20), (0, 0, 0), .15, .40, C.make_glossy_mat("PK_Galon", (.25, .55, .85), .15), r, S, verts=28)
C.sphere("PK_Bantal", (0, .02, .035), (.24, .17, .045), PUTIH, r, S, 1)

P = newcol("PROP_PapanLarangan")
q = C.empty("PAPAN_Root", (0, 0, 0), None, P)       # muka papan menghadap +Y
B = lambda n, l, s, m, **k: C.box(f"PL_{n}", l, s, m, P, q, **k)  # noqa: E731
for sx in (-1, 1):
    B(f"Tiang{sx}", (sx * .78, 0, 1.0), (.09, .09, 2.1), KAYU)
B("Papan", (0, 0, 1.38), (1.5, .05, 1.12), KAYU2)
for sg in (-1, 1):
    B(f"Atap{sg}", (0, sg * .13, 2.10), (1.9, .34, .05), GENTENG, rot=(R(-sg * 30), 0, 0))
T = lambda n, s, x, z, h, m: C.text_obj(f"PL_T{n}", s, (x, .043, z), (R(90), 0, R(180)), h, m, P, q, .0015)  # noqa: E731
B("Kepala", (0, .03, 1.84), (1.42, .02, .16), HIJAU)
T("Kepala", "TATA TERTIB DESA ANU", 0, 1.84, .098, PUTIH)
# kertas kecil di kanan-kiri; +x = kiri layar
for i, (x, z, rz, tk) in enumerate([(.55, 1.56, 3, "DILARANG\nNGUTANG"), (.55, 1.22, -4, "DILARANG\nBERSIUL"), (-.55, 1.56, -3, "DILARANG\nMALING\nJEMURAN"), (-.55, 1.22, 5, "DILARANG\nPACARAN\nDI SAWAH")]):
    B(f"Kertas{i}", (x, .032, z), (.31, .008, .28), PUTIH, rot=(0, R(rz), 0), bevel=0)
    t = T(f"K{i}", tk, x, z, .058, HITAM)
    t.rotation_euler = (R(90), R(-rz), R(180))
B("Utama", (0, .032, 1.37), (.72, .010, .74), PUTIH, bevel=0)
T("Utama1", "NO. 1", 0, 1.675, .10, MERAH)
T("Utama2", "PANTANGAN MUTLAK:", 0, 1.595, .062, HITAM)
# sarung jemuran persis menutupi bunyi pantangannya
C.cylinder("PL_Tali", (0, .13, 1.500), (0, R(90), 0), .007, 2.3, PUTIH, q, P, bevel=0, verts=8)


def kotak(nt, b):
    sep, tc = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    s = []
    for k, f in ((0, 7), (1, 6)):
        m = nt.nodes.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.inputs[1].default_value = f
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
        g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .62
        nt.links.new(sep.outputs[k], m.inputs[0]); nt.links.new(m.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], g.inputs[0])
        s.append(g.outputs[0])
    ad = nt.nodes.new("ShaderNodeMath")
    nt.links.new(s[0], ad.inputs[0]); nt.links.new(s[1], ad.inputs[1])
    dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "MULTIPLY"; dv.inputs[1].default_value = .5
    nt.links.new(ad.outputs[0], dv.inputs[0])
    nt.links.new(ramp(nt, dv.outputs[0], [(.0, (.42, .035, .045)), (.5, (.10, .03, .12)), (1., (.80, .62, .30))]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .9


W_, H_, nx, nz = .80, .58, 40, 26
vs = [(W_ * (i / nx - .5), .13 + .022 * math.sin(i * .62) * (.25 + .75 * j / nz), 1.505 - H_ * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]
o = mesh("PL_Sarung", vs, fs, pmat("PL_KainSarung", kotak), P, q, smooth=True)
uv = o.data.uv_layers.new(name="UV")
for l in o.data.loops:
    k = l.vertex_index
    uv.data[l.index].uv = ((k % (nx + 1)) / nx, (k // (nx + 1)) / nz)
o.shape_key_add(name="Basis")                       # tertiup angin: bagian bawah melambai, tidak pernah membuka tulisannya
sk = o.shape_key_add(name="Angin")
for k, v in enumerate(o.data.vertices):
    j = (k // (nx + 1)) / nz
    sk.data[k].co = V(v.co) + V((.05 * j * j, .10 * j * j + .02 * math.sin(k % (nx + 1) * .4) * j, .012 * j * j))
save(ASET / "PROP_Posko.blend")
