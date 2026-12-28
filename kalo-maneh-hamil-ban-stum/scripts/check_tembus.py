"""Deteksi mesh tembus (antar tokoh/prop, dan tokoh/prop vs lingkungan) di scene blocking.

blender -b scenes/blocking/Sxx_blocking.blend -P scripts/check_tembus.py -- [langkah_frame]
Tiap objek mesh dikelompokkan ke koleksi aset yang dimuat (CHR_MieAyam, PROP_BanStum, ...). Koleksi ENV_/SET_/BG_ = lingkungan (ENV).
Lantai/tanah/jalan diabaikan (kaki & roda memang menempel). Cetak: TEMBUS <frame> <grupA> <grupB> <objekA> <objekB>."""
import sys
import bpy
from mathutils.bvhtree import BVHTree

STEP = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else 12
ROOTS = ("MIE_Root", "BANSTUM_Root", "DAJJAL_Root", "KUNTI_Root", "SUNDEL_Root", "ABEL_Root", "GEHU_Root", "GBK_Root",
         "KKJ_Pos", "DOOM_Pos", "UBAH_Pos", "LOMBA_Tempat", "PROPS_Root", "PROPSV3_Root")
SKIP = ("lantai", "floor", "ground", "tanah", "jalan", "rumput", "aspal", "karpet", "rug", "lapangan", "trotoar", "paving",
        "kanvas", "grass", "konfeti", "fx_", "asap", "uap", "getar", "puff", "langit", "sky", "tears", "kumis")
S = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()


TOP = {}                                      # objek -> koleksi aset tingkat atas di bawah SHOT_xx


def walk(c, top):
    for o in c.objects:
        TOP.setdefault(o.name, top)
    for ch in c.children:
        walk(ch, top)


for shot in S.collection.children:
    for top in shot.children:
        walk(top, top.name)


def group(o):
    g = TOP.get(o.name, "ENV")
    return "ENV" if g.split(".")[0].startswith(("ENV_", "SET_", "BG_")) else g


objs = [o for o in S.objects if o.type == "MESH" and not any(k in o.name.lower() for k in SKIP)]
G = {o.name: group(o) for o in objs}
found = {}
for f in range(S.frame_start, S.frame_end + 1, STEP):
    S.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    trees = []
    for o in objs:
        if o.hide_render or o.hide_get():
            continue
        e = o.evaluated_get(dg)
        if max(e.matrix_world.to_scale()) < .02:
            continue
        me = e.to_mesh()
        if not me.polygons:
            e.to_mesh_clear()
            continue
        mw = e.matrix_world
        vs = [mw @ v.co for v in me.vertices]
        t = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons])
        lo = [min(v[i] for v in vs) for i in range(3)]
        hi = [max(v[i] for v in vs) for i in range(3)]
        trees.append((o.name, G[o.name], t, lo, hi))
        e.to_mesh_clear()
    for i in range(len(trees)):
        a = trees[i]
        for j in range(i + 1, len(trees)):
            b = trees[j]
            if a[1] == b[1] or (a[1] == "ENV" and b[1] == "ENV"):
                continue
            if any(a[4][k] < b[3][k] or b[4][k] < a[3][k] for k in range(3)):
                continue
            if a[2].overlap(b[2]):
                key = tuple(sorted((a[1], b[1])))
                found.setdefault(key, []).append((f, a[0], b[0]))
for (ga, gb), hits in sorted(found.items()):
    fr = sorted({h[0] for h in hits})
    na = sorted({n for h in hits for n in h[1:] if G[n] == ga})[:8]
    nb = sorted({n for h in hits for n in h[1:] if G[n] == gb})[:8]
    print(f"TEMBUS {S.name} {ga} x {gb} frame {fr[0]}-{fr[-1]} ({len(fr)}x) :: {', '.join(na)} || {', '.join(nb)}")
print(f"CEK {S.name} selesai, {len(found)} pasangan")
