"""Rangkai scene True One-Shot 3.285 frame @60 fps -> scenes/ONESHOT.blend

blender -b --factory-startup -P scripts/build_oneshot.py

Gerak tiap tokoh diambil langsung dari fungsi uji gerak (render_char_motion_test.py), lalu waktunya digeser ke VO.
Satu kamera (CAM_OneShot), jalurnya dihitung per frame. Aset hanya disembunyikan saat di luar frame atau layar gelap."""
import ast
import bisect
import math
from pathlib import Path
import bpy
from mathutils import Matrix, Quaternion, Vector as V

P = Path(__file__).resolve().parents[1]
FPS, N = 60, 3285
TAU = 2 * math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
SC.name = "ONESHOT"
ASET = {"SUNDEL": ("sundel_baddie/CHR_Sundel_Baddie.blend", "CHR_Sundel_Baddie"), "MIE": ("mie_ayam_tokoh/CHR_MieAyam.blend", "CHR_MieAyam"), "WOWO": ("pak_wowo/CHR_PakWowo.blend", "CHR_PakWowo"),
        "PNS": ("pns_streamer/CHR_PNS_Streamer.blend", "CHR_PNS_Streamer"), "KIPAS": ("kipas/CHR_Kipas.blend", "CHR_Kipas"), "RISOL": ("risoles/CHR_Risoles.blend", "CHR_Risoles"),
        "RAMEN": ("ramen/CHR_Ramen.blend", "CHR_Ramen"), "GULING": ("guling/CHR_Guling.blend", "CHR_Guling"), "BADAI": ("badai/CHR_Badai.blend", "CHR_Badai"), "PANGGUNG": ("set_oneshot/SET_OneShot.blend", "SET_OneShot"),
        "ENVIRON": ("env_oneshot/ENV_OneShot.blend", "ENV_OneShot")}
OB = bpy.data.objects
ACT, OBJ, DEF = {}, {}, {}


def kurva(act):
    return [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]


for a, (f, c) in ASET.items():
    with bpy.data.libraries.load(str(P / "assets" / f), link=False) as (x, y):
        y.collections = [c]
        nama = [n for n in x.actions if n.startswith("POSE_")]
        y.actions = list(nama)
    SC.collection.children.link(y.collections[0])
    OBJ[a] = list(y.collections[0].all_objects)
    for n, act in zip(nama, y.actions):     # nama pose bisa kembar antar aset, jadi disimpan per aset
        q = {}
        for fc in kurva(act):
            b, at = fc.data_path.split('"')[1], fc.data_path.rsplit(".", 1)[1]
            q.setdefault((b, at), [0] * (4 if "quat" in at else 3))[fc.array_index] = fc.evaluate(1)
        ACT[a, n] = q
    R = OB[a + "_Root"]
    DEF[a] = {k: R[k] for k in R.keys() if isinstance(R[k], float)}
    if a + "_Rig" in OB:
        OB[a + "_Rig"].animation_data.action = None
bpy.context.view_layer.update()


def campur(baru, dasar, atas, bagian):
    """Pose gabungan: badan dari `dasar`, tulang yang namanya diawali `bagian` dari `atas`."""
    q = dict(ACT["MIE", dasar])
    q.update({k: v for k, v in ACT["MIE", atas].items() if k[0].startswith(bagian)})
    ACT["MIE", baru] = q


LENGAN = ("upperarm", "upper_arm", "arm", "forearm", "hand", "f1", "f2", "f3", "f4", "thumb", "t1", "t2", "shoulder", "clavicle", "head", "neck")
campur("DUDUK_NETRAL", "POSE_Duduk_LihatTangan", "POSE_Netral", LENGAN)
campur("DUDUK_PANIK", "POSE_Duduk_LihatTangan", "POSE_Panik", LENGAN)

# ================================================================ perekam: menjalankan fungsi uji gerak dengan waktu VO
KEYS, POSE, TAHAN, ROOTM, HIDE = {}, {}, {}, {}, {}      # (aset, prop) -> {beat: [(frame, nilai)]}
BEAT = None
WARP = lambda t: t


def garis(pts):
    """Pemetaan waktu garis patah: detik uji -> detik VO."""
    def f(t):
        i = min(max(1, bisect.bisect_right([p[0] for p in pts], t)), len(pts) - 1)
        (a, b), (c, d) = pts[i - 1], pts[i]
        return b + (t - a) * (d - b) / (c - a)
    return f


def aset(o):
    return o.name.split("_")[0]


def key(R, prop, *kv):
    KEYS.setdefault((aset(R), prop), {})[BEAT] = [(WARP(t) * FPS + 1, float(v)) for t, v in kv]


def poses(rig, *kv):
    POSE.setdefault(aset(rig), {})[BEAT] = [(WARP(t) * FPS + 1, n) for t, n in kv]


class Kam:
    """Pengganti kamera di fungsi uji: mencatat titik saja."""
    parent = None

    def __init__(s):
        s.k = []

    def keyframe_insert(s, path, frame=0):
        if path == "location":
            s.k.append((s.t, V(s.l), V(s.g)))


class Kosong:
    pass


src = ast.parse((P / "scripts/render_char_motion_test.py").read_text(encoding="utf-8"))
FUNGSI = {n.name: n for n in src.body if isinstance(n, ast.FunctionDef)}


def jalankan(nama, beat, warp, waktu, aset_):
    """Rekam satu fungsi uji gerak sebagai satu beat. waktu = (mulai, selesai) detik VO."""
    global BEAT, WARP
    BEAT, WARP = beat, warp
    k = Kam()
    scn, cam = Kosong(), Kosong()
    scn.camera, scn.objects, cam.lens = k, [], 46

    def look(c, loc, tg):
        c.l, c.g = loc, tg

    def fr(t):
        k.t = t
        return t
    ns = dict(bpy=bpy, math=math, V=V, S=scn, cam=cam, piv=Kosong(), key=key, poses=poses, look=look, fr=fr)
    exec(compile(ast.Module([FUNGSI[nama]], []), nama, "exec"), ns)
    ns[nama]()
    for a in aset_:
        rekam_root(a, beat, waktu)
    return k.k, cam.lens


