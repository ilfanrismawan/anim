"""Kuyang Introvert -> Assets/characters/kuyang_introvert/CHR_Kuyang_Introvert.blend

blender -b --factory-startup --python-exit-code 1 -P tools/karakter/build_kuyang_introvert.py
QA:  blender -b Assets/characters/kuyang_introvert/CHR_Kuyang_Introvert.blend --python-exit-code 1 -P tools/karakter/render_kuyang_qa.py

Kuyang (hantu kepala terbang Kalimantan) versi introvert, gaya clay/stylized:
kepala melayang yang TETAP pakai tudung hoodie walau tanpa badan, headset besar, poni nutup mata kanan,
mata sayu + kantung mata, organ clay pastel (tanpa darah/gore) yang ususnya megang HP di depan muka.
Meter, Z atas, wajah ke -Y. Titik tertinggi ±1,64 m, ujung usus ±0,58 m.

Kontrol (KUYANG_Root):
  blink   0 melek .. .4 sayu (default) .. 1 merem
  look_x  -1..1 lirik kiri-kanan (default .15 ke arah HP)
  look_y  -1..1 lirik bawah-atas (default -.45 = lihat HP)
  awkward 0..1 mulut kecil bergelombang (canggung)
  sweat   0..1 tetes keringat anime di pelipis
  glow    0..1 organ menyala merah (mode terbang kuyang)
Pose (aksi di KUYANG_Rig): KUYANG_POSE_MainHP (default), KUYANG_POSE_Netral, KUYANG_POSE_Sembunyi (HP nutupin muka).
Tulang: core, neck, head, gutA.1-4 + phone (usus pemegang HP), gutB.1-3 (usus ekor)."""
import sys
import math
import random
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "video" / "kalo-maneh-hamil-ban-stum" / "scripts"))
from mathutils import Euler, Matrix
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Kuyang_Introvert", "KUYANG_Root", "kuyang_introvert", dict(
    blink=(.40, 0., "kelopak: 0 melek, .4 sayu, 1 merem"), look_x=(.15, -1., "lirikan kiri-kanan"),
    look_y=(-.45, -1., "lirikan bawah(-) atas(+)"), awkward=(0., 0., "mulut canggung bergelombang"),
    sweat=(0., 0., "tetes keringat di pelipis"), glow=(0., 0., "organ menyala merah (terbang)")))
from char_lib import *
LB.OUT = REPO / "Assets" / "characters" / "kuyang_introvert"

TAU = 2 * math.pi
SIDES = (("L", 1), ("R", -1))       # kanan tokoh = -X (wajah ke -Y)
H = V((0, 0, 1.40))

