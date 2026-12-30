"""Deyan untuk video ini = salinan CHR_Deyan_Bonteng + pose geser + gejala kesurupan -> assets/chr_deyan/CHR_Deyan_Siluman.blend. File asli tidak diubah.
Kontrol baru di DEYAN_Root: jempol (0/1 jempol digembok), mata_merah, mie_rambut, mie_mulut, kuah (0..1). Aksi DEYAN_POSE_Geser: 60 frame, bisa diulang."""
import sys, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_siluman import *  # noqa
from mathutils.bvhtree import BVHTree
start(); random.seed(11); C = muat(DEYAN0, "CHR_Deyan_Bonteng")[0]; O = bpy.data.objects; r, rig = O["DEYAN_Root"], O["DEYAN_Rig"]
asal = rig.animation_data.action if rig.animation_data else None
for a in bpy.data.actions: a.use_fake_user = True
with bpy.data.libraries.load(str(DEYAN0), link=False) as (src, dst): dst.actions = [a for a in src.actions if a not in bpy.data.actions]
for a in bpy.data.actions: a.use_fake_user = True
istirahat(rig)
for k, d in dict(jempol="kedua jempol dibungkus plastik dan digembok", mata_merah="mata menyala merah, bagian putih menghitam", mie_rambut="rambut mie tumbuh dari ubun-ubun", mie_mulut="mie keluar dari mulut (pakai mouth_open 0,8+)", kuah="keringat kuah menetes").items(): prop(r, k, 0, d)
LOGAM, EMAS, HITAM = clayb("SD_Logam", (196, 200, 206), .3, .05, metal=.85), clayb("SD_Gembok", (232, 180, 64), .35, .05, metal=.6), clayb("SD_Hitam", (20, 18, 20), .5)
PLASTIK, MIE_, KUAH = trans("SD_Plastik", (206, 230, 246), .55, .10), clayb("SD_Mie", (236, 198, 104), .42, .1), clay("SD_Kuah", (120, 62, 20), .08)

# jempol: kantong plastik + gembok kecil; ujung jempol di (.549, -.104, .738)
for s, k in (("L", 1), ("R", -1)):
    p = V((k * .549, -.098, .738)); G = [T.sph("x", p, (.036, .034, .038), PLASTIK, C, None, 32)]
    G += [T.tor("x", p + V((0, .026, 0)), .024, .005, clayb("SD_Karet", (208, 44, 40), .5), C, (R(90), 0, 0))]
    # gembok menghadap keluar tangan; saat jempol diacungkan (aksi DEYAN_POSE_Jempol) sisi ini menghadap kamera
    q = p + V((k * .040, .024, 0)); G += [T.box("x", q, (.022, .040, .052), EMAS, C, None, .006), T.tor("x", q + V((0, -.022, 0)), .017, .0048, LOGAM, C, (0, R(90), 0)), T.sph("x", q + V((k * .0115, 0, 0)), (.0018, .0060, .0060), HITAM, C, None, 12), T.box("x", q + V((k * .0115, .008, 0)), (.0024, .014, .0040), HITAM, C, None, .0008)]
    o = T.join(G, f"DEYAN_JempolGembok_{s}"); kulit(o, rig, "hand." + s); show_if(o, r, "jempol>0.5")

# mata merah
for nm, kuat in (("Iris", 1.6), ("Pupil", 2.6)):
    b = bsdf(bpy.data.materials["MAT_Deyan_" + nm]); b.inputs["Emission Color"].default_value = (1, .03, .01, 1); drv(b.inputs["Emission Strength"], "default_value", r, f"{kuat}*mata_merah")
b = bsdf(bpy.data.materials["MAT_Deyan_Sclera"])
for i in range(3): drv(b.inputs["Base Color"], "default_value", r, f"{b.inputs['Base Color'].default_value[i]:.4f}*(1-0.97*mata_merah)", i)


def tumbuh(n, garis, kontrol, ayun):
    o, akar, us = tabung(n, garis, MIE_, C); P = [v.co.copy() for v in o.data.vertices]; kulit(o, rig, "head"); o.shape_key_add(name="Basis")
    for v, a in zip(o.data.shape_keys.key_blocks[0].data, akar): v.co = a
    sk = o.shape_key_add(name="Tumbuh")
    for v, p in zip(sk.data, P): v.co = p
    drv(sk, "value", r, kontrol)
    for nm, ex, ax in (("AyunX", f"{kontrol}*sin(frame*0.07)", 0), ("AyunY", f"{kontrol}*sin(frame*0.053+1)", 1)):
        s = o.shape_key_add(name=nm); s.slider_min = -1
        for v, a, u in zip(s.data, akar, us): v.co = a + V((ayun * u ** 1.6 if ax == 0 else 0, ayun * .5 * u ** 1.6 if ax else 0, 0))
        drv(s, "value", r, ex)
    show_if(o, r, f"{kontrol}>0.02")