def rekam_root(a, beat, waktu):
    """Catat posisi root, property tetap, dan objek yang disembunyikan; lalu kembalikan ke semula."""
    R = OB[a + "_Root"]
    TAHAN.setdefault(a, {})[beat] = waktu
    ROOTM[a, beat] = Matrix.LocRotScale(R.location, R.rotation_euler, R.scale)
    for k, v in DEF[a].items():
        if R[k] != v:
            KEYS.setdefault((a, k), {}).setdefault(beat, [(waktu[0] * FPS + 1, R[k])])
            R[k] = v
    HIDE[a, beat] = {o.name for o in OBJ[a] if o.hide_render}
    for o in OBJ[a]:
        o.hide_render = False
    R.location, R.rotation_euler, R.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)


def mulai(beat, waktu, aset_):
    global BEAT, WARP
    BEAT, WARP = beat, lambda t: t
    for a in aset_:
        rekam_root(a, beat, waktu)


def ganti(a, prop, *kv):
    """Timpa kunci satu property di beat aktif (detik VO)."""
    KEYS.setdefault((a, prop), {})[BEAT] = [(t * FPS + 1, float(v)) for t, v in kv]


# ================================================================ kamera: titik dunia -> jalur halus per frame
CAM = []                                    # (detik, lokasi, sasaran, atas, lensa)


def K(t, loc, tgt, lens, T=None, up=(0, 0, 1)):
    T = T or Matrix()
    CAM.append((t, T @ V(loc), T @ V(tgt), (T.to_3x3() @ V(up)).normalized(), lens))


def dari(kam, warp, T, lens, a=-1, b=99, up=None):
    for t, l, g in kam:
        if a <= t <= b:
            K(warp(t), l, g, lens, T, up(t) if up else (0, 0, 1))


def sambung(loc_l, dir_l, loc_w, dir_w):
    """Transform stasiun supaya titik kamera lokal jatuh tepat di titik dunia, arah mendatarnya sama."""
    a = math.atan2(dir_w[1], dir_w[0]) - math.atan2(dir_l[1], dir_l[0])
    R = Matrix.Rotation(a, 4, "Z")
    return Matrix.Translation(V(loc_w) - R @ V(loc_l)) @ R


# ================================================================ STASIUN 1-3: kamar, gang, Sundel (satu ruang nyata)
I4 = Matrix()
MIE, RIGM = OB["MIE_Root"], OB["MIE_Rig"]


def pasang(rig, q):
    for (b, at), v in q.items():
        if b in rig.pose.bones:
            setattr(rig.pose.bones[b], at, v)
    bpy.context.view_layer.update()


def kepala(pose):
    pasang(RIGM, ACT["MIE", pose])
    return RIGM.matrix_world @ RIGM.pose.bones["head"].matrix


H0, HD = kepala("POSE_Netral"), kepala("DUDUK_NETRAL")
pasang(RIGM, {k: ([1, 0, 0, 0] if "quat" in k[1] else [0, 0, 0]) for k in ACT["MIE", "POSE_Netral"]})
MAKRO = (V((-.055, -.335, 1.515)), V((-.015, -.12, 1.375)))     # diukur pada POSE_Netral; dipakai frame 1 dan frame terakhir
TD = HD @ H0.inverted()

mulai("kamar", (0, 8.6), ["MIE"])
WARP = lambda t: t
poses(RIGM, (0, "DUDUK_NETRAL"), (2.35, "DUDUK_NETRAL"), (2.85, "POSE_Duduk_LihatTangan"), (3.3, "POSE_Duduk_LihatTangan"), (3.6, "DUDUK_PANIK"), (4.6, "DUDUK_PANIK"), (5.2, "DUDUK_NETRAL"), (8.6, "DUDUK_NETRAL"))
for p, kv in dict(blink=((0, 1), (1.9, 1), (2.15, .45), (2.3, .9), (2.5, .25), (3.2, .25), (3.28, 1), (3.4, 0), (4.9, 0), (4.98, 1), (5.1, .1), (6.1, .1), (6.18, 1), (6.3, .15)),
                  look_y=((2.5, 0), (2.7, .8), (3.25, .8), (3.4, 0), (6.6, 0), (6.8, .7), (7.2, 0)), look_x=((6.5, 0), (6.8, .5), (7.3, 1)), worry=((2.2, .2), (3.4, 1), (4.8, 1), (5.3, .4)),
                  panic=((3.3, 0), (3.5, 1), (4.7, .8), (5.2, 0)), noodle_shock=((3.3, 0), (3.5, 1), (3.75, .85), (4.6, .85), (5.2, 0)), mouth_open=((3.3, 0), (3.5, 1), (4.2, .75), (4.7, .8), (5.2, 0)),
                  sweat=((3.7, 0), (4.1, 1), (5.6, 1), (6.2, 0)), smile=((4.9, 0), (5.4, .55)), noodle_sway=((0, 0), (1, .2), (2, -.2), (2.6, 0), (6.4, 0), (6.8, .7), (7.2, .3), (7.8, .6)),
                  steam=((0, 0), (.9, .3)), steam_phase=((0, 0), (8.6, .9))).items():
    key(MIE, p, *kv)
K(0, *MAKRO, 46, TD)
K(.9, (-.06, -.38, 1.52), (-.015, -.12, 1.37), 46, TD)
K(2.5, (-.16, -1.55, 1.36), (0, 0, 1.10), 40)
K(3.45, (-.10, -2.05, 1.18), (0, 0, 1.00), 40)
K(4.7, (-.08, -1.98, 1.18), (0, 0, 1.02), 40)
K(6.45, (.02, -1.45, 1.20), (0, 0, 1.10), 40)
K(7.05, (.46, -.85, 1.36), (.80, 1.4, 1.36), 36)
K(7.65, (.95, 1.25, 1.45), (1.08, 4.8, 1.47), 34)
K(8.45, (1.10, 3.72, 1.47), (1.10, 4.72, 1.45), 34)
K(9.42, (1.10, 3.98, 1.41), (1.10, 4.72, 1.385), 34)