SKIN = mat("MAT_Kuyang_Skin", (232, 212, 200), .55, sss=.12, bump=.02)
LID = mat("MAT_Kuyang_Lid", (214, 190, 182), .55, sss=.1, bump=0)
HAIR = mat("MAT_Kuyang_Hair", (22, 20, 28), .5, bump=.1, scale=90)
BROW = mat("MAT_Kuyang_Brow", (30, 26, 34), .5, bump=0)
SCL = mat("MAT_Kuyang_Sclera", (246, 244, 240), .18, bump=0, coat=1)
IRIS = mat("MAT_Kuyang_Iris", (74, 52, 70), .2, bump=0, coat=1)
PUP = mat("MAT_Kuyang_Pupil", (12, 10, 14), .15, bump=0, coat=1)
CATCH = mat("MAT_Kuyang_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
LASH = mat("MAT_Kuyang_Lash", (16, 12, 16), .5, bump=0)
EYEBAG = mat("MAT_Kuyang_Eyebag", (168, 128, 160), .6, bump=0)
BLUSH = mat("MAT_Kuyang_Blush", (240, 140, 150), .6, bump=0)
MOUTH = mat("MAT_Kuyang_Mouth", (110, 40, 52), .6, bump=0)
SWEAT = mat("MAT_Kuyang_Tear", (170, 220, 255), .1, bump=0, coat=1, emit=.3)
HOOD = mat("MAT_Kuyang_HoodKain", (72, 70, 92), .85, bump=.08, scale=110)
STRING = mat("MAT_Kuyang_TaliKain", (236, 232, 226), .8, bump=.05, scale=150)
AGLET = mat("MAT_Kuyang_AgletMetal", (190, 190, 196), .3, metal=1, bump=0)
PHONES = mat("MAT_Kuyang_HeadsetPlastik", (236, 228, 214), .38, bump=0, coat=.3)
PAD = mat("MAT_Kuyang_HeadsetBantal", (40, 38, 46), .7, bump=.04, scale=140)
ACC = mat("MAT_Kuyang_HeadsetAksen", (176, 150, 214), .4, bump=0, coat=.3)
CASE = mat("MAT_Kuyang_CasingHP", (176, 150, 214), .45, bump=0, coat=.4)
SCREEN = mat("MAT_Kuyang_Layar", (150, 200, 255), .15, bump=0, coat=1, emit=2.2)
BEZEL = mat("MAT_Kuyang_LayarBezel", (14, 14, 18), .2, bump=0, coat=1)
STICK = mat("MAT_Kuyang_StikerHP", (255, 214, 80), .5, bump=0)
LENS = mat("MAT_Kuyang_KameraKaca", (20, 20, 26), .1, bump=0, coat=1)
# organ: clay pastel, tanpa darah. Emisi dikendalikan "glow".
LUNG = mat("MAT_Kuyang_OrganParu", (238, 160, 172), .62, sss=.12, bump=.03, scale=70)
HEART = mat("MAT_Kuyang_OrganJantung", (206, 66, 88), .5, sss=.1, bump=.02, coat=.3)
GUT = mat("MAT_Kuyang_OrganUsus", (240, 168, 164), .55, sss=.12, bump=.03, scale=60, coat=.15)
STOM = mat("MAT_Kuyang_OrganLambung", (226, 128, 140), .55, sss=.12, bump=.03, coat=.15)
for m, base, gain in ((HEART, .35, 6.), (GUT, 0., 2.5), (STOM, 0., 2.5), (LUNG, 0., 1.6)):
    i = m.node_tree.nodes["Principled BSDF"].inputs
    i["Emission Color"].default_value = LB.srgb((255, 84, 64))
    i["Emission Strength"].default_value = base
    drive(i["Emission Strength"], "default_value", "glow", lin=(base, gain))


def keyedx(n, fn, fs, ms, keys, fm=None, base=None):
    """Seperti keyed(), tapi basis bisa di-param & tiap kunci punya (param, lin, slider_min)."""
    o = mesh(n, fn(**(base or {})), fs, ms, fm=fm)
    normals(o)
    o.shape_key_add(name="Basis")
    for prop, (par, lin, smin) in keys.items():
        sk = o.shape_key_add(name=prop, from_mix=False)
        for v, c in zip(sk.data, fn(**par)):
            v.co = c
        sk.slider_min, sk.slider_max = smin, 1
        drive(sk, "value", prop, lin)
    return o


def superq(n, c, r, m, R=None, e=.25, seg=32):
    """Kotak membulat (superellipsoid)."""
    f = lambda w: math.copysign(abs(w) ** e, w)
    vs, rg = [], seg // 2
    for i in range(rg + 1):
        a = math.pi * i / rg
        for j in range(seg):
            b = TAU * j / seg
            p = V((r[0] * f(math.sin(a)) * f(math.cos(b)), r[1] * f(math.sin(a)) * f(math.sin(b)), r[2] * f(math.cos(a))))
            vs.append((R @ p if R else p) + V(c))
    o = mesh(n, vs, wrap(rg, seg), m)
    weld(o)
    normals(o)
    return o


def masked_sphere(n, center, rad, m, keep, alpha0=0., na=64, nb=96, push=None):
    """Bola berparameter sudut dari sumbu depan (-Y); keep(d) memilih face yang dipertahankan."""
    vs, ds = [], []
    for i in range(na + 1):
        a = alpha0 + (math.pi - alpha0) * i / na
        for j in range(nb):
            b = TAU * j / nb
            d = V((math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)))
            p = V((d.x * rad[0], d.y * rad[1], d.z * rad[2]))
            if push:
                p += push(d)
            vs.append(center + p)
            ds.append(d)
    fs = [f for f in wrap(na, nb) if keep(sum((ds[k] for k in f), V((0, 0, 0))).normalized())]
    o = mesh(n, vs, fs, m)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()
    normals(o)
    return o


