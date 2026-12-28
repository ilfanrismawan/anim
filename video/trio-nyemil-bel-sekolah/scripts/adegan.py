"""Penyusun adegan trio: memakai scene_nisan (kamera, cahaya, pose) dan anim_lib (lapisan animasi), dengan shot_plan.json video ini.
Koordinat: trio menghadap -Y, X+ = kanan layar. Root rig J = JULEK/ASEP (sendi empty), ABEL (rig tulang)."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, r"D:\Anim\video\jule-nyemil-batu-nisan\scripts")
import scene_nisan as SN  # noqa: E402
from scene_nisan import CC, O, R, T, lampu, langit, orang, segar, taruh, wajah  # noqa: E402,F401
import anim_lib as AL  # noqa: E402
from anim_lib import G, GTR, HIT, J, K, RIAK, SIN, bakar, ex, getar, kam, kedip, lirik, orang_, prop, remah, tempel, tl  # noqa: E402,F401
sys.path.insert(0, str(HERE))
import kepsek_api as KA  # noqa: E402
SN.PLAN = {s["id"]: s for s in json.loads((ROOT / "shot_plan.json").read_text(encoding="utf8"))["shots"]}
SEKOLAH = Path(r"D:\Anim\Assets\kesurupan-massal-sekolah\assets")
SN.BOLEH = SN.BOLEH + ("SET_", "CAM_")
L1, L2 = .22, .24


def panjang(sid):
    p = SN.PLAN[sid]
    return p["end_frame"] - p["start_frame"] + 1


# ---------- tangan rig sendi: IK ke titik dunia
def _ik(P, s, tgt, pole):
    sh = O(f"{P}_Shoulder_{s}")
    ind = sh.parent
    segar()
    M = ind.matrix_world.inverted()
    d = M @ V(tgt) - sh.location
    n = min(d.length, L1 + L2 - .004)
    d.normalize()
    p = V(pole)
    p = (p - d * p.dot(d)).normalized()
    ca = (L1 * L1 + n * n - L2 * L2) / (2 * L1 * n)
    el = d * (L1 * ca) + p * (L1 * math.sqrt(max(0, 1 - ca * ca)))
    q = V((0, 0, -1)).rotation_difference(el)
    return q.to_euler(), (q.inverted() @ V((0, 0, -1)).rotation_difference(d * n - el)).to_euler()


def tangan(P, s, *k, pole=None):
    """tangan("JULEK", "R", (1, titik), (40, titik2)): telapak menuju titik dunia pada frame itu."""
    pole = pole or ((1 if s == "L" else -1), .5, -.7)
    E = [(f, *_ik(P, s, t, pole)) for f, t in k]
    for i, nm in ((1, "Shoulder"), (2, "Elbow")):
        o = O(f"{P}_{nm}_{s}")
        e0 = E[0][i].copy()
        o.rotation_euler = e0
        seri = [(E[0][0], (0, 0, 0))]
        lama = e0
        for q in E[1:]:
            e = q[i].copy()
            e.make_compatible(lama)
            seri.append((q[0], tuple(math.degrees(e[a] - e0[a]) for a in range(3))))
            lama = e
        if len(seri) > 1:
            G(o, **{"r" + "xyz"[a]: K(*[(f, v[a]) for f, v in seri]) for a in range(3)})
    segar()


def pose(P, nama, loc, rz=0., expr="neutral"):
    B = SN.N._bc()
    B.apply_pose(P, nama)
    B.set_expression(P, expr)
    taruh(f"{P}_Root", loc, (0, 0, rz))


def napas(P, ph=0.):
    J("Spine", P, x=SIN(.9, 170, ph=ph))
    J("Head", P, y=SIN(1.2, 230, ph=ph + .2), z=SIN(1.2, 310, ph=ph))


def kunyah(P, a, b, per=20, amp=3.2):
    J("Head", P, x=SIN(amp, per, a, b))


# ---------- Abel
def titik_abel(p):
    """Titik kepala Abel (koordinat pose istirahat, akar di lantai) -> dunia."""
    r = O("ABEL_Rig")
    segar()
    b = r.data.bones["head"]
    return r.matrix_world @ r.pose.bones["head"].matrix @ b.matrix_local.inverted() @ V(p)


def ganti_tangan(**t):
    """Arah lengan Abel supaya pergelangan di titik dunia: ganti_tangan(L=((x,y,z), pole)). Panggil saat badan sudah berpose."""
    r = O("ABEL_Rig")
    segar()
    d = {}
    for s, (tgt, pole) in t.items():
        h = r.pose.bones["upperarm." + s].head
        v = r.matrix_world.inverted() @ V(tgt) - h
        a, b = r.data.bones["upperarm." + s].length, r.data.bones["forearm." + s].length
        n = min(v.length, a + b - .004)
        v.normalize()
        p = V(pole)
        p = (p - v * p.dot(v)).normalized()
        ca = (a * a + n * n - b * b) / (2 * a * n)
        el = v * (a * ca) + p * (a * math.sqrt(max(0, 1 - ca * ca)))
        d["upperarm_" + s], d["forearm_" + s] = tuple(el), tuple(v * n - el)
        d["hand_" + s] = tuple(v * n - el)
    return d


def gehu(loc, rz=0.):
    """Lepas gehu dari tangan Abel dan dudukkan di meja; loc = titik di telapak kakinya."""
    g = O("GEHU_Root")
    segar()
    sk = g.matrix_world.to_scale()[0]
    g.parent = None
    g.matrix_world = Matrix.Translation(V(loc)) @ Matrix.Rotation(R(rz), 4, "Z") @ Matrix.Scale(sk, 4)
    segar()
    kaki = min((o.matrix_world @ V(c)).z for o in bpy.data.objects if o.name.startswith("ABEL_Sandal") for c in o.bound_box)
    g.location.z += loc[2] - kaki
    segar()


def air_mata(n=130):
    """Dua tetes air mata yang meluncur berulang di pipi Abel."""
    m = bpy.data.materials.new("AirMata")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Alpha"].default_value = (.55, .82, 1, 1), .05, .75
    for i, x in enumerate((-.058, .058)):
        for j in range(2):
            a, z = titik_abel((x, -.158, 1.505)), titik_abel((x * 1.15, -.172, 1.40))
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=a, segments=16, ring_count=10)
            o = bpy.context.object
            o.name, o.scale = f"AirMata{i}{j}", (.0105, .0085, .017)
            o.data.materials.append(m)
            u = lambda t, q=i * .23 + j * .5: (t / 46 + q) % 1  # noqa: E731
            G(o, **{"l" + "xyz"[k]: (lambda t, d=(z - a)[k], u=u: d * u(t)) for k in range(3)})
            G(o, s=lambda t, u=u: max(.01, min(1, u(t) * 6, (1 - u(t)) * 8)))


# ---------- tempat
def muat_trio(bel=True):
    KA.load(KA.TOKOH, "CHR_jule_kerudung", "CHR_asep")
    KA.load(KA.ABEL, "CHR_Abel")
    if bel:
        KA.load(KA.BEL, "PROP_BelSekolah", "PROP_BautBel", "PROP_BelSerpihan")
        for i, r in enumerate(("BEL_Root", "BAUT_Root", "SERPIHAN_Root")):
            O(r).location = (0, 0, -5 - i)
    segar()


def kelas(meja_y=-.50):
    """Kelas diputar supaya trio di titik nol menghadap papan (-Y). Baris 1-2 tengah dikosongkan, satu meja lebar dan tiga kursi dipasang."""
    KA.load(SEKOLAH / "SET_classroom_smp.blend", "SET_classroom_smp")
    r = O("SET_Classroom_Root")
    r.rotation_euler, r.location = (0, 0, math.pi), (0, .54, 0)
    for o in list(bpy.data.collections["SET_Furniture"].objects) + list(bpy.data.collections["SET_Decor"].objects):
        if any(f"_r{i}_c{j}" in o.name for i in (1, 2) for j in (2, 3)):
            o.hide_render = o.hide_viewport = True
    def pakai(n, x, y, sx=1.):
        o = O(n)
        o.hide_render = o.hide_viewport = False
        o.location, o.scale = (-x, .54 - y, o.location.z), (sx, 1, 1)
    pakai("SET_Desk_r2_c2", 0, meja_y, 1.3)
    for n, x in (("SET_Chair_r2_c2_L", -.47), ("SET_Chair_r2_c2_R", 0), ("SET_Chair_r2_c3_L", .47)):
        pakai(n, x, .02)
    segar()


def titik_layar(u, v, jarak):
    """Titik dunia yang tampak di (u, v) layar pada kedalaman `jarak` dari kamera aktif."""
    c = bpy.context.scene.camera
    segar()
    a, b, d, e, z = CC._frame_box(c, bpy.context.scene)
    p = V((a + u * (b - a), d + v * (e - d), z)) * (jarak / -z)
    return c.matrix_world @ p


def bahan_bel():
    return bpy.data.materials["Bel_IsiKerupuk"]