TS = Matrix.Translation((2.05, 5.75, 0))
mulai("sundel", (6.0, 14.0), ["SUNDEL"])
for p, kv in dict(blink=((9.6, .3), (11.75, .3), (11.83, 1), (11.95, .3), (12.15, .3), (12.35, 0)), look_x=((9.6, -.6), (11.4, -.4), (11.9, 0)), ghost_eyes=((12.12, 0), (12.4, 1)), creepy_smile=((12.12, 0), (12.75, 1)),
                  brow_angry=((12.1, 0), (12.5, .6)), mouth_open=((12.15, 0), (12.3, .5), (12.5, .15), (12.7, .6), (13.1, .2)), hair_reveal=((13.0, 0), (13.5, 1)), hole_glow=((13.2, 0), (13.6, .35), (13.85, 0)),
                  hair_sway=((9.6, -.2), (10.8, .25), (12.0, 0), (13.0, 0), (13.4, -.5), (13.9, -.2)), skirt_sway=((9.6, .2), (11, -.25), (12.1, 0))).items():
    key(OB["SUNDEL_Root"], p, *kv)
K(9.62, (1.20, 3.92, 1.10), (1.36, 4.9, .72), 36)
K(9.80, (-.38, -1.32, .90), (.28, -.15, .70), 40, TS)
K(10.12, (.02, -1.42, 1.02), (.24, -.13, .82), 40, TS)
K(10.95, (.42, -1.02, .93), (.22, -.13, .83), 40, TS)
K(11.45, (.36, -.98, .96), (.21, -.13, .85), 40, TS)
K(12.05, (-.02, -.98, 1.50), (-.03, 0, 1.49), 44, TS)
K(12.95, (-.02, -.86, 1.50), (-.03, 0, 1.49), 44, TS)
K(13.20, (.70, -.52, 1.42), (-.01, 0, 1.38), 38, TS)
K(13.42, (.80, .32, 1.26), (0, 0, 1.20), 34, TS)
K(13.64, (.22, .86, 1.10), (0, .05, 1.08), 34, TS)
K(13.86, (.0, .42, 1.05), (0, -.4, 1.045), 34, TS)
GELAP1 = 14.0
K(GELAP1, (0, .17, 1.047), (0, -.6, 1.045), 34, TS)

# ================================================================ STASIUN 4: risoles di dalam gelap punggung Sundel
w = garis([(0, 14.0), (.8, 14.62), (1.42, 15.16), (3.65, 17.46), (6.1, 19.70)])
kam, _ = jalankan("risoles", "risoles", w, (14.0, 21.7), ["RISOL"])
ganti("RISOL", "uap", (14.0, 0), (14.05, 0), (14.5, .35), (17.5, .35), (18.9, .8), (20.5, .8), (21.7, 0))
l0, g0 = V((1.25, -3.2, 1.047)), V((.02, -.15, .50))
TR = sambung(l0, g0 - l0, TS @ V((0, .17, 1.047)), (0, -1))
K(14.12, l0, g0, 34, TR)
dari(kam, w, TR, 34, 1, 4)
K(18.95, (.42, -2.3, 1.22), (.05, 0, .42), 34, TR)
TW = TR @ Matrix.Translation((.10, 2.0, 0))

# ================================================================ STASIUN 5: Pak Wowo melangkah masuk, lalu jadi masjid
T0 = 20.16
kam, _ = jalankan("wowo", "wowo", lambda t: t + T0, (19.0, 28.95), ["WOWO"])
ganti("WOWO", "gelombang", *[q for a in (24.55, 25.35, 27.55) for q in ((a, 0), (a + .65, 1), (a + .67, 0))])
K(19.72, (.05, -3.55, 1.22), (.05, -1.4, .62), 36, TW)
K(20.55, (.30, -3.35, 1.22), (0, 0, 1.00), 48, TW)
K(22.10, (-.22, -2.50, 1.18), (0, 0, 1.12), 58, TW)
K(23.10, (-.45, -2.75, 1.12), (0, 0, 1.06), 56, TW)
K(24.55, (-1.75, -5.1, .55), (0, 0, 1.24), 42, TW)
K(25.60, (-1.0, -6.9, .62), (0, 0, 1.42), 40, TW)
K(26.45, (-.50, -6.3, .75), (0, 0, 1.42), 40, TW)
K(27.35, (-.06, -3.1, 1.42), (0, -.9, 1.45), 38, TW)
K(28.10, (0, -2.35, 1.455), (0, -.9, 1.452), 36, TW)
GELAP2 = 28.92
K(GELAP2 - .02, (0, -.93, 1.452), (0, .3, 1.452), 34, TW)

# ================================================================ STASIUN 6: ramen muncul dari uap gelap
w = lambda t: t + 29.08
kam, _ = jalankan("ramen", "ramen", w, (GELAP2, 37.0), ["RAMEN"])
ganti("RAMEN", "uap", (28.92, 0), (28.96, 0), (29.25, .9), (29.95, .35), (33.0, .35), (33.5, .9))
TN = sambung((0, -.35, 1.45), (0, 1), TW @ V((0, -.91, 1.452)), TW.to_3x3() @ V((0, 1, 0)))
K(29.10, (0, -.35, 1.45), (0, -.06, .34), 34, TN)
dari(kam, w, TN, 34, 1, 4.65)