# ================================================================ rig
RIG = new_rig("KUYANG_Rig")
A_PTS = [V((.03, -.01, .955)), V((.09, -.05, .845)), V((.15, -.14, .875)), V((.14, -.22, .97))]
B_PTS = [V((-.02, .01, .90)), V((-.035, .02, .80)), V((-.055, .03, .70)), V((-.06, .03, .58))]
# HP: di depan dada kanan, layar menghadap wajah
PH_C = V((.10, -.285, 1.085))
PH_N = (V((0, -.14, 1.38)) - PH_C).normalized()
PH_UP = (V((0, 0, 1)) - PH_N * PH_N.z).normalized()
PH_RT = PH_N.cross(PH_UP).normalized()
PH_R = Matrix((PH_RT, PH_N, PH_UP)).transposed()
PH_W = PH_C - PH_UP * .035                      # titik usus melilit HP
A_END = PH_W + PH_RT * .046 - PH_UP * .01

bone("core", (0, 0, 1.00), (0, .01, 1.16))
bone("neck", (0, .012, 1.16), (0, .012, 1.27), "core")
bone("head", (0, .012, 1.27), (0, .012, 1.60), "neck")
prev = "core"
for i, (a, b) in enumerate(zip(A_PTS, A_PTS[1:] + [A_END])):
    bone(f"gutA.{i + 1}", a, b, prev)
    prev = f"gutA.{i + 1}"
bone("phone", PH_W, PH_C + PH_UP * .075, prev)
prev = "core"
for i, (a, b) in enumerate(zip(B_PTS, B_PTS[1:])):
    bone(f"gutB.{i + 1}", a, b, prev)
    prev = f"gutB.{i + 1}"
end_rig()

# ================================================================ kepala


def headpt(d):
    x, y, z = d
    p = V((.150 * x, .140 * y, .152 * z))
    t = max(0, -z)
    p.x *= 1 - .25 * t ** 2
    p.y *= 1 - .10 * t ** 2
    return p + H


ns, nr = 96, 64
vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
      for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
HEAD = mesh("KUYANG_Head", vs, fs, SKIN)
BV = BVHTree.FromPolygons(vs, fs)
weld(HEAD)
rigid(HEAD, "head")


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, H.z + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.1, H.z + z)))
    if n.y > 0:
        n = -n
    return h + n * off


# ---------------------------------------------------------------- mata sayu
ER = V((.033, .022, .036))


def iris_fn(E0):
    def fn(look_x=0., look_y=0.):
        yaw, pit = .42 * look_x, .38 * look_y
        d0 = V((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit)))
        out = []
        for thmax, lift, tilt in ((.50, 0., 0.), (.24, .0010, 0.), (.09, .0020, .24)):
            dc = d0
            if tilt:
                a0 = d0.cross(V((0, 0, 1))).normalized()
                b0 = a0.cross(d0).normalized()
                dc = (d0 * math.cos(tilt) + (b0 * .8 + a0 * .6).normalized() * math.sin(tilt)).normalized()
            a = dc.cross(V((0, 0, 1))).normalized()
            b = a.cross(dc).normalized()
            for i in range(9):
                th = thmax * i / 8
                for j in range(24):
                    ph = TAU * j / 24
                    d = dc * math.cos(th) + (a * math.cos(ph) + b * math.sin(ph)) * math.sin(th)
                    out.append(E0 + V((d.x * ER.x, d.y * ER.y, d.z * ER.z)) * 1.012 + d * lift)
        return out
    return fn


def lid_fn(E0):
    def fn(blink=.4):
        out = []
        lo = math.radians(35 + 145 * blink)
        for i in range(13):
            th = lo * i / 12
            e = .003 + (.0022 if i >= 11 else 0)
            for j in range(32):
                ph = TAU * j / 32
                d = V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
                out.append(E0 + V((d.x * (ER.x + e), d.y * (ER.y + e), d.z * (ER.z + e))))
        return out
    return fn


ifs, ifm = [], []
for lay in range(3):
    f_ = wrap(8, 24, lay * 9 * 24)
    ifs += f_
    ifm += [lay] * len(f_)
