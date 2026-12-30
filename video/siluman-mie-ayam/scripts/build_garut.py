"""Aset kalimat baru: jempol liburan di Garut, papan LIBUR, helai mie dari layar, lampu posko -> assets/props/PROP_Liburan.blend. sh scripts/run.sh build_garut g
Root: GARUT_Root (diorama; JEMPOL1_Root/JEMPOL2_Root anaknya), LIBURL_Root/LIBURR_Root, HELAI_Root (asal di layar, ujung ke -Y), LAMPU_Root (kontrol nyala)."""
import sys, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_siluman import *  # noqa
from lib_rakit import teks as teks_, empty, sph, cyl, box, tor, vas, bantal
start(); random.seed(4); O = bpy.data.objects
KAYU, PUTIH, HITAM, MERAH = clayb("LB_Kayu", (150, 92, 48), .7), clayb("LB_Putih", (240, 236, 224), .7), clay("LB_Hitam", (16, 15, 18), .12), clayb("LB_Merah", (206, 50, 40), .6)
KULIT, KUKU = clayb("LB_Kulit", (222, 160, 118), .62, .12), clay("LB_Kuku", (246, 206, 180), .35)
# ---------- diorama Garut
C = newcol("PROP_LiburanGarut"); r = empty("GARUT_Root", (0, 0, 0), C)
rumput = clayb("LB_Rumput", (104, 156, 66), .85, .3, 14); batu = clayb("LB_Batu", (132, 130, 126), .8, .4, 9); batu2 = clayb("LB_Batu2", (106, 104, 104), .8, .4, 9)
box("GRT_Tanah", (0, 1.4, -.25), (14, 14, .5), rumput, C, r, .05)
air = trans("LB_Air", (110, 205, 214), .62, .06); dasar = clayb("LB_Dasar", (70, 150, 160), .5)
cyl("GRT_Dasar", (0, .1, .006), .80, .02, dasar, C, par=r, seg=48); cyl("GRT_Air", (0, .1, .075), .80, .03, air, C, par=r, seg=48)
for i in range(26):
    a = math.tau * i / 26; q = random.uniform(.10, .15); sph(f"GRT_Batu{i}", (.86 * math.cos(a), .1 + .86 * math.sin(a), .07), (q, q * random.uniform(.8, 1.1), q * .75), batu if i % 3 else batu2, C, r, 24, (0, 0, a))
# gunung: kerucut bergerigi dengan kawah
for j, (x, y, h, w, c) in enumerate(((-2.3, 6.6, 2.5, 2.7, (84, 124, 92)), (1.6, 7.2, 3.1, 3.0, (70, 108, 98)), (4.6, 7.6, 2.2, 2.6, (98, 140, 104)), (-5.2, 7.6, 2.0, 2.6, (98, 140, 104)))):
    vs, fs, n, L = [], [], 40, 12
    for k in range(L + 1):
        u = k / L
        for i in range(n):
            a = math.tau * i / n; rr = w * (1 - u) ** 1.25 + .26 * (1 if u < 1 else .8); rr *= 1 + .07 * math.sin(a * 7 + j) * (1 - u * .5) + .03 * math.sin(a * 13 + 2 * j); vs.append((rr * math.cos(a), rr * math.sin(a), h * u - (.18 if k == L else 0)))
    for k in range(L): fs += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    fs.append(tuple(L * n + i for i in range(n))); g = mesh(f"GRT_Gunung{j}", vs, fs, clayb(f"LB_Gunung{j}", c, .9, .3, 5), C); g.location = (x, y, -.02); pas(g, r) if "pas" in globals() else None; g.parent = r
awan = clay("LB_Awan", (250, 250, 252), .9)
for j, (x, y, z) in enumerate(((-2.2, 6.0, 2.9), (2.9, 6.2, 3.5), (.2, 7.8, 3.9))):
    for k, (dx, s) in enumerate(((-.42, .26), (0, .38), (.44, .28))): sph(f"GRT_Awan{j}{k}", (x + dx, y, z), (s * 1.25, s * .6, s * .8), awan, C, r, 24)