# ================================================================ STASIUN 7: uap -> kipas -> sela baling-baling -> PNS
w = garis([(0, 34.55), (1.7, 35.95), (2.3, 36.45), (3.2, 37.10), (3.8, 37.50), (4.4, 37.95), (6, 39.0)])
kam, _ = jalankan("kipas", "kipas", w, (33.4, 43.62), ["KIPAS", "PNS"])
TAHAN["KIPAS"]["kipas"] = (33.4, 40.6)
ganti("PNS", "finger_heart", (38.35, 0), (38.5, 1), (39.2, 1), (39.4, 0))
for p, kv in dict(ring_nyala=((37.0, 0), (37.92, 0), (37.98, 1), (38.03, .3), (38.1, 1)), mode_streamer=((37.0, 0), (37.95, 0), (38.25, 1)), lelah=((37.0, 1), (37.95, 1), (38.2, 0)), semangat=((37.95, 0), (38.25, 1)),
                  smile=((37.95, 0), (38.25, .9)), frown=((37.0, .4), (37.95, .4), (38.2, 0)), blink=((37.0, .5), (37.95, .5), (38.15, .05)), look_y=((37.0, -.8), (37.9, -.8), (38.05, 0)), mouth_open=((37.95, 0), (38.25, .7), (38.6, .25), (38.9, .7), (39.3, .3))).items():
    ganti("PNS", p, *kv)
POSE.setdefault("PNS", {})["kipas"] = [(t * FPS + 1, n) for t, n in ((36.9, "POSE_Duduk_Kerja"), (37.95, "POSE_Duduk_Kerja"), (38.3, "POSE_Streaming"))]
ganti("PNS", "hadiah", (37.4, 0), (39.6, 1))
TK = sambung((-.62, .78, 1.40), (.40, -1.08), TN @ V((1.45, -1.05, 1.40)), TN.to_3x3() @ V((1, .12, 0)))
K(34.15, (.55, -1.42, 1.08), (1.5, -.75, 1.0), 34, TN)
dari(kam, w, TK, 34, 0, 4.5)
TP = TK @ Matrix.Translation((.20, -3.7, 0)) @ Matrix.Rotation(math.pi, 4, "Z")
K(38.55, (0, -1.32, 1.18), (0, 0, 1.17), 34, TP)
K(38.95, (.05, -1.34, 1.18), (.06, 0, 1.16), 34, TP)

# ================================================================ STASIUN 8: HP grup keluarga di sebelah PNS
TC = TP @ Matrix.Translation((1.35, .10, 0))
mulai("chat", (0, N / FPS), ["PANGGUNG", "ENVIRON"])
SETR = OB["PANGGUNG_Root"]
for i, t in enumerate((39.25, 40.30, 41.50, 42.60)):
    key(SETR, f"chat_{i + 1}", (t, 0), (t + .28, 1))
key(SETR, "ttd", (8.55, 0), (9.35, 1))
key(SETR, "kibas", (6.4, 0), (6.7, .9), (7.0, -.7), (7.3, .9), (7.6, -.8), (7.9, .7), (8.2, 0))
key(SETR, "tirai", (5.6, 0), (6.3, .5), (6.8, 1), (7.4, .7), (8, .9))
key(SETR, "lampu_jalan", (0, 1), (1, 1))
key(SETR, "bendera", (25.1, 0), (26.2, 1))
key(SETR, "bendera_kibar", *((25.0 + i * .45, (-1) ** i) for i in range(10)))
key(OB["ENVIRON_Root"], "angin", *((i * 1.1, .35 * (-1) ** i) for i in range(43)), *((47.4 + i * .42, (1, .35)[i % 2]) for i in range(13)), (52.8, .2), (54.7, -.2))
K(39.70, (-.12, -1.95, 1.22), (0, 0, 1.22), 36, TC)
K(41.60, (0, -1.50, 1.32), (0, 0, 1.30), 38, TC)
K(42.70, (-.03, -1.40, 1.02), (-.02, 0, 1.00), 38, TC)
KUNCI = 43.62
PB = V((-.13, -.030, .655))                  # pusat balon "Yang bersih atuh!"
K(KUNCI, PB + V((-.02, -.21, .0)), PB + V((-.02, 0, 0)), 36, TC)

# ================================================================ STASIUN 9: balon yang sama, ternyata sudah di kamar mandi
w = garis([(0, KUNCI), (1.95, 45.72), (2.08, 45.86), (2.45, 46.22), (2.82, 46.50), (3.05, 46.70), (4.3, 47.32)])
kam, _ = jalankan("guling", "guling", w, (KUNCI, 47.34), ["GULING"])
ganti("GULING", "gosok", (43.0, 0), (43.95, 0), (45.80, 1))
TG = TC @ Matrix.Translation(PB - V((-.415, -.030, 1.02)))
K(44.75, (.30, -2.05, .78), (0, 0, .74), 34, TG)
dari(kam, w, TG, 34, 1.5, 9, lambda t: (0, 1, .0) if t > 3.6 else ((0, .6, .8) if t > 3.2 else (0, 0, 1)))
GELAP3 = 47.34

# ================================================================ STASIUN 10: badai cicilan, lalu kembali ke mi (loop)
w = garis([(0, 47.35), (.6, 48.0), (2.0, 49.2), (5.8, 53.0)])
kam, _ = jalankan("badai", "badai", w, (GELAP3, N / FPS), ["BADAI", "MIE", "KIPAS"])
TB = sambung((-.46, -.05, 1.70), (0, 1), TG @ V((0, -.004, .34)), TG.to_3x3() @ V((0, 1, 0)))
K(47.50, (-.46, -.06, 1.70), (-.42, .80, 1.69), 34, TB)
dari(kam, w, TB, 34, .4, 5.0)
K(52.72, (.16, -1.90, 1.02), (.78, -.62, .95), 34, TB)
MB = TB @ ROOTM["MIE", "badai"]
for p, kv in dict(smile=((47.4, .6), (49.3, .6), (49.6, 0), (52.8, 0), (53.1, .9)), mouth_open=((49.4, 0), (49.7, 1), (50.6, .7), (51.4, .3), (52.9, .1), (53.3, .5), (53.6, .1), (53.8, .4), (54.2, 0)),
                  worry=((49.4, 0), (49.7, 1), (52.6, .8), (53.0, .1)), panic=((49.4, 0), (49.7, 1), (52.4, .6), (52.9, 0)), noodle_shock=((49.4, 0), (49.7, .9), (51.6, .4), (52.8, 0)),
                  blink=((47.4, .1), (52.9, .1), (53.75, .1), (54.0, .6), (54.3, 1)), look_x=((47.4, -.6), (49.4, -.6), (49.8, 0), (50.6, 0), (50.9, .9), (52.6, .9), (53.0, 0)),
                  noodle_sway=tuple((49.7 + i * .16, .8 * (-1) ** i) for i in range(16)) + ((52.5, 0),)).items():
    ganti("MIE", p, *kv)
