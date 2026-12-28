"""Prop lomba balap karung (S09) -> assets/lomba_props/SET_Props_Lomba.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_props_lomba.py
Meter, Z atas, arah lomba ke -Y (garis finis di y = 0, sejajar sumbu X).
Kontrol LOMBA_Root:
  lompat_1/2/3  karung goni kosong melompat sendiri (0 diam di tanah, 1 melenting di udara, -1 mendarat gepeng)
  putus         pita finis putus ditabrak, dua ujungnya menjuntai di tiang
  pita_kibar    pita berkibar kecil (-1..1)
  konfeti       0 = gumpalan di atas garis finis, 1 = menyebar dan jatuh ke tanah
  piala_kilau   kilau emas piala
Tanpa tulisan apa pun (generik)."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("SET_Props_Lomba", "LOMBA_Root", "lomba_props", dict(
    lompat_1=(0., -1., "karung 1 melompat (-1 mendarat gepeng)"), lompat_2=(0., -1., "karung 2 melompat"),
    lompat_3=(0., -1., "karung 3 melompat"), putus=(0., 0., "pita finis putus"), pita_kibar=(0., -1., "pita berkibar"),
    konfeti=(0., 0., "konfeti menyebar & jatuh"), piala_kilau=(0., 0., "kilau piala")))
from char_lib import *

TAU = 2 * math.pi
rnd = random.Random(21)

GONI = mat("MAT_Lomba_Goni", (176, 138, 88), .92, bump=.35, scale=260)
GONI2 = mat("MAT_Lomba_GoniJahitan", (120, 88, 52), .9, bump=.2, scale=200)
TALI = mat("MAT_Lomba_TaliRafia", (230, 60, 50), .6, bump=0)
PITA = mat("MAT_Lomba_PitaMerah", (214, 30, 40), .45, bump=.03, scale=120, coat=.3)
PITA2 = mat("MAT_Lomba_PitaPutih", (246, 244, 238), .5, bump=.03, scale=120)
BAMBU = mat("MAT_Lomba_Bambu", (196, 170, 96), .55, bump=.08, scale=40, coat=.2)
RUAS = mat("MAT_Lomba_RuasBambu", (150, 120, 60), .6, bump=0)
CAT = mat("MAT_Lomba_CatMerahPutih", (214, 30, 40), .5, bump=0)
EMAS = mat("MAT_Lomba_Emas", (230, 176, 60), .22, metal=1, bump=0, coat=.4)
EMAS2 = mat("MAT_Lomba_EmasGelap", (170, 120, 40), .3, metal=1, bump=0)
ALAS = mat("MAT_Lomba_AlasKayu", (70, 40, 26), .45, bump=.04, coat=.5)
drive(EMAS.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", "piala_kilau", lin=(0., 1.2))
EMAS.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = srgb((255, 214, 120))
KONF = [mat("MAT_Lomba_Konfeti_" + n, c, .45, bump=0) for n, c in
        (("Merah", (236, 50, 60)), ("Kuning", (250, 206, 40)), ("Biru", (40, 130, 236)), ("Hijau", (60, 200, 110)), ("Pink", (246, 120, 190)), ("Putih", (250, 250, 250)))]
for m in KONF:
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = m.diffuse_color
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .15

# ================================================================ karung goni kosong x3 (berdiri sendiri, melompat)
NS, NA = 30, 48


def karungv(lompat=0., seed=0):
    r = random.Random(seed)
    ph = [r.uniform(0, TAU) for _ in range(6)]
    up = max(0., lompat)
    dn = max(0., -lompat)
    lift = .34 * up                                  # melenting
    sy = 1 + .18 * up - .30 * dn                     # memanjang saat terbang, gepeng saat mendarat
    sx = 1 - .08 * up + .22 * dn
    vs = []
    for i in range(NS + 1):
        t = i / NS                                   # 0 dasar, 1 mulut karung
        z = .62 * t
        w = .17 + .035 * math.sin(math.pi * min(1, t * 1.2)) - .03 * sm(.80, 1, t) + .025 * sm(.93, 1, t)
        d = .10 + .03 * math.sin(math.pi * min(1, t * 1.2))
        if t < .06:                                  # dasar membulat
            k = t / .06
            w *= .55 + .45 * math.sqrt(k)
            d *= .55 + .45 * math.sqrt(k)
        lean = .05 * math.sin(t * 2.4 + ph[0]) * (1 + up)
        for j in range(NA):
            a = TAU * j / NA
            wob = 1 + .045 * math.sin(a * 5 + ph[1] + t * 7) * t + .03 * math.sin(a * 11 + ph[2]) * sm(.85, 1, t)
            x = w * math.cos(a) * wob * sx
            y = d * math.sin(a) * wob * sx
            # mulut karung: tepi atas bergelombang & sedikit terbuka (kosong)
            zz = z + (.025 * math.sin(a * 3 + ph[3]) + .012 * math.sin(a * 7 + ph[4])) * sm(.9, 1, t)
            vs.append(V((x + lean, y, zz * sy + lift + .02 * up * math.sin(t * math.pi))))
    vs.append(V((0, 0, lift)))                       # titik tengah dasar
    return vs


def karungf():
    fs = wrap(NS, NA)
    c = (NS + 1) * NA
    fs += [(c, (j + 1) % NA, j) for j in range(NA)]
    return fs


KCOL = subcollection("PROP_KarungBalap")
for q, x in enumerate((-.9, 0., .9)):
    n = q + 1
    o = keyed(f"PROP_KarungBalap_{n}", lambda lompat=0., s=n: karungv(lompat, s), karungf(), GONI, {f"lompat_{n}": dict(lompat=1.)})
    sk = o.data.shape_keys.key_blocks[f"lompat_{n}"]
    sk.slider_min = -1
    mod(o, "SOLIDIFY", thickness=.008, offset=-1)
    KCOL.objects.link(o)
    COL.objects.unlink(o)
    o.location = (x, .9 + .25 * q - .2 * (q == 2), 0)
    o.rotation_euler.z = rnd.uniform(-.25, .25)
    o["karung"] = n
    # pola kotak samar seperti bekas cap karung beras (tanpa tulisan)
    patch = keyed(f"PROP_KarungBalap_{n}_Tambalan", lambda lompat=0., s=n: [p + V((0, -.004, 0)) for p in karungv(lompat, s)[(NS // 2 - 4) * NA:(NS // 2 + 5) * NA]],
                  [f_ for f_ in wrap(8, NA) if (f_[0] % NA) in range(NA * 5 // 8, NA * 7 // 8)], GONI2, {f"lompat_{n}": dict(lompat=1.)})
    patch.data.shape_keys.key_blocks[f"lompat_{n}"].slider_min = -1
    mod(patch, "SOLIDIFY", thickness=.003, offset=1)
    KCOL.objects.link(patch)
    COL.objects.unlink(patch)
    patch.parent = o

# ================================================================ pita finis + 2 tiang bambu (garis finis y = 0)
PCOL = subcollection("PROP_PitaFinis")
GAP = 1.6                                            # jarak tiang (x = ±GAP)
ZT = .95


def bambu(n, x):
    parts = [tube("b", [(x, 0, 0), (x, 0, 1.15)], .026, BAMBU, 12, 18)]
    for z in (.25, .55, .85, 1.12):
        parts.append(tube("r", [(x, 0, z - .008), (x, 0, z + .008)], .029, RUAS, 2, 18))
    for i in range(7):                               # lilitan merah-putih ala 17-an
        z0 = .02 + i * .13
        parts.append(tube("c", [(x + .027 * math.cos(a), .027 * math.sin(a), z0 + .02 * a / TAU) for a in [TAU * k / 12 for k in range(13)]], .006, CAT if i % 2 == 0 else PITA2, 24, 6))
    parts.append(ellip("t", (x, 0, 1.16), (.030, .030, .018), BAMBU, seg=16))
    o = join(n, parts)
    PCOL.objects.link(o)
    COL.objects.unlink(o)
    return o


bambu("PROP_PitaFinis_TiangKiri", -GAP)
bambu("PROP_PitaFinis_TiangKanan", GAP)
NU, NV = 64, 3


def pitav(putus=0., pita_kibar=0.):
    """Dua separuh pita (kiri & kanan) yang bertemu di tengah; saat putus tiap separuh menjuntai dari tiangnya."""
    vs = []
    L = 2 * GAP
    H2 = NU // 2
    for half in (0, 1):
        for i in range(H2 + 1):
            u = .5 * i / H2 + .5 * half
            x0 = -GAP + L * u
            z0 = ZT - .05 * math.sin(math.pi * u)
            flut = .02 * pita_kibar * math.sin(u * 18) * math.sin(math.pi * u)
            s_ = u if half == 0 else 1 - u                 # jarak dari tiang (0..0,5)
            side = -1 if half == 0 else 1
            hang = s_ * L * .5 * .55                         # sebagian pita menggulung di simpul
            xh = side * GAP - side * (.03 + .06 * math.sin(hang * 5) * hang)
            zh = max(.015, ZT - .02 - hang)
            yh = -.05 * math.sin(hang * 4)
            x = x0 + (xh - x0) * putus
            z = z0 + (zh - z0) * putus
            wd = V((0, 0, .05)).lerp(V((-side * .045, .012, 0)), putus)   # lebar pita menghadap kamera saat menjuntai
            for j in range(NV + 1):
                v = j / NV - .5
                vs.append(V((x, flut + yh * putus, z)) + wd * v)
    return vs


H2 = NU // 2
ribbon = keyed("PROP_PitaFinis_Pita", pitav, grid(H2, NV) + grid(H2, NV, (H2 + 1) * (NV + 1)), [PITA, PITA2], {"putus": dict(putus=1.), "pita_kibar": dict(pita_kibar=1.)},
               fm=[1 if j in (0, NV - 1) else 0 for h in (0, 1) for i in range(H2) for j in range(NV)])
ribbon.data.shape_keys.key_blocks["pita_kibar"].slider_min = -1
mod(ribbon, "SOLIDIFY", thickness=.003)
PCOL.objects.link(ribbon)
COL.objects.unlink(ribbon)
# simpul pita di tiap tiang
for k in (-1, 1):
    o = ellip(f"PROP_PitaFinis_Simpul_{'L' if k < 0 else 'R'}", (k * GAP, -.012, ZT), (.040, .022, .036), PITA, seg=16)
    PCOL.objects.link(o)
    COL.objects.unlink(o)
# garis finis kapur di tanah
GL = mesh("PROP_GarisFinis_Kapur", [(-GAP, -.04, .002), (GAP, -.04, .002), (GAP, .04, .002), (-GAP, .04, .002)], [(0, 1, 2, 3)], mat("MAT_Lomba_Kapur", (246, 246, 240), .95, bump=.3, scale=400))
PCOL.objects.link(GL)
COL.objects.unlink(GL)

# ================================================================ piala kecil emas (generik, tanpa tulisan)
CCOL = subcollection("PROP_Piala")
PX = 2.6


def lathe(n, prof_, m, seg=48):
    vs = []
    for r, z in prof_:
        for j in range(seg):
            a = TAU * j / seg
            vs.append(V((PX + r * math.cos(a), r * math.sin(a), z)))
    o = mesh(n, vs, wrap(len(prof_) - 1, seg), m)
    normals(o)
    CCOL.objects.link(o)
    COL.objects.unlink(o)
    return o


lathe("PROP_Piala_Alas", [(.001, 0), (.060, 0), (.062, .004), (.062, .046), (.058, .050), (.001, .050)], ALAS)
lathe("PROP_Piala_Kaki", [(.001, .050), (.040, .050), (.042, .056), (.026, .066), (.014, .080), (.012, .110), (.018, .118), (.012, .126), (.014, .140), (.001, .142)], EMAS2)
cup = [(.001, .140), (.020, .140), (.040, .150), (.058, .172), (.068, .200), (.072, .232), (.074, .262), (.078, .270), (.074, .274), (.068, .266), (.064, .240), (.058, .205), (.042, .168), (.001, .160)]
lathe("PROP_Piala_Mangkuk", cup, EMAS)
for k in (1, -1):
    o = tube(f"PROP_Piala_Telinga_{'L' if k > 0 else 'R'}", [(PX + k * .066, 0, .250), (PX + k * .112, 0, .248), (PX + k * .110, 0, .196), (PX + k * .060, 0, .180)], .0075, EMAS, 24, 10)
    CCOL.objects.link(o)
    COL.objects.unlink(o)
o = ellip("PROP_Piala_Medali", (PX, -.070, .214), (.022, .004, .022), EMAS, seg=24)  # medali bundar polos di depan
CCOL.objects.link(o)
COL.objects.unlink(o)

# ================================================================ konfeti (kertas kecil warna-warni)
FCOL = subcollection("FX_Konfeti")
NK = 420
PIECES = []
for i in range(NK):
    a, e = rnd.uniform(0, TAU), rnd.uniform(.2, 1.2)
    PIECES.append(dict(
        c0=V((rnd.gauss(0, .06), rnd.gauss(0, .06), 1.45 + rnd.gauss(0, .05))),
        c1=V((math.cos(a) * rnd.uniform(.2, 1.9), math.sin(a) * rnd.uniform(.2, 1.3), rnd.uniform(.005, .02) if rnd.random() < .55 else rnd.uniform(.1, 1.3))),
        ax=V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(),
        sp=rnd.uniform(2, 9), sz=rnd.uniform(.010, .018), rib=rnd.random() < .25, m=i % len(KONF)))


def konfv(konfeti=0.):
    vs = []
    for p in PIECES:
        c = p["c0"].lerp(p["c1"], konfeti)
        R = Matrix.Rotation(p["sp"] * konfeti + p["m"], 3, p["ax"])
        w, h = (p["sz"] * .35, p["sz"] * 2.4) if p["rib"] else (p["sz"], p["sz"] * .7)
        for dx, dz in ((-w, -h), (w, -h), (w, h), (-w, h)):
            q = R @ V((dx, 0, dz))
            if p["c1"].z < .03:
                q = q.lerp(V((dx, dz, 0)), konfeti)     # rebah datar di tanah
            vs.append(c + q)
    return vs


KF = keyed("FX_Konfeti", konfv, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(NK)], KONF, {"konfeti": dict(konfeti=1.)},
           fm=[p["m"] for p in PIECES])
KF.location = (0, -.1, 0)
FCOL.objects.link(KF)
COL.objects.unlink(KF)
for m in KONF:
    m.use_backface_culling = False

finish("SET_Props_Lomba.blend")