lfm = [int(i >= 11) for i in range(12) for j in range(32)]
for s, k in SIDES:
    E0 = F(k * .054, 0.) + V((0, ER.y * .45, 0))
    rigid(ellip("KUYANG_Sclera_" + s, E0, ER, SCL, seg=32), "head")
    rigid(keyedx("KUYANG_Iris_" + s, iris_fn(E0), ifs, [IRIS, PUP, CATCH],
                 {"look_x": ({"look_x": 1.}, None, -1), "look_y": ({"look_y": 1.}, None, -1)}, fm=ifm), "head")
    rigid(keyedx("KUYANG_Lid_" + s, lid_fn(E0), wrap(12, 32), [LID, LASH],
                 {"blink": ({"blink": 1.}, (-.4 / .6, 1 / .6), -1)}, fm=lfm, base={"blink": .4}), "head")
    rigid(ellip("KUYANG_Eyebag_" + s, F(k * .054, -.046, .0012), (.024, .004, .0065), EYEBAG, seg=16), "head")
    rigid(ellip("KUYANG_Blush_" + s, F(k * .080, -.058, .0015), (.020, .004, .009), BLUSH, seg=16), "head")
    # alis "khawatir": ujung dalam naik
    rigid(tube("KUYANG_Brow_" + s, [F(k * .026, .060, .004), F(k * .052, .055, .004), F(k * .080, .044, .004)],
               lambda t: .0052 - .002 * abs(t - .5) * 2, BROW, 16, 8, th=lambda t: .0025), "head")

rigid(ellip("KUYANG_Nose", F(0, -.030, .003), (.009, .008, .007), SKIN, seg=16), "head")


def mouth_fn(awkward=0.):
    mw = .016 + .010 * awkward
    out = [F(0, -.090, .0012)]
    for j in range(40):
        t = TAU * j / 40
        x = mw * math.cos(t)
        z = -.090 - .004 * (x / mw) ** 2 * (1 - awkward) + .0035 * awkward * math.sin(3 * math.pi * x / mw)
        z += (.0016 + .0012 * awkward) * math.sin(t)
        out.append(F(x, z, .0012))
    return out


rigid(keyedx("KUYANG_Mouth", mouth_fn, [(0, 1 + (j + 1) % 40, 1 + j) for j in range(40)], MOUTH,
             {"awkward": ({"awkward": 1.}, None, 0)}), "head")

SW_C = F(.112, .070, .010)


def sweat_fn(sweat=0.):
    s = max(.02, sweat)
    out = []
    for i in range(13):
        a = math.pi * i / 12
        rr = math.sin(a) * (.35 + .65 * math.sin(a / 2) ** 1.5)
        for j in range(16):
            b = TAU * j / 16
            out.append(SW_C + V((.012 * rr * math.cos(b), .006 * rr * math.sin(b), .016 * math.cos(a))) * s)
    return out


rigid(keyedx("KUYANG_Sweat", sweat_fn, wrap(12, 16), SWEAT, {"sweat": ({"sweat": 1.}, None, 0)}), "head")

# ---------------------------------------------------------------- rambut hitam panjang
scalp = masked_sphere("KUYANG_Scalp", H + V((0, .004, .006)), (.158, .150, .162), HAIR,
                      keep=lambda d: not (d.y < -.30 and d.z < .50) and d.z > -.45)
rigid(scalp, "head")

out_h = lambda p: (p - H).normalized()
strands = []
# poni: kanan (x<0) panjang menutup mata kanan, kiri pendek di atas alis
for x0, ze in ((-.092, -.010), (-.070, -.026), (-.048, -.020), (-.026, .004), (-.006, .040)):
    P = [F(x0 * .5, .140, .014), F(x0 * .85, .105, .018), F(x0, .060, .024), F(x0 - .012, .020, .030), F(x0 - .018, ze, .028)]
    strands.append(tube("s", P, lambda t: .021 * (1 - t) + .005, HAIR, 24, 8, out=out_h, th=lambda t: .0035))
for x0, ze in ((.016, .070), (.040, .074), (.064, .066), (.088, .052)):
    P = [F(x0 * .5, .142, .014), F(x0 * .85, .110, .018), F(x0 + .006, ze, .016)]
    strands.append(tube("s", P, lambda t: .020 * (1 - t) + .006, HAIR, 16, 8, out=out_h, th=lambda t: .0035))