POSE["MIE"]["badai"] = [(t * FPS + 1, n) for t, n in ((47.3, "POSE_Netral"), (49.3, "POSE_Netral"), (49.7, "POSE_Panik"), (52.3, "POSE_Panik"), (52.95, "POSE_Netral"), (54.75, "POSE_Netral"))]
K(53.35, (-.02, -1.62, 1.28), (0, 0, 1.20), 38, MB)
K(53.95, (-.05, -1.10, 1.40), (0, -.05, 1.28), 42, MB)
K((N - 1) / FPS, *MAKRO, 46, MB)

# ================================================================ tulis kamera: spline monoton per sumbu, satu kunci per frame
CAM.sort(key=lambda q: q[0])
ts = [q[0] for q in CAM]
assert all(b - a > .015 for a, b in zip(ts, ts[1:])), [round(a, 2) for a, b in zip(ts, ts[1:]) if b - a <= .015]


def pchip(x, y):
    n = len(x)
    h = [x[i + 1] - x[i] for i in range(n - 1)]
    d = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]
    m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])

    def f(t):
        i = min(max(bisect.bisect_right(x, t) - 1, 0), n - 2)
        s = min(max((t - x[i]) / h[i], 0), 1)
        return (2 * s ** 3 - 3 * s * s + 1) * y[i] + (s ** 3 - 2 * s * s + s) * h[i] * m[i] + (3 * s * s - 2 * s ** 3) * y[i + 1] + (s ** 3 - s * s) * h[i] * m[i + 1]
    return f


L_, G_, U_ = ([pchip(ts, [q[j][i] for q in CAM]) for i in range(3)] for j in (1, 2, 3))
Z_ = pchip(ts, [q[4] for q in CAM])
cd = bpy.data.cameras.new("CAM_OneShot")
cam = bpy.data.objects.new("CAM_OneShot", cd)
SC.collection.objects.link(cam)
SC.camera = cam
cd.clip_start, cd.clip_end = .005, 80
cam.rotation_mode = "QUATERNION"
lama, q0, melompat = None, None, []
jalur = {"location": [[], [], []], "rotation_quaternion": [[], [], [], []], "lens": [[]]}
for f in range(1, N + 1):
    t = (f - 1) / FPS
    l, g, u = (V([e(t) for e in E]) for E in (L_, G_, U_))
    z = (l - g).normalized()
    x = u.cross(z).normalized()
    q = Matrix((x, z.cross(x), z)).transposed().to_quaternion()
    if q0 and q.dot(q0) < 0:
        q.negate()
    if lama:
        dp, dr = (l - lama).length, math.degrees(q.rotation_difference(q0).angle)
        if dp > .14 or min(dr, 360 - dr) > 9:
            melompat.append((f, round(dp, 3), round(min(dr, 360 - dr), 1)))
    lama, q0 = l, q
    for i in range(3):
        jalur["location"][i].append(l[i])
    for i in range(4):
        jalur["rotation_quaternion"][i].append(q[i])
    jalur["lens"][0].append(Z_(t))
print("KAMERA titik", len(CAM), "frame terlalu cepat:", melompat[:60])


def tulis(o, path, idx, vals, nilai_frame=None, mode="LINEAR"):
    """Isi fcurve sekaligus (cepat). vals per frame, atau nilai_frame = [(frame, nilai, interpolasi)]."""
    o.keyframe_insert(path, index=idx, frame=1) if idx >= 0 else o.keyframe_insert(path, frame=1)
    fc = [c for c in kurva(o.animation_data.action) if c.data_path == path and (idx < 0 or c.array_index == idx)][0]
    pts = nilai_frame or [(i + 1, v, mode) for i, v in enumerate(vals)]
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(pts))
    fc.keyframe_points.foreach_set("co", [c for p in pts for c in p[:2]])
    for kp, p in zip(fc.keyframe_points, pts):
        kp.interpolation = p[2]
        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    fc.update()
    return fc


for path, ch in jalur.items():
    for i, vals in enumerate(ch):
        tulis(cd if path == "lens" else cam, path, i if path != "lens" else -1, vals)

