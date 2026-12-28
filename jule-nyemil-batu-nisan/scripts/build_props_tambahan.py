"""Prop kecil untuk storyboard: nyamuk (S13), sendok (S14), senter (S26), selimut nisan (S05) -> assets/props/PROP_Tambahan.blend"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_nisan import *  # noqa

start()
# ---- nyamuk: ujung sengat di titik asal, badan di atasnya (+Z). bengkok 0..1
C = newcol("PROP_Nyamuk"); r = empty("NYAMUK_Root", (0, 0, 0), C)
prop(r, "bengkok", 0, "sengat bengkok"); prop(r, "sayap", 0, "kepak sayap -1..1", -1, 1)
H, P_, W, Z = clay("Nyamuk_Badan", (58, 52, 66), .5), clay("Nyamuk_Belang", (226, 222, 214), .6), clay("Nyamuk_Mata", (250, 250, 250), .3), clay("Nyamuk_Pupil", (12, 12, 14), .15, coat=.6)
sph("Nyamuk_Kepala", (0, 0, .062), (.016,) * 3, H, C, r)
sph("Nyamuk_Dada", (0, .022, .076), (.019, .022, .018), H, C, r)
for i in range(4):
    sph(f"Nyamuk_Perut{i}", (0, .046 + i * .015, .074 - i * .006), (.013 - i * .0015, .011, .012 - i * .0013), P_ if i % 2 else H, C, r)
for s in (-1, 1):
    sph(f"Nyamuk_Mata{s}", (s * .010, -.010, .069), (.008,) * 3, W, C, r); sph(f"Nyamuk_Pupil{s}", (s * .011, -.0165, .068), (.0035,) * 3, Z, C, r)
    w = sph(f"Nyamuk_Sayap{s}", (s * .030, .034, .098), (.030, .013, .0015), trans(f"Nyamuk_Sayap{s}", (190, 215, 240), .45), C, r)
    w.rotation_euler = (0, R(-28 * s), R(18 * s)); drv(w, "rotation_euler", r, f"{R(-28 * s)}+{.5 * s}*sayap", 1)
    for k in range(3):
        y = .010 + k * .013
        curve(f"Nyamuk_Kaki{s}{k}", [(s * .012, y, .066), (s * .034, y + (k - 1) * .012, .072), (s * .042, y + (k - 1) * .02, .030), (s * .046, y + (k - 1) * .022, .004)], .0016, H, C, r)
a = curve("Nyamuk_SengatLurus", [(0, 0, .055), (0, 0, .03), (0, 0, 0)], .0022, P_, C, r); show_if(a, r, "bengkok < 0.5")
b = curve("Nyamuk_SengatBengkok", [(0, 0, .055), (0, 0, .03), (0, -.004, .006), (.012, -.012, .010), (.018, -.014, .024), (.010, -.014, .032)], .0022, P_, C, r); show_if(b, r, "bengkok > 0.5")
# ---- sendok: mangkuk di titik asal, gagang ke +Z
C = newcol("PROP_Sendok"); r = empty("SENDOK_Root", (.4, 0, 0), C); L = clay("Sendok_Logam", (214, 218, 226), .22, metal=.9)
nx, ny = 16, 12
vs, fs = [], []
for j in range(ny + 1):
    for i in range(nx):
        q, t = 2 * math.pi * i / nx, j / ny
        vs.append((.4 + .024 * t * math.cos(q), .012 * (1 - t * t), .034 * t * math.sin(q)))
for j in range(ny):
    for i in range(nx):
        fs.append((j * nx + i, j * nx + (i + 1) % nx, (j + 1) * nx + (i + 1) % nx, (j + 1) * nx + i))
o = mesh("Sendok_Mangkuk", vs, fs, L, C, r); o.modifiers.new("Tebal", "SOLIDIFY").thickness = .003
curve("Sendok_Gagang", [(.4, 0, .032), (.4, .006, .06), (.4, .004, .12), (.4, 0, .19)], .0052, L, C, r)
# ---- senter: titik asal di genggaman, sorot ke -Y
C = newcol("PROP_Senter"); r = empty("SENTER_Root", (.8, 0, 0), C); prop(r, "nyala", 1, "senter menyala")
for n, y, rad, d, m in (("Badan", 0, .019, .15, clay("Senter_Badan", (200, 60, 40), .45)), ("Kepala", -.095, .031, .05, clay("Senter_Kepala", (40, 40, 46), .4)), ("Kaca", -.121, .027, .004, clay("Senter_Kaca", (255, 236, 190), .2, emit=6.))):
    cyl("Senter_" + n, (.8, y, 0), rad, d, m, C, (R(90), 0, 0), r).visible_shadow = False
l = lamp("Senter_Sorot", "SPOT", (.8, -.13, 0), (.8, -2, 0), 60, (1, .86, .62), .03, C, r); l.data.spot_size, l.data.spot_blend = R(46), .5; drv(l.data, "energy", r, "60*nyala")
# ---- selimut yang membungkus badan nisan (titik asal di lantai)
C = newcol("PROP_SelimutNisan"); r = empty("SELIMUT_Root", (1.4, 0, 0), C); vs, fs = [], []
for j in range(13):
    for i in range(64):
        q, t = 2 * math.pi * i / 64, j / 12
        k = 1 + .05 * math.sin(q * 7) * (1 - t) + .02 * math.sin(q * 11 + 4 * t)
        vs.append((1.4 + (.36 - .06 * t) * math.cos(q) * k, (.24 - .09 * t) * math.sin(q) * k, .40 * t + .02 * math.sin(q * 3) * t))
for j in range(12):
    for i in range(64):
        fs.append((j * 64 + i, j * 64 + (i + 1) % 64, (j + 1) * 64 + (i + 1) % 64, (j + 1) * 64 + i))
o = mesh("Selimut_Kain", vs, fs, stone("Selimut_Kain", (96, 128, 196), (76, 104, 172), .92, .3, 30), C, r); o.modifiers.new("Tebal", "SOLIDIFY").thickness = .022
save("props/PROP_Tambahan.blend")