# helai samping keluar dari lubang tudung, jatuh di depan tudung
for s, k in SIDES:
    for i in range(5):
        dx, dy = .010 * i, .007 * i
        P = [V((k * (.104 + dx * .5), -.092 + dy, H.z + .035)), V((k * (.132 + dx * .6), -.136 + dy * .5, H.z - .05)),
             V((k * (.145 + dx), -.152 + dy * .3, H.z - .16)), V((k * (.140 + dx + .008 * math.sin(i * 2.1)), -.145, H.z - .29)),
             V((k * (.128 + dx), -.128, H.z - .40 - .02 * (i % 3)))]
        strands.append(tube("s", P, lambda t: .022 - .010 * t, HAIR, 32, 8, out=lambda p, k=k: V((k, -.3, 0)), th=lambda t: .0038))
# rambut belakang menjuntai dari bawah tudung
rnd = random.Random(7)
for i in range(13):
    x = -.10 + .0167 * i
    P = [V((x * .9, .055, H.z - .10)), V((x * 1.05, .085, H.z - .20)), V((x * 1.2 + rnd.uniform(-.01, .01), .10, H.z - .34)),
         V((x * 1.25, .095, H.z - .47 - rnd.uniform(0, .05)))]
    strands.append(tube("s", P, lambda t: .024 - .011 * t, HAIR, 28, 8, out=lambda p: V((0, 1, 0)), th=lambda t: .0045))
rigid(join("KUYANG_HairStrands", strands), "head")

# ---------------------------------------------------------------- tudung hoodie (tanpa badan)
HC = H + V((0, .022, .020))
HR = (.182, .180, .194)
A0 = math.radians(57)


def hood_push(d):
    return V((0, .012 * max(0, d.y) * max(0, d.z) ** 2, -.07 * max(0, d.y) ** 1.5 * max(0, -d.z) + .016 * max(0, d.y) * max(0, d.z) ** 2))


hood = masked_sphere("KUYANG_Hood", HC, HR, HOOD, keep=lambda d: not (d.z < -.74 and d.y > -.40), alpha0=A0, na=60, push=hood_push)
mod(hood, "SOLIDIFY", thickness=.012, offset=0)
rigid(hood, "head")


def hood_pt(b, sc=1.):
    d = V((math.sin(A0) * math.cos(b), -math.cos(A0), math.sin(A0) * math.sin(b)))
    return HC + V((d.x * HR[0], d.y * HR[1], d.z * HR[2])) * sc + hood_push(d)


rigid(ringcurve("KUYANG_HoodRim", [hood_pt(TAU * i / 72, 1.0) for i in range(72)], .011, HOOD), "head")
for s, b in (("L", math.radians(-51)), ("R", math.radians(-129))):
    p0 = hood_pt(b) + V((0, -.012, 0))
    P = [p0, p0 + V((0, -.020, -.08)), p0 + V((0, -.016, -.18)), p0 + V((0, -.012, -.26))]
    rigid(join("KUYANG_Drawstring_" + s, [tube("d", P, .0045, STRING, 24, 8),
                                          tube("d", [P[-1] + V((0, 0, .005)), P[-1] + V((0, 0, -.022))], .0058, AGLET, 4, 10)]), "head")

# ---------------------------------------------------------------- headset over-ear
band = [HC + V((math.sin(g) * (HR[0] + .028), .005, math.cos(g) * (HR[2] + .030))) for g in [math.radians(a) for a in range(-82, 83, 8)]]
parts = [tube("h", band, .012, PHONES, 40, 12, out=lambda p: (p - HC).normalized(), th=lambda t: .0075),
         tube("h", [p - (p - HC).normalized() * .008 for p in band[3:-3]], .009, PAD, 30, 10, out=lambda p: (p - HC).normalized(), th=lambda t: .005)]
for s, k in SIDES:
    c = V((k * .214, .025, H.z + .02))
    parts += [ellip("h", c, (.024, .052, .062), PHONES, seg=28),
              ellip("h", c + V((-k * .018, 0, 0)), (.013, .048, .057), PAD, seg=28),
              ellip("h", c + V((k * .020, 0, 0)), (.008, .032, .038), ACC, seg=24)]
rigid(join("KUYANG_Headset", parts), "head")