# papan GARUT
for k in (-1, 1): box(f"GRT_Tiang{k}", (.62 + k * .34, 1.32, .52), (.06, .06, 1.04), KAYU, C, r, .008)
box("GRT_Papan", (.62, 1.27, .98), (.98, .05, .44), KAYU, C, r, .02); box("GRT_PapanMuka", (.62, 1.242, .98), (.90, .012, .36), PUTIH, C, r, .008)
HJ = clay("LB_Hijau", (30, 110, 62), .6); teks_("GRT_Teks1", "SELAMAT DATANG DI", (.62, 1.232, 1.085), .062, HJ, C, r); teks_("GRT_Teks2", "GARUT", (.62, 1.232, .945), .215, HJ, C, r)
# koper dan sandal
bantal("GRT_Koper", (-.80, .98, .25), (.36, .17, .42), clayb("LB_Koper", (236, 142, 40), .5), C, r, .28); tor("GRT_KoperPegangan", (-.80, .98, .48), .065, .014, HITAM, C, (R(90), 0, 0), r)
for z in (.17, .33): box(f"GRT_KoperSabuk{z}", (-.80, .98, z), (.372, .182, .022), KAYU, C, r, .004)
box("GRT_KoperStiker", (-.72, .892, .25), (.10, .004, .07), PUTIH, C, r, .002, (0, R(-8), 0)); teks_("GRT_KoperTeks", "CUTI", (-.72, .888, .25), .036, MERAH, C, r, (R(90), R(-8), 0))
# semak
for i, (x, y, s) in enumerate(((-1.5, 1.6, .30), (-1.15, 1.9, .22), (1.7, 1.9, .30), (1.45, 1.3, .18), (-1.7, .7, .18))): sph(f"GRT_Semak{i}", (x, y, s * .6), (s, s * .9, s * .8), clayb("LB_Semak", (52, 122, 54), .9, .5, 20), C, r, 24)
# jempol: kapsul melebar di ujung, kuku di belakang atas, kacamata hitam, senyum; gelas kelapa di tepi
for i, (x, y, rz, sc) in enumerate(((-.24, .02, 10, 1.), (.26, .10, -12, .94)), 1):
    e = empty(f"JEMPOL{i}_Root", (x, y, .02), C, r); e.rotation_euler.z = R(rz); e.scale = (sc,) * 3; n = f"JMP{i}_"
    P = [(0, 0), (.150, .0), (.152, .10), (.146, .18), (.150, .28), (.150, .36), (.138, .43), (.108, .475), (.062, .498), (0, .505)]; b = vas(n + "Badan", (x, y, .02), P, KULIT, C, e, 40); b.scale.y = .80; b.modifiers.new("Halus", "SUBSURF").render_levels = 2; b.modifiers["Halus"].levels = 1
    sph(n + "Kuku", (x, y - .088, .02 + .385), (.088, .040, .080), KUKU, C, e, 32); sph(n + "KukuUjung", (x, y - .092, .02 + .452), (.066, .030, .020), PUTIH, C, e, 24)
    bantal(n + "Handuk", (x, y, .02 + .515), (.20, .15, .045), PUTIH, C, e, .5); bantal(n + "HandukGaris", (x + .055, y, .02 + .517), (.022, .153, .047), clayb("LB_Garis", (70, 140, 200), .7), C, e, .5)
    for k in (-1, 1): sph(n + f"Lensa{k}", (x + k * .052, y - .124, .02 + .262), (.046, .014, .036), HITAM, C, e, 28); cyl(n + f"Gagang{k}", (x + k * .118, y - .070, .02 + .270), .006, .10, HITAM, C, (R(90), 0, R(k * -14)), e, 12)
    cyl(n + "Jembatan", (x, y - .128, .02 + .270), .006, .05, HITAM, C, (0, R(90), 0), e, 12)
    s, *_ = tabung(n + "Senyum", [([(x + .042 * math.cos(R(q)), y - .121 - .006 * math.sin(R(-q)), .02 + .200 + .030 * math.sin(R(q))) for q in range(-165, -14, 15)], .0052, .0052)], HITAM, C); s.data.transform(Matrix.Translation(-V((x, y, .02)))); s.parent = e
    for k in (-1, 1): sph(n + f"Pipi{k}", (x + k * .080, y - .100, .02 + .205), (.017, .008, .012), clay("LB_Pipi", (240, 128, 110), .7), C, e, 16)
sph("GRT_Kelapa", (.66, -.56, .175), (.095, .095, .088), clayb("LB_Kelapa", (92, 150, 60), .6), C, r, 32); cyl("GRT_KelapaAtas", (.66, -.56, .255), .055, .012, PUTIH, C, par=r); cyl("GRT_Sedotan", (.685, -.57, .32), .008, .17, MERAH, C, (R(12), R(16), 0), r, 12)
# uap: gumpalan tembus pandang yang naik berulang
uap = trans("LB_Uap", (255, 255, 255), .06, .9)
for i in range(16):
    a = random.uniform(0, 6.28); q = random.uniform(.1, .62); s = random.uniform(.08, .15); o = sph(f"GRT_Uap{i}", (q * math.cos(a), .15 + q * math.sin(a), .12), (s, s, s * 1.3), uap, C, r, 16); fz = random.random()
    d = o.driver_add("location", 2).driver; d.expression = f"0.12+0.62*fmod(frame/130+{fz:.3f},1)"
    for k in range(3): o.driver_add("scale", k).driver.expression = f"{o.scale[k]:.4f}*(0.4+sin(3.1416*fmod(frame/130+{fz:.3f},1)))"