# rambut mie: dari ubun-ubun, jatuh di luar rambut dan bahu, terbuka di depan wajah
G = []
for i in range(230):
    a = random.uniform(-math.pi, math.pi)
    if abs(a) < R(48): continue
    bw, f, g, q = random.uniform(.88, 1.22), random.uniform(10, 16), random.random() * 6, random.uniform(1.0, 1.09); s, c = math.sin(a), -math.cos(a)
    P = [(.225 * math.sin(R(e)) * s * q, .218 * math.sin(R(e)) * c * q, 1.625 + .185 * math.cos(R(e))) for e in range(18, 91, 9)]
    for j in range(1, 23):
        z = 1.625 + (bw - 1.625) * j / 22; rr = (.225 + 1.25 * max(0, 1.40 - z) ** 1.5) * q; w = .010 * math.sin(z * f + g); P.append((rr * s + w * c, rr * c * (1 if c > 0 else .95) - w * s, z))
    G.append((P, .0095, .0060))
tumbuh("DEYAN_MieRambut", G, "mie_rambut", .05)
G = []
for i, x in enumerate((-.018, -.010, -.002, .006, .014, .020)):
    pj = random.uniform(.36, .62); G.append(([(x, -.132, 1.452), (x * 1.1, -.165, 1.455)] + [(x * (1.2 + .8 * u) + .009 * math.sin(u * 13 + i), -.185 - .25 * u ** .7, 1.44 - pj * u) for u in [j / 14 for j in range(1, 15)]], .0068, .0058))
tumbuh("DEYAN_MieMulut", G, "mie_mulut", .03)

# keringat kuah: jalur basah + tetes berulang
hd = O["DEYAN_Head"]; bv = BVHTree.FromPolygons([v.co for v in hd.data.vertices], [tuple(p.vertices) for p in hd.data.polygons])
def muka(x, z, k): p, nr, *_ = bv.ray_cast(V((x, -1, z)), V((0, 1, 0))); nr = nr if nr.y < 0 else -nr; return p + nr * k  # noqa: E302,E704
J = [(-.118, 1.60, 1.43, 0), (.122, 1.59, 1.42, .4), (-.012, 1.60, 1.53, .7), (-.088, 1.50, 1.40, .55), (.092, 1.50, 1.40, .15)]
o, *_ = tabung("DEYAN_KuahJalur", [([muka(x, a + (b_ - a) * i / 10, .0008) for i in range(11)], .0036, .0030) for x, a, b_, _ in J], KUAH, C); kulit(o, rig, "head"); show_if(o, r, "kuah>0.02")
for i, (x, a, b_, fs) in enumerate(J):
    p0, p1 = muka(x, a, .004), muka(x, b_, .004); o = T.sph(f"DEYAN_KuahTetes{i}", p0, (.0085, .0075, .0115), KUAH, C, None, 20); kulit(o, rig, "head"); o.shape_key_add(name="Basis"); sk = o.shape_key_add(name="Jatuh")
    for v in sk.data: v.co = v.co + (p1 - p0) + V((0, -.004, -.02))
    drv(sk, "value", r, f"fmod(frame/80.0+{fs},1)**1.8"); show_if(o, r, "kuah>0.02")

# ---------- pose geser: setengah jongkok, badan condong ke depan, tangan di lutut, naik-turun di depan layar
def pose(t, f):  # noqa: E302
    B = rig.pose.bones; kaki = {s: B["foot." + s].head.copy() for s in "LR"}; kd = {s: B["foot." + s].matrix.to_3x3().copy() for s in "LR"}
    putar_dunia(rig, "pelvis", x=15 + 7 * t, geser=(0, .10 + .035 * t, -.055 - .13 * t)); putar_dunia(rig, "spine", x=5); putar_dunia(rig, "head", x=-14 - 6 * t, z=4 * math.sin(math.tau * f / 60))
    for s, k in (("L", 1), ("R", -1)):
        dua_ruas(rig, "thigh." + s, "shin." + s, kaki[s] + V((k * .045, 0, 0)), (k * .45, -1, 0)); b = B["foot." + s]; b.matrix = Matrix.Translation(b.head) @ kd[s].to_4x4(); bpy.context.view_layer.update()
        lutut = B["shin." + s].head; dua_ruas(rig, "upperarm." + s, "forearm." + s, lutut + V((k * .10, -.07, .22)), (k * 1, .35, .15)); arah(rig, "hand." + s, (-k * .25, -.55, -.80))


def jempol(t, f):
    """Dua jempol diacungkan ke kamera, sedikit naik-turun bangga."""
    putar_dunia(rig, "head", x=2, z=3 * math.sin(math.tau * f / 60))
    for s, k in (("L", 1), ("R", -1)):
        dua_ruas(rig, "upperarm." + s, "forearm." + s, (k * .36, -.46, 1.17 + .012 * math.sin(math.tau * f / 30)), (k, .2, -.8)); b = rig.pose.bones["hand." + s]; h = b.head.copy()
        # istirahat: jari -Z, jempol -Y, punggung tangan k*X -> jari ke tengah, jempol +Z, punggung tangan ke kamera
        M = Matrix(((0, 0, k), (-k, 0, 0), (0, -1, 0))); b.matrix = Matrix.Translation(h) @ (M @ rig.data.bones["hand." + s].matrix_local.to_3x3()).to_4x4(); bpy.context.view_layer.update()


rekam_geser(rig, "DEYAN_POSE_Geser", pose); rekam_geser(rig, "DEYAN_POSE_Jempol", jempol); istirahat(rig); rig.animation_data.action = asal or bpy.data.actions["DEYAN_POSE_Dompet"]
C.name = "CHR_Deyan_Siluman"; print("QA aksi", [a.name for a in bpy.data.actions]); save(DEYAN)