# ================================================================ leher & organ (clay, tanpa darah)
skin(tube("KUYANG_Neck", [(0, .012, H.z - .09), (0, .012, H.z - .14), (0, .012, H.z - .19)], lambda t: .043 - .006 * t, SKIN, 6, 20),
     ["core", "neck", "head"], 3)
rigid(ellip("KUYANG_NeckCap", (0, .014, H.z - .19), (.037, .037, .026), SKIN, seg=24), "neck")
for s, k in SIDES:
    rigid(ellip("KUYANG_Paru_" + s, (k * .050, .018, 1.115), (.050, .043, .085), LUNG, seg=32,
                rot=Euler((0, math.radians(-k * 10), 0)).to_matrix()), "core")
HC0 = V((.008, -.050, 1.095))
rigid(join("KUYANG_Jantung", [ellip("j", HC0 + V((.019, 0, .012)), (.024, .020, .024), HEART, seg=24),
                              ellip("j", HC0 + V((-.019, 0, .012)), (.024, .020, .024), HEART, seg=24),
                              tube("j", [HC0 + V((0, 0, .010)), HC0 + V((0, 0, -.022)), HC0 + V((0, 0, -.046))],
                                   lambda t: .032 * (1 - t ** 1.2) + .003, HEART, 16, 16, out=lambda p: V((0, -1, 0)),
                                   th=lambda t: .015 * (1 - t) + .003)]), "core")
rigid(ellip("KUYANG_Lambung", (-.036, 0, 1.005), (.046, .032, .030), STOM, seg=24,
            rot=Euler((0, math.radians(20), 0)).to_matrix()), "core")

# usus A: turun, melengkung ke depan, naik, lalu melilit HP
PA = [V((.0, -.005, .995)), A_PTS[0], A_PTS[1], A_PTS[2], A_PTS[3], A_END - PH_UP * .03 + PH_RT * .012, A_END]
skin(tube("KUYANG_UsusA", PA, .019, GUT, 120, 16), ["core", "gutA.1", "gutA.2", "gutA.3", "gutA.4"], 3)
rigid(ringcurve("KUYANG_UsusLilit", [PH_W + PH_RT * math.cos(a) * .045 + PH_N * math.sin(a) * .013 for a in [TAU * i / 40 for i in range(40)]],
                .012, GUT), "phone")

# usus B: gulungan kecil di bawah lambung lalu menjuntai jadi ekor
coil = [V((-.005 + .042 * math.cos(a), .042 * math.sin(a) * .8, .955 - .05 * a / (3 * math.pi))) for a in [3 * math.pi * i / 14 for i in range(15)]]
PB = coil + [V((-.03, .015, .86)), B_PTS[1], V((-.06, .03, .74)), B_PTS[2], V((-.045, .025, .64)), B_PTS[3]]
skin(tube("KUYANG_UsusB", PB, lambda t: .018 - .006 * t, GUT, 200, 16), ["core", "gutB.1", "gutB.2", "gutB.3"], 3)

# ---------------------------------------------------------------- HP
rigid(join("KUYANG_HP", [superq("p", PH_C, (.036, .0048, .075), CASE, PH_R),
                         superq("p", PH_C + PH_N * .0040, (.0335, .0012, .0725), BEZEL, PH_R),
                         superq("p", PH_C + PH_N * .0050, (.031, .0010, .069), SCREEN, PH_R),
                         superq("p", PH_C - PH_N * .0052 + PH_UP * .052 - PH_RT * .017, (.012, .0018, .015), LENS, PH_R, e=.4, seg=24),
                         ellip("p", PH_C - PH_N * .0050 - PH_UP * .010 + PH_RT * .008, (.011, .0012, .011), STICK, seg=20,
                               rot=PH_R)]), "phone")

# ================================================================ pose
store("KUYANG_POSE_Netral")

clear()
aim("gutA.1", (.30, -.60, .75))
aim("gutA.2", (0, -.40, .90))
aim("gutA.3", (-.20, -.30, .90))
aim("gutA.4", (-.55, -.12, .65))
rot("head", x=10, z=-6)
store("KUYANG_POSE_Sembunyi")

clear()
rot("neck", x=4)
rot("head", x=14)
store("KUYANG_POSE_MainHP")
finish("CHR_Kuyang_Introvert.blend")