# ================================================================ tulis tokoh
T_STASIUN = {"kamar": I4, "sundel": TS, "risoles": TR, "wowo": TW, "ramen": TN, "kipas": TK, "chat": I4, "guling": TG, "badai": TB}
for a, beats in TAHAN.items():
    R = OB[a + "_Root"]
    urut = sorted(beats, key=lambda b: beats[b][0])
    # property: di awal tiap beat dipasang nilai awal beat itu, di akhir ditahan
    for p, dflt in DEF[a].items():
        rec = KEYS.get((a, p))
        if not rec:
            continue
        pts = []
        for b in urut:
            f0, f1 = beats[b][0] * FPS + 1, beats[b][1] * FPS + 1
            k = [q for q in sorted(rec.get(b, [(f0, dflt)]))]
            if k[0][0] > f0:
                k = [(f0, k[0][1])] + k
            k = [q for q in k if not pts or q[0] > pts[-1][0] + .01]
            pts += [(x, v, "BEZIER") for x, v in k]
            pts[-1] = (*pts[-1][:2], "CONSTANT")
        tulis(R, f'["{p}"]', -1, None, pts)
    # posisi root per beat
    M = {b: T_STASIUN[b] @ ROOTM[a, b] for b in urut}
    R.rotation_mode = "XYZ"
    ch = {("location", i): [(beats[b][0] * FPS + 1, M[b].to_translation()[i], "CONSTANT") for b in urut] for i in range(3)}
    ch.update({("rotation_euler", i): [(beats[b][0] * FPS + 1, M[b].to_euler()[i], "CONSTANT") for b in urut] for i in range(3)})
    ch.update({("scale", i): [(beats[b][0] * FPS + 1, M[b].to_scale()[i], "CONSTANT") for b in urut] for i in range(3)})
    if a == "WOWO":                         # datang menghentak dari kiri frame, lalu membesar saat jadi masjid
        dtg = []
        for i in range(0, 61):
            s = i / 60
            x = -2.6 * (1 - s) ** 1.4
            dtg.append((19.05 + 1.0 * s, M["wowo"] @ V((x, 0, .07 * abs(math.sin(s * math.pi * 4)) * (1 - s * .3)))))
        for i in range(3):
            ch["location", i] = [(t * FPS + 1, v[i], "LINEAR") for t, v in dtg]
            ch["scale", i] = [(23.35 * FPS + 1, 1, "BEZIER"), (24.5 * FPS + 1, 1.5, "BEZIER")]
    if a == "RISOL":
        pass
    for (path, i), pts in ch.items():
        if len(pts) == 1:
            getattr(R, path)[i] = pts[0][1]
        else:
            tulis(R, path, i, None, pts)
    # pose
    rig = OB.get(a + "_Rig")
    if rig and a in POSE:
        seq = []
        for b in urut:
            k = sorted(POSE[a].get(b, []))
            if not k:
                continue
            k = [(min(beats[b][0] * FPS + 1, k[0][0]), k[0][1])] + [q for q in k if q[0] > beats[b][0] * FPS + 1.5]
            k = [q for q in k if not seq or q[0] > seq[-1][0] + .01]
            seq += [[x, n, "BEZIER"] for x, n in k]
            seq[-1][2] = "CONSTANT"
        pasang(rig, ACT[a, seq[0][1]])
        for pb in rig.pose.bones:
            q0, kv = None, {}
            for at, n_ in (("rotation_quaternion", 4), ("location", 3)):
                vals = []
                for x, n, m in seq:
                    v = list(ACT[a, n].get((pb.name, at), [1, 0, 0, 0][:n_] if n_ == 4 else [0, 0, 0]))
                    if n_ == 4:
                        if q0 and sum(i * j for i, j in zip(v, q0)) < 0:
                            v = [-i for i in v]
                        q0 = v
                    vals.append((x, v, m))
                if max(max(abs(i - j) for i, j in zip(v[1], vals[0][1])) for v in vals) < 1e-5:
                    continue                # tulang ini tidak bergerak
                for i in range(n_):
                    kv[at, i] = [(x, v[i], m) for x, v, m in vals]
            for (at, i), pts in kv.items():
                pb.keyframe_insert(at, index=i, frame=1)
                fc = [c for c in kurva(rig.animation_data.action) if c.data_path == f'pose.bones["{pb.name}"].{at}' and c.array_index == i][0]
                fc.keyframe_points.clear()
                fc.keyframe_points.add(len(pts))
                for kp, (x, v, m) in zip(fc.keyframe_points, pts):
                    kp.co, kp.interpolation = (x, v), m
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
                fc.update()

# set: posisi tetap
OB["PANGGUNG_Root"].matrix_world = I4
for o in OBJ["PANGGUNG"]:
    if o.parent == OB["PANGGUNG_Root"]:
        if o.name.startswith("CHATHP"):
            o.matrix_world = TC @ o.matrix_basis
        elif o.name.startswith("BENDERA"):
            o.matrix_world = TW @ o.matrix_basis
# environment per stasiun; langit selalu berpusat di stasiunnya
ENV = {"ENV_Kampung": (TW, (GELAP1, GELAP2)), "ENV_Langit_Senja": (TW, (GELAP1, GELAP2)), "ENV_Gang": (I4, (0, GELAP1)), "ENV_Langit_Malam": (I4, (0, GELAP1)), "ENV_Ruko": (TN, (GELAP2, KUNCI)), "ENV_Kantor": (TP, (GELAP2, KUNCI)),
       "ENV_WC": (TG, (KUNCI, GELAP3)), "ENV_Atap": (TB, (GELAP3, N / FPS + 1)), "ENV_Langit_Badai": (TB, (GELAP3, N / FPS + 1))}
OB["ENVIRON_Root"].matrix_world = I4
for c, (T, _) in ENV.items():
    for o in bpy.data.collections[c].all_objects:
        if o.parent == OB["ENVIRON_Root"]:
            o.matrix_world = T @ o.matrix_basis
# formulir: dari selimut terbang lewat jendela lalu menempel di tiang
KR = OB["SET_Formulir_Root"]
TERBANG = [(0, (.30, -.62, .56), (-78, 0, 14)), (6.40, (.30, -.62, .56), (-78, 0, 14)), (6.75, (.42, -.25, 1.22), (-25, 14, -20)), (7.05, (.72, .72, 1.52), (10, -22, 24)), (7.35, (.93, 1.75, 1.42), (-14, 18, -16)),
           (7.70, (1.02, 3.0, 1.60), (16, -16, 18)), (8.05, (1.14, 4.2, 1.50), (-12, 8, -10)), (8.32, (1.10, 4.706, 1.45), (0, 0, 2)), (60, (1.10, 4.706, 1.45), (0, 0, 2))]
for i in range(3):
    for path, j in (("location", 1), ("rotation_euler", 2)):
        f = pchip([q[0] for q in TERBANG], [q[j][i] for q in TERBANG])
        tulis(KR, path, i, None, [(x, (math.radians(f((x - 1) / FPS)) if j == 2 else f((x - 1) / FPS)), "LINEAR") for x in range(370, 506)])

# ================================================================ lantai, lampu per stasiun, dunia
JENDELA = {}                                # nama objek -> [(mulai, selesai)]


def tampil(objs, *w):
    for o in objs:
        JENDELA.setdefault(o.name, []).extend(w)