# ---------- papan LIBUR kecil yang tergantung di tempat jempol
for s, k in (("L", 1), ("R", -1)):
    D = newcol("PROP_Libur" + s); e = empty(f"LIBUR{s}_Root", (0, 0, 0), D)
    sph(f"LBR_Gantungan{s}", (0, 0, 0), (.010, .010, .010), MERAH, D, e, 16)
    for q in (-1, 1): cyl(f"LBR_Tali{s}{q}", (q * .024, 0, -.022), .0022, .064, KAYU, D, (0, R(-q * 48), 0), e, 8)
    box(f"LBR_Papan{s}", (0, 0, -.078), (.150, .010, .072), KAYU, D, e, .004); box(f"LBR_Muka{s}", (0, -.0056, -.078), (.138, .003, .060), PUTIH, D, e, .002); teks_(f"LBR_Teks{s}", "LIBUR", (0, -.0076, -.079), .042, MERAH, D, e)
# ---------- helai mie: 9 helai dari titik asal ke -Y 0,5 m, ujungnya melengkung turun (menepuk bahu)
H = newcol("PROP_HelaiMie"); e = empty("HELAI_Root", (0, 0, 0), H); MIE_ = clayb("LB_Mie", (236, 198, 104), .42, .1); G = []
for i in range(9):
    a, b, f = random.uniform(-.055, .055), random.uniform(-.05, .05), random.uniform(0, 6); pj = random.uniform(.46, .56)
    G.append(([(a * (1 + .4 * math.sin(3 * u)) + .012 * math.sin(u * 11 + f), -pj * u, b * (1 - .5 * u) + .10 * math.sin(math.pi * u) - .13 * u ** 4 + .010 * math.cos(u * 9 + f)) for u in [j / 22 for j in range(23)]], .0125, .0085))
o, *_ = tabung("HELAI_Mie", G, MIE_, H, 10); o.parent = e
# ---------- lampu posko
L = newcol("PROP_LampuPosko"); e = empty("LAMPU_Root", (0, 0, 0), L); prop(e, "nyala", 1, "0 = padam, 1 = menyala")
cyl("LMP_Kabel", (0, 0, .22), .006, .44, HITAM, L, par=e, seg=10); vas("LMP_Kap", (0, 0, -.06), [(.045, .075), (.05, .06), (.17, -.01), (.172, -.018), (.16, -.012), (.04, .055), (0, .06)], clayb("LB_Kap", (40, 92, 78), .4), L, e, 40)
m = clay("LB_Bohlam", (255, 226, 160), .3); b = bsdf(m); b.inputs["Emission Color"].default_value = (1, .72, .34, 1); drv(b.inputs["Emission Strength"], "default_value", e, "7*nyala"); sph("LMP_Bohlam", (0, 0, -.075), (.040, .040, .048), m, L, e, 24)
ld = bpy.data.lights.new("LMP_Cahaya", "POINT"); ld.color, ld.shadow_soft_size = (1, .74, .42), .08; lo = bpy.data.objects.new("LMP_Cahaya", ld); L.objects.link(lo); lo.parent = e; lo.location = (0, 0, -.16); drv(ld, "energy", e, "70*nyala")
save(ROOT / "assets/props/PROP_Liburan.blend")
# ---------- pratinjau
s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 432, 768; s.eevee.taa_render_samples = 16; w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.42, .66, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .6
Q = newcol("QA"); cd = bpy.data.cameras.new("K"); cam = bpy.data.objects.new("K", cd); Q.objects.link(cam); s.camera = cam; lamp("SQ", "SUN", (-3, -4, 6), (0, 0, 0), 3.2, (1, .93, .82), .1, Q)
O["LIBURL_Root"].location = (20, 0, .5); O["LIBURR_Root"].location = (30, 0, 0); O["HELAI_Root"].location = (40, 0, 0); O["LAMPU_Root"].location = (50, 0, 0)
(ROOT / "qa/garut").mkdir(exist_ok=True)
for i, (p, t, l) in enumerate((((-.5, -3.6, 1.35), (.05, .3, .62), 35), ((-.3, -1.8, .75), (0, .1, .3), 50))):
    cam.location = p; cam.rotation_euler = (V(t) - V(p)).to_track_quat("-Z", "Y").to_euler(); cd.lens = l; s.frame_set(40); s.render.filepath = str(ROOT / f"qa/garut/{i}"); bpy.ops.render.render(write_still=True)
print("QA garut")
