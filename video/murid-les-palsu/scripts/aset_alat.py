"""Alat bersama aset murid-les-palsu. Meminjam pembuat aset Assets/kasus-gelap/scripts (kg.py) apa adanya; keluaran ke Assets/murid-les-palsu/assets."""
import math, pathlib, random, sys
import bpy
from mathutils import Vector
AKAR = pathlib.Path(__file__).resolve().parents[3]; KGS = AKAR / "Assets/kasus-gelap/scripts"; OUT = AKAR / "Assets/murid-les-palsu/assets"
sys.path.insert(0, str(KGS))
import kg as K, kasus_a as KA  # noqa: E402,E401
from kg import *  # noqa: E402,F401,F403


class _UI:
    """Gambar proyek ini dulu, lalu gambar library kasus gelap."""
    def __truediv__(s, n): p = OUT / "tex/ui" / n; return p if p.exists() else KGS.parent / "tex/ui" / n


P.UI = _UI(); C.ASSETS_DIR = OUT; BC.POSES.update(KA.POSE)
BC.POSES.update({
    "setir": {"Pelvis_z": .47, "Leg_L": (R(-82), 0, R(4)), "Knee_L": (R(58), 0, 0), "Leg_R": (R(-82), 0, R(-4)), "Knee_R": (R(58), 0, 0), "Shoulder_L": (R(-62), 0, R(-6)), "Elbow_L": (R(-26), 0, 0), "Shoulder_R": (R(-62), 0, R(6)), "Elbow_R": (R(-26), 0, 0)},
    "angkat": {"Spine": (R(14), 0, 0), "Head": (R(8), 0, 0), "Shoulder_L": (R(-62), 0, R(-10)), "Elbow_L": (R(-22), 0, 0), "Shoulder_R": (R(-62), 0, R(10)), "Elbow_R": (R(-22), 0, 0)}})


def fx(nama, on=True, awalan=""):
    """Nyalakan/matikan bagian pilihan aset (objek dengan ['fx'] == nama). Tokoh memakai BC.set_fx."""
    n = 0
    for o in bpy.data.objects:
        if o.get("fx") == nama and o.name.startswith(awalan): o.hide_render = o.hide_viewport = not on; n += 1
    assert n, f"fx {nama} tidak ada"


def tandai(obs, nama, on=True):
    for o in obs: o["fx"] = nama; o.hide_render = o.hide_viewport = not on


def ganti_gambar(mat, gambar):
    """Ganti gambar layar/kertas: ganti_gambar('IMG_HPLes_Layar', 'chat_4')."""
    bpy.data.materials[mat].node_tree.nodes["IMAGE"].image = bpy.data.images.load(str(P.UI / f"{gambar}.png"), check_existing=True)


def potong(c, r, n, pts, m, t=.006, y=0):
    """Potongan kertas tebal t dari garis luar (x, z)."""
    k = len(pts); vs = [(x, y - t / 2, z) for x, z in pts] + [(x, y + t / 2, z) for x, z in pts]
    return C.mesh(n, vs, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], m, c, r)


def bulat(x, z, rx, rz=None, k=40): rz = rz or rx; return [(x + rx * math.cos(i * math.tau / k), z + rz * math.sin(i * math.tau / k)) for i in range(k)]


def terapkan(o):
    """Bakukan modifier jadi mesh."""
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o


def lubangi(o, kotak):
    """Kurangi badan dengan daftar kotak (pusat, ukuran) di ruang lokal o."""
    for i, (l, s) in enumerate(kotak):
        q = C.box(f"_pot{i}", l, s, None, o.users_collection[0], o.parent, 0); b = o.modifiers.new(f"L{i}", "BOOLEAN"); b.operation, b.solver, b.object = "DIFFERENCE", "EXACT", q
    terapkan(o); [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.name.startswith("_pot")]