RIG4 = (((-1.5, -2.2, 2.5), 75, 1.1, (1, .9, .82)), ((1.9, -1.5, 1.3), 22, 1.6, (.62, .72, 1)), ((1.5, 1.9, 2.3), 95, .8, (.45, .62, 1)), ((-1.6, 1.7, 1.8), 55, .7, (1, .3, .4)))
LAMPU = []


def lampu(n, T, loc, tgt, e, size, col, w, redup=()):
    """redup = [(detik, faktor)] untuk masuk dan keluar gelap."""
    l = bpy.data.lights.new(n, "AREA")
    l.energy, l.size, l.color = e, size, col
    o = bpy.data.objects.new(n, l)
    SC.collection.objects.link(o)
    o.matrix_world = T @ Matrix.Translation(loc) @ (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    tampil([o], w)
    if redup:
        tulis(l, "energy", -1, None, [(t * FPS + 1, e * q, "BEZIER") for t, q in redup])
    LAMPU.append(o)


def rig4(n, T, w, redup=(), k=1., warna=None, tgt=(0, 0, 1.1)):
    for i, (loc, e, sz, c) in enumerate(RIG4):
        lampu(f"LAMPU_{n}_{i + 1}", T, loc, tgt, e * k, sz, (warna or {}).get(i, c), w, redup)


rig4("Kamar", I4, (0, 8.6), k=.75, warna={0: (1, .80, .62)})
lampu("LAMPU_Bulan", I4, (1.9, 3.4, 3.0), (.3, .2, .6), 120, .9, (.50, .66, 1), (0, 8.6))
lampu("LAMPU_Jalan", I4, (1.95, 5.30, 3.55), (1.75, 5.2, 0), 130, .35, (1, .78, .46), (0, 14.0), [(13.75, 1), (13.98, 0)])
lampu("LAMPU_Formulir", I4, (.2, 3.2, 2.5), (1.1, 4.8, 1.4), 38, .8, (1, .86, .70), (0, 14.0), [(9.6, 1), (10.6, .35), (13.7, .2), (13.95, 0)])
lampu("LAMPU_Gang_Belakang", I4, (2.6, 10.6, 3.0), (1.6, 4.5, .6), 190, 1.6, (.36, .50, 1), (0, 14.0), [(13.7, 1), (13.95, 0)])
rig4("Sundel", TS, (0, 14.0), [(7, .30), (10, .75), (13.7, .9), (13.97, 0)], k=.9, tgt=(0, 0, 1.2))
OB["LAMPU_Sundel_2"].data.specular_factor = 0      # tidak memantul di mata hitamnya
rig4("Risoles", TR, (GELAP1, 22.3), [(14.03, 0), (14.28, 1), (20.0, 1), (21.2, 0)])
rig4("Wowo", TW, (18.9, GELAP2), [(19.0, 0), (19.5, 1), (28.25, 1), (28.85, 0)])
lampu("LAMPU_Masjid", TW, (-2.4, -4.2, 3.6), (0, 0, 1.1), 210, 1.6, (1, .88, .74), (23, GELAP2), [(23.3, 0), (24.4, 1), (28.25, 1), (28.85, 0)])
lampu("LAMPU_Masjid_Rim", TW, (2.4, 3.2, 3.6), (0, 0, 1.3), 240, 1.4, (.45, .62, 1), (23, GELAP2), [(23.3, 0), (24.4, 1), (28.25, 1), (28.85, 0)])
rig4("Ramen", TN, (GELAP2, 37.0), [(28.98, 0), (29.28, 1), (34.4, 1), (35.6, .0)])
rig4("Kipas", TK, (33.4, KUNCI), [(33.5, 0), (34.5, 1)])
lampu("LAMPU_PNS", TP, (-1.4, -2.0, 2.4), (0, 0, 1.1), 45, 1.0, (1, .9, .82), (36, KUNCI), [(36.1, 0), (37.3, 1)])
lampu("LAMPU_Chat", TC, (.9, -2.3, 2.3), (0, 0, 1.1), 62, 1.2, (1, .94, .88), (38.6, KUNCI), [(38.7, 0), (39.5, 1)])
rig4("WC", TG, (KUNCI, GELAP3), [(46.95, 1), (47.30, 0)])
rig4("Badai", TB, (GELAP3, N / FPS), [(47.40, 0), (47.62, 1), (53.7, 1), (54.55, .60)])

def surya(n, T, dari_, e, col, w, redup, sudut=6):
    l = bpy.data.lights.new(n, "SUN")
    l.energy, l.color, l.angle = e, col, math.radians(sudut)
    o = bpy.data.objects.new(n, l)
    SC.collection.objects.link(o)
    o.matrix_world = T @ (-V(dari_)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    tampil([o], w)
    tulis(l, "energy", -1, None, [(t * FPS + 1, e * q, "BEZIER") for t, q in redup])


FD = [(14.03, 0), (14.4, 1), (28.25, 1), (28.85, 0)]
surya("LAMPU_Senja", TW, (-1.6, -1.3, 1.1), 1.5, (1, .66, .42), (GELAP1, GELAP2), FD)
surya("LAMPU_Senja_Rim", TW, (1.5, 2.0, 1.2), 1.0, (.72, .52, 1), (GELAP1, GELAP2), FD)
FD = [(28.98, 0), (29.28, 1)]
lampu("LAMPU_Warung", I4, (2.75, 10.0, 2.3), (2.6, 11.2, .7), 60, .6, (1, .72, .42), (0, GELAP1), [(13.7, 1), (13.95, 0)])
lampu("LAMPU_Ruko_1", TN, (-.6, .4, 3.2), (-.4, 2.7, 1.4), 95, 1.2, (1, .74, .48), (GELAP2, KUNCI), FD)
lampu("LAMPU_Ruko_2", TN, (3.4, .4, 3.2), (3.6, 2.7, 1.2), 95, 1.2, (1, .74, .48), (GELAP2, KUNCI), FD)
lampu("LAMPU_Kantor", TP, (.4, -.6, 3.3), (.4, 1.65, 1.4), 80, 1.6, (.80, .90, 1), (GELAP2, KUNCI), [(28.98, 0), (29.28, .35), (37.6, .35), (38.1, 1)])
lampu("LAMPU_WC", TG, (0, -1.3, 3.2), (0, .2, 0), 60, .9, (1, .92, .80), (KUNCI, GELAP3), [(46.95, 1), (47.30, 0)])
FD = [(47.40, 0), (47.7, 1), (53.6, 1), (54.5, .12)]
surya("LAMPU_Atap", TB, (-1.4, -1.6, 1.4), .9, (1, .72, .62), (GELAP3, N / FPS), FD)
surya("LAMPU_Atap_Rim", TB, (1.2, 2.0, 1.0), .9, (.62, .60, 1), (GELAP3, N / FPS), FD)

W = bpy.data.worlds.new("DUNIA")
SC.world = W
W.use_nodes = True
bg = W.node_tree.nodes["Background"]
bg.inputs[0].default_value = (.03, .035, .055, 1)
pts = []
for a, b, c, d in ((13.72, 13.97, 14.03, 14.28), (28.3, 28.86, 28.98, 29.28), (46.95, 47.28, 47.42, 47.62)):
    pts += [(a * FPS + 1, 1, "BEZIER"), (b * FPS + 1, 0, "BEZIER"), (c * FPS + 1, 0, "BEZIER"), (d * FPS + 1, 1, "BEZIER")]
bg.inputs[1].keyframe_insert("default_value", frame=1)


def isi(fc, pts):
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(pts))
    for kp, p in zip(fc.keyframe_points, pts):
        kp.co, kp.interpolation = p[:2], p[2]
        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    fc.update()


isi(kurva(W.node_tree.animation_data.action)[0], pts)
bg.inputs[0].keyframe_insert("default_value", frame=1)      # warna cahaya sekitar per stasiun, ditukar saat gelap
for fc in kurva(W.node_tree.animation_data.action):
    if fc.data_path.endswith("inputs[0].default_value") and fc.array_index < 3:
        isi(fc, [(round(t * FPS) + 1, c[fc.array_index], "CONSTANT") for t, c in ((0, (.03, .035, .055)), (GELAP1, (.20, .13, .17)), (GELAP2, (.075, .06, .07)), (GELAP3, (.13, .11, .20)))] + [(x, c[fc.array_index], "BEZIER") for x, c in ((53.6 * FPS, (.13, .11, .20)), (54.5 * FPS, (.03, .035, .055)))])
for m in {sl.material for o in OBJ["ENVIRON"] for sl in o.material_slots if sl.material}:      # langit dan lampu set ikut meredup di sambungan gelap
    for nd in m.node_tree.nodes:
        sk = nd.inputs.get("Emission Strength") or (nd.inputs["Strength"] if nd.type == "EMISSION" else None)
        if sk and sk.default_value > 0:
            e = sk.default_value
            sk.keyframe_insert("default_value", frame=1)
            isi(kurva(m.node_tree.animation_data.action)[0], [(x, v * e, i) for x, v, i in pts])

# ================================================================ jendela tampil tiap aset
AKHIR = N / FPS + 1
SEM = {"SUNDEL": [(8.75, GELAP1)], "RISOL": [(GELAP1, 22.0)], "WOWO": [(19.03, GELAP2)], "RAMEN": [(GELAP2, 36.4)], "PNS": [(37.02, KUNCI)], "GULING": [(KUNCI, GELAP3)], "BADAI": [(GELAP3, 52.6)],
       "MIE": [(0, 8.6), (GELAP3, AKHIR)], "KIPAS": [(33.4, 40.6), (GELAP3, AKHIR)]}
BT = {("KIPAS", 0): "kipas", ("KIPAS", 1): "badai"}
for a, ws in SEM.items():
    for o in OBJ[a]:
        for i, w_ in enumerate(ws):
            b = BT.get((a, i))
            if b and o.name in HIDE[a, b]:
                continue
            tampil([o], w_)
        JENDELA.setdefault(o.name, [])
for c, ws in {"SET_Kamar": [(0, 8.6)], "SET_Gang": [(0, GELAP1)], "SET_Formulir_Kertas": [(0, GELAP1)], "SET_Chat": [(38.65, KUNCI)], "SET_Bendera": [(25.1, GELAP2)]}.items():
    tampil(bpy.data.collections[c].all_objects, *ws)
for c, (_, w_) in ENV.items():
    tampil(bpy.data.collections[c].all_objects, w_)
for n, ws in JENDELA.items():
    o = OB[n]
    if o.type == "EMPTY":
        continue
    pts = [] if any(a <= 0 for a, _ in ws) else [(0, 1.)]
    for a, b in sorted(ws):
        pts += [(round(a * FPS) + 1, 0.), (round(b * FPS) + 1, 1.)]
    pts = [(x, v, "CONSTANT") for x, v in pts] or [(0, 1., "CONSTANT")]
    for path in ("hide_render", "hide_viewport"):
        tulis(o, path, -1, None, pts)

# ================================================================ render
r = SC.render
r.engine = "BLENDER_EEVEE"
r.fps, SC.frame_start, SC.frame_end = FPS, 1, N
r.resolution_x, r.resolution_y = 1080, 1920
SC.eevee.taa_render_samples = 32
SC.view_settings.view_transform = "AgX"
SC.view_settings.look = "AgX - Medium High Contrast"
for t, n in ((0, "kamar"), (7.26, "tiang"), (9.78, "sundel"), (GELAP1, "risoles"), (20.16, "wowo"), (GELAP2, "ramen"), (34.32, "kipas"), (37.95, "pns"), (39.4, "chat"), (KUNCI, "wc"), (GELAP3, "badai"), (53.04, "loop")):
    SC.timeline_markers.new(n, frame=round(t * FPS) + 1)
(P / "scenes").mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(P / "scenes/ONESHOT.blend"), compress=True)
print("ONESHOT OK", len(OB), "objek,", len(CAM), "titik kamera")
