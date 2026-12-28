"""Aset ending naskah final:
PROP_Kaki.blend     : sepasang kaki Jule / Asep / Abel yang tertinggal (potongan tertutup rapi seperti mainan, tanpa gore)
SET_DesaMini.blend  : seluruh Desa Anu di atas bongkahan tanah (akar DM_Root, skala asli; dikecilkan di shot)
blender -b --factory-startup --python-exit-code 1 -P build_props_ending.py"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_lib import *  # noqa: E402,F403
import bmesh

# ================================================================= kaki
C.clear_scene()
C._MAT_CACHE.clear()
cast(JULE=((0, 0, 0), 0), ASEP=((2, 0, 0), 0), ABEL=((4, 0, 0), 0))
for p in ("JULE", "ASEP"):
    clay_pose(p, "idle")
upd()
dg = bpy.context.evaluated_depsgraph_get()
CUT = dict(JULE=.47, ASEP=.60, ABEL=.60)
baru = []
for P, zc in CUT.items():
    x0 = O[f"{P}_Root"].location.x
    if P == "ABEL":
        src = [o for o in O["ABEL_Root"].children_recursive if o.type == "MESH" and not o.hide_render]
    else:
        src = [o for o in O if o.type == "MESH" and any(o.name.startswith(f"{P}_{k}_") for k in ("Thigh", "KneeCap", "Shin", "Shoe", "Sole"))]
    col = newcol(f"PROP_Kaki_{P}")
    r = C.empty(f"KAKI_{P}", (0, 0, 0), None, col, .1)
    for s, sg in (("L", 1), ("R", -1)):
        bm, mats = bmesh.new(), []
        for o in src:
            if P != "ABEL" and not o.name.endswith("_" + s):
                continue
            ev = o.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(ev)
            me.transform(o.matrix_world)
            base = len(mats)
            ms = list(me.materials) or [None]
            mats += ms
            for f in me.polygons:
                f.material_index += base
            bm.from_mesh(me)
        buang = []
        for f in bm.faces:
            c = f.calc_center_median()
            if c.z > zc + .06 or (P == "ABEL" and ((c.x - x0) * sg < .004 or abs(c.x - x0) > .24)):
                buang.append(f)
        bmesh.ops.delete(bm, geom=buang, context="FACES")
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc), plane_no=(0, 0, 1), clear_outer=True)
        tepi = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid]
        bmesh.ops.triangle_fill(bm, edges=tepi, use_beauty=True, use_dissolve=False)
        pts = [v.co for e in tepi if e.is_valid for v in e.verts]
        cx, cy = sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts)
        rad = max((V((p.x - cx, p.y - cy, 0))).length for p in pts)
        me = bpy.data.meshes.new(f"KAKI_{P}_{s}")
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        me.transform(Matrix.Translation((-x0, 0, 0)))
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        o = O.new(f"KAKI_{P}_{s}", me)
        col.objects.link(o)
        o.parent = r
        # tutup mainan: cakram empuk senada
        warna = dict(JULE=(.93, .72, .60), ASEP=(.12, .13, .17), ABEL=(.16, .19, .10))[P]
        C.sphere(f"KAKI_{P}_{s}_Tutup", (cx - x0, cy, zc), (rad * 1.04, rad * 1.04, .022), clay(f"KakiTutup_{P}", warna, .7, .05), r, col, 1)
        print("KAKI", P, s, "faces", len(me.polygons), "rad", round(rad, 3), "x", round(cx - x0, 3))
    baru.append(col)
bpy.data.libraries.write(str(ASET / "PROP_Kaki.blend"), set(baru), compress=True)

# ================================================================= desa mini
C.clear_scene()
C._MAT_CACHE.clear()
append(ASET / "SET_DesaAnu.blend", ["SET_DesaAnu"])
col = newcol("SET_DesaMini")
upd()
for nm, p in dict(DA_Rumah0=(-3.9, 4.2), DA_Rumah1=(3.9, 2.0), DA_Rumah2=(-3.7, -2.6)).items():
    O[nm].location.x, O[nm].location.y = p
for i, dx, dy in ((6, 2.4, -15.5), (7, -1.6, -15.5)):      # pohon belakang dipindah ke tepi desa
    for o in O:
        if o.name == f"DA_Batang{i}" or o.name.startswith(f"DA_Tajuk{i}_"):
            o.location += V((dx, dy, 0))
upd()
batang = {o.name[9:]: o.name[9:] in ("6", "7") for o in O if o.name.startswith("DA_Batang")}
r = C.empty("DM_Root", (0, 0, 0), None, col, .5)
for o in O:
    if o is r or not o.name.startswith("DA_"):
        continue
    n = o.name
    if n.startswith("DA_Pgr"):
        ok = False
    elif n.startswith("DA_Batang"):
        ok = batang[n[9:]]
    elif n.startswith("DA_Tajuk"):
        ok = batang[n[8:].split("_")[0]]
    elif n.startswith(("DA_Bukit", "DA_Tanah")) or o.type == "LIGHT":
        ok = False
    elif n.startswith(("DA_PisDaun",)):
        ok = int(n[10:]) < 4
    elif n.startswith("DA_PisBtg"):
        ok = int(n[9:]) < 4
    elif o.parent:
        p = o
        while p.parent:
            p = p.parent
        ok = p.location.y > -4
    else:
        ok = abs(o.location.x) < 7 and o.location.y > -4 and o.type in ("MESH", "FONT", "EMPTY")
    if not ok:
        bpy.data.objects.remove(o)
        continue
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    if o.parent is None:
        o.parent = r
# bongkahan tanah: tepi bergerigi, bawah meruncing
vs, fs, n = [(0, 1.8, .02)], [], 96
prof = [(.35, .02), (.7, .02), (1, .0), (1.03, -.35), (.95, -.9), (.74, -1.5), (.42, -2.0), (.14, -2.3)]
for k, (q, z) in enumerate(prof):
    for i in range(n):
        a = i / n * math.tau
        w = 1 + (.07 * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, k * .35))) if k > 1 else 0)
        zz = z + (.28 * noise.noise(V((math.cos(a) * 5, math.sin(a) * 5, k * .8))) if k > 2 else 0)
        vs.append((math.cos(a) * 6.0 * q * w, 1.8 + math.sin(a) * 8.4 * q * w, zz))
fs += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
for k in range(len(prof) - 1):
    for i in range(n):
        a, b = 1 + k * n + i, 1 + k * n + (i + 1) % n
        fs.append((a, a + n, b + n, b))
fs.append(tuple(1 + (len(prof) - 1) * n + i for i in range(n)))
TAN = clay("DM_TanahSisi", (.20, .11, .055), .95, 0, .05)
RUM = clay("DM_Rumput", (.09, .20, .05), .9, 0, .03)
JAL = clay("DM_Jalan", (.40, .27, .16), .95, 0, .03)
o = mesh("DM_Bongkah", vs, fs, RUM, col, r, smooth=True)
o.data.materials.append(TAN)
for p in o.data.polygons:
    p.material_index = 0 if p.center.z > -.12 else 1
C.box("DM_JalanAtas", (0, 2.2, .03), (3.6, 15.4, .06), JAL, col, r, bevel=.03)
rn = random.Random(4) if "random" in globals() else __import__("random").Random(4)
for i in range(16):                               # akar menggantung
    a = rn.uniform(0, math.tau)
    x, y = math.cos(a) * 5.2, 1.8 + math.sin(a) * 7.4
    C.capsule(f"DM_Akar{i}", (x, y, -1.5 - rn.random() * .4), (R(rn.uniform(-18, 18)), R(rn.uniform(-18, 18)), 0), .07, 1.3, bpy.data.materials["DA_Kayu"] if "DA_Kayu" in bpy.data.materials else TAN, r, col, 1, 10)
bpy.data.libraries.write(str(ASET / "SET_DesaMini.blend"), {col}, compress=True)
print("MINI objek", len(col.objects))

