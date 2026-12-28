"""33 scene disket-btk -> scenes/shot_Sxx.blend. Run: blender -b --factory-startup -P scripts/build_shots.py -- S01 S02 ... (kosong = semua)
S13 disusun sebelum S12 karena gambar CCTV-nya dipakai di layar monitor S12 (scripts/render_pratinjau.py -- cctv)."""
import random, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_dasar import *  # noqa: F401,F403
KAMAR = "D:/Anim/video/begadang-subuh/assets/SET_kamar_gamer.blend"
KANAN = (0, 0, 90)  # menghadap +X (ke monitor)


def kamar(s):
    t0, t1 = mulai(s, KAMAR); sembunyi("LGT_LED"); energi("LGT_Moon", (t0, 60)); energi("LGT_NightFill", (t0, 14)); return t0, t1
def maneh_kasur(t):
    tokoh("CHR_maneh"); BC.set_fx("MANEH", "jaket", False); ob("MANEH_Root").location = (-1.0, .95, .20); ob("MANEH_Root").rotation_euler.z = R(90)
def meja_kerja(s, x=.72, pr=(), pc=True):
    t0, t1 = mulai(s, "kantor_polisi"); preset(*pr); tokoh("CHR_maneh"); ob("MANEH_Root").location = (x, .55, 0); ob("MANEH_Root").rotation_euler.z = R(90); ob("KursiManeh").location.x = x; return t0, t1
def datar(n, loc, rz): ob(n).location = loc; ob(n).rotation_euler = (R(-90), 0, R(rz))


def S01():
    t0, t1 = kamar("S01"); maneh_kasur(t0); j = pos("ANCHOR_Clock")
    for o in bpy.data.objects:  # jam dinding menempel di siluet rambut
        if o.type == "MESH" and (o.matrix_world.translation - j).length < .25 and max(o.dimensions) < .8: o.hide_render = o.hide_viewport = True
    ambil("PROP_disketbtk", "PROP_hp"); hp = "PROP_hp"
    pose("MANEH", "sit", t0, Spine=(-7, 0, 0), Head=(6, 0, -30)); pose("MANEH", "sit", t1, Spine=(-13, 0, 0), Head=(3, 0, -34)); muka("MANEH", "kaget", t0)
    for t, dx in ((t0, 0), (t1, .02)): k(hp, t, loc=(-.70 + dx, .80, 1.05), rot=(-14, 0, -30))
    layar("HP_Layar", (t0, "hp_chat_1")); ikut("MANEH", "R", hp, (0, .02, .02), t0, t1); ikut("MANEH", "L", "MANEH_Spine", (.10, -.24, .20), t0, t1)
    lampu("LGT_HP", "AREA", (-.70, .76, 1.16), (-.86, .92, 1.38), 2.6, (.55, .75, 1), .10); lampu("LGT_RimS01", "AREA", (-1.7, .2, 2.0), (-1, .9, 1.3), 14, (.4, .55, 1), .6)
    kamera(50, (t0, (-.10, -1.02, 1.34), mata("MANEH", t0), .39, .667), (t1, (-.18, -.80, 1.33), mata("MANEH", t1), .38, .667), f=4)


def S02():
    t0, t1 = kamar("S02"); ambil("PROP_disketbtk", "PROP_hp", "PROP_tangan_maneh"); ob("PROP_hp").location = (0, .6, 1.15); h = ob("PROP_tangan_maneh"); h.location = (.030, .650, 1.085); h.rotation_euler = (R(90), 0, R(180)); PP.pose_tangan("TManeh", "buka")
    for n in ("Lengan", "Manset"): ob(f"TManeh_{n}").data.materials[0] = ob("TManeh_Telapak").data.materials[0]
    layar("HP_Layar", (t0, "hp_chat_1"), (2.90, "hp_chat_2"), (3.98, "hp_chat_3")); lampu("LGT_HP", "AREA", (0, .3, 1.4), (0, .6, 1.2), .6, (.6, .75, 1), .2)
    kamera(100, (t0, (0, .165, 1.241), (0, .5954, 1.241), .5, .62), (t1, (0, .185, 1.241), (0, .5954, 1.241), .5, .62), f=8)


def S03():
    t0, t1 = kamar("S03"); maneh_kasur(t0); ambil("PROP_disketbtk", "PROP_hp"); hp = "PROP_hp"; j = 6.67
    pose("MANEH", "sit", t0, Spine=(-10, 0, 0), Head=(2, 0, 0)); pose("MANEH", "sit", j, Spine=(-4, 0, 0), Head=(8, 0, 0)); pose("MANEH", "sit", j + .16, Spine=(-24, 0, 4), Head=(-12, 0, 6)); pose("MANEH", "sit", j + .5, Spine=(-16, 0, 2), Head=(-4, 0, 3)); pose("MANEH", "sit", t1, Spine=(-18, 0, 0), Head=(-5, 0, -4)); muka("MANEH", "kaget", t0)
    k("MANEH_Root", j, loc=(-1, .95, .20)); k("MANEH_Root", j + .14, loc=(-1.05, .95, .27)); k("MANEH_Root", j + .34, loc=(-1.06, .95, .20))
    k(hp, t0, loc=(-.56, .84, 1.02), rot=(-14, 0, -60)); k(hp, j + .08, loc=(-.55, .84, 1.06), rot=(-14, 0, -60)); k(hp, j + .5, loc=(-.52, .80, .625), rot=(90, 0, -80))
    ikut("MANEH", "R", hp, (0, .02, .02), t0, j + .05); ikut("MANEH", "L", "MANEH_Spine", (.10, -.24, .20), t0, j)
    for t in (j + .22, t1): raih("MANEH", "R", ob("MANEH_Root").location + V3((.40, -.30, 1.02)), t); raih("MANEH", "L", ob("MANEH_Root").location + V3((.34, .44, .92)), t)
    lampu("LGT_HP", "AREA", (-.52, .84, 1.12), (-.86, .95, 1.38), 2.6, (.55, .75, 1), .10); energi("LGT_HP", (t0, 2.6), (j + .15, 2.6), (j + .5, .12)); lampu("LGT_Isi03", "AREA", (.6, 1.6, 1.9), (-.9, .95, 1.35), 9, (.42, .56, 1), .8)
    e = mata("MANEH", t1); kamera(35, (t0, (.10, 1.40, 1.06), e, .56, .667), (t1, (.06, 1.38, 1.05), e, .56, .667), f=2.8, goyang=.004)


def S04():
    t0, t1 = mulai("S04", "kantor_polisi"); ambil("PROP_disketbtk", "PROP_surat", "PROP_hp"); sembunyi("Amplop"); p = V3((1.36, 1.13, .765)); a = C.empty("Balik", p, None, bpy.context.scene.collection)
    ob("PROP_surat").parent = a; ob("PROP_hp").parent = a; ob("PROP_surat").rotation_euler.z = R(-80); h = ob("PROP_hp"); h.rotation_euler = (R(-90), 0, R(-80)); h.location = V3((-.077, -.013, .008)); layar("HP_Layar", (t0, "hp_chat_3")); s = t0 + .42
    k(a, t0 + .22, loc=p, rot=(0, 0, 0)); k(a, s, loc=p + V3((0, 0, .06)), rot=(88, 0, 0)); [ada(o, t0, True) for o in h.children]; [ada(o, s, False) for o in h.children]
    b = ob("Surat_Lembar"); ada(b, t0, False); ada(b, s, True); lembut("CONSTANT"); k(a, s + .02, loc=p + V3((0, 0, .06)), rot=(-88, 0, 0)); lembut("BEZIER"); k(a, s + .04, loc=p + V3((0, 0, .06)), rot=(-80, 0, 0)); k(a, s + .26, loc=p, rot=(0, 0, 0))
    lampu("LGT_Meja", "SPOT", (1.55, 1.5, 1.75), (1.36, 1.1, .76), 60, (1, .76, .46), spot=55); energi("LGT_Meja", (t0, 3), (s, 3), (s + .12, 60)); lampu("LGT_Biru", "AREA", (1, .8, 1.6), (1.36, 1.1, .76), 3, (.45, .62, 1), .5); energi("LGT_Biru", (t0, 3), (s + .1, .4))
    kamera(65, (t0, (1.24, 1.13, 1.80), p, .44, .60), f=5.6)


def S05():
    t0, t1 = mulai("S05", "kantor_polisi"); sembunyi("ARSIP", "Arsip"); lampu("LGT_Sapu", "SPOT", (-1.2, .2, 2.6), (-2.0, 2.4, 1.7), 70, (1, .84, .60), spot=34); energi("LGT_Papan", (t0, 34)); o = ob("LGT_Sapu")
    for t, x in ((t0, -2.05), (t1 - .15, .1)): o.rotation_euler = (V3((x, 2.4, 1.65)) - o.location).to_track_quat("-Z", "Y").to_euler(); o.keyframe_insert("rotation_euler", frame=F(t))
    kamera(35, (t0, (-1.45, -.35, 1.35), (-1.95, 2.36, 1.92), .333, .66), (t1, (-.70, -1.72, 1.38), (-1.95, 2.36, 1.92), .13, .70), f=5.6)


def S06():
    t0, t1 = mulai("S06", "kantor_polisi"); b = ob("Arsip_MapBaru_Pivot"); z = b.location.copy(); j = t0 + .75
    k(b, t0, loc=z + V3((.05, 0, .55)), rot=(8, 14, 12)); k(b, t0 + .3, loc=z + V3((.05, 0, .52)), rot=(8, 14, 12)); k(b, j, loc=z, rot=(0, 0, 4)); k(b, j + .08, loc=z + V3((0, 0, .015)), rot=(0, 2, 4)); k(b, j + .16, loc=z, rot=(0, 0, 4))
    for i in range(10, 17): e = ob(f"Arsip{i}_Pivot"); w = e.location.copy(); k(e, j - .02, loc=w); k(e, j + .05, loc=w - V3((0, 0, .003 * (i - 9)))); k(e, j + .2, loc=w)
    lampu("LGT_Arsip", "SPOT", (-1.3, -.1, 2.4), (-2.3, .75, 1.55), 65, (1, .78, .48), spot=40); lampu("LGT_ArsipRim", "AREA", (-2.0, 1.9, 2.4), (-2.3, .75, 1.6), 14, (.5, .66, 1), .5); q = pos("ARSIP_Root") + V3((0, 0, .40))
    kamera(65, (t0, (-1.18, -.05, 1.16), q, .50, .60), (t1, (-1.18, -.05, 1.34), q, .52, .66), f=4)


def S07():
    t0, t1 = mulai("S07", "kantor_polisi"); tokoh("CHR_maneh"); ambil("PROP_disketbtk", "PROP_surat"); sembunyi("Amplop"); r = ob("MANEH_Root"); r.location = (-1.36, 1.92, 0); r.rotation_euler.z = R(180); s = "PROP_surat"; j = 16.56; ob(s).scale = (.8,) * 3
    pose("MANEH", "idle", t0, Spine=(-2, 0, 0), Head=(-6, 0, 12)); pose("MANEH", "idle", j, Spine=(2, 0, 6), Head=(-4, 0, 18)); pose("MANEH", "idle", j + .5, Spine=(6, 0, 10), Head=(6, 0, 16)); pose("MANEH", "idle", t1, Spine=(0, 0, 4), Head=(-8, 0, 16))
    A0, A1 = V3((-1.04, 2.02, .98)), V3((-.95, 2.335, 1.23)); k(s, t0, loc=A0, rot=(78, 0, 8)); k(s, j - .1, loc=A0, rot=(78, 0, 8)); k(s, j + .5, loc=A1, rot=(90, 0, 0))
    ikut("MANEH", "R", s, (-.05, -.10, -.02), t0, j + .7); raih("MANEH", "R", (-1.10, 2.0, .80), t1 - .1)
    kamera(35, (t0, (-1.02, -.45, 1.52), (-.95, 2.36, 1.68), .64, .68), (t1, (-1.02, .10, 1.50), (-.95, 2.36, 1.68), .64, .68), f=4)


def S08():
    t0, t1 = mulai("S08", "kantor_polisi"); p = ob("PRINTER_Root"); q = p.location.copy(); rnd = random.Random(8); t = t0 + .15; lembut("LINEAR"); k(p, t0, loc=q, rot=(0, 0, 0))
    while t < 20.55: a = 1 if t > 18.2 else .5; k(p, t, loc=q + V3((rnd.uniform(-.006, .006) * a, 0, abs(rnd.uniform(0, .005)) * a)), rot=(0, rnd.uniform(-.9, .9) * a, rnd.uniform(-.8, .8) * a)); t += .05
    k(p, 20.6, loc=q, rot=(0, 0, 0)); s = ob("Printer_KertasKeluar"); w = s.location.copy(); k(s, 18.2, loc=w + V3((0, .12, .0))); k(s, 20.4, loc=w + V3((0, -.03, 0)))
    c = ob("Kopi_Isi"); [k(c, t0 + i * .1, rot=(1.6 * math.sin(i * 2.2), 1.6 * math.cos(i * 1.9), 0)) for i in range(25)]; lampu("LGT_Printer", "SPOT", (.4, .3, 2.5), (.7, 2.1, .95), 60, (1, .82, .56), spot=42)
    kamera(50, (t0, (.72, .02, 1.06), (.72, 2.0, .98), .42, .50), f=5.6)


def S09():
    t0, t1 = mulai("S09", "toko_parkiran"); preset("malam"); ambil("PROP_disketbtk", "PROP_sereal", "PROP_surat", "PROP_tangan_sarung"); sembunyi("Surat_"); b, h, e = "PROP_sereal", "PROP_tangan_sarung", "Amplop_Pivot"; ob("PROP_surat").location = (0, 0, 0); PP.pose_tangan("TSarung", "jepit"); g = ob("TSarung_Lengan"); q = g.copy(); g.users_collection[0].objects.link(q); q.parent = ob(h); bpy.context.view_layer.update(); q.matrix_world = Matrix.Translation(ob(h).matrix_world.to_3x3() @ V3((0, -g.dimensions.y * .85 if g.dimensions.y > .1 else -max(g.dimensions) * .85, 0))) @ g.matrix_world; a0, a1 = V3((3.2, 4.63, 1.15)), V3((3.24, 4.22, .715)); m = 22.6
    k(b, t0, loc=a0, rot=(0, 0, 172)); k(b, m + .25, loc=a0, rot=(0, 0, 172)); k(b, m + 1.15, loc=a1, rot=(0, 0, 164))
    g = lambda z: a0 + V3((0, 0, .29 + z))  # amplop tegak masuk ke mulut kotak
    ob(e).scale = (.72,) * 3
    for t, z in ((t0, .21), (t0 + .25, .20), (t0 + 1.05, -.10)): k(e, t, loc=g(z), rot=(90, 0, 172))
    ada("Amplop_Badan", t0, True); ada("Amplop_Badan", m + .2, False); ada("Amplop_Lidah", t0, True); ada("Amplop_Lidah", m + .2, False); up = V3((.02, .02, .155))
    for t, z in ((t0, .21), (t0 + .25, .20), (t0 + .95, -.03)): k(h, t, loc=g(z) + up, rot=(-90, 0, 0))
    k(h, t0 + 1.35, loc=g(.05) + up, rot=(-90, 0, 0)); k(h, m + .2, loc=a0 + V3((0, .01, .425)), rot=(-90, 0, -8)); k(h, m + 1.15, loc=a1 + V3((0, .01, .425)), rot=(-90, 0, -16)); k(h, m + 1.35, loc=a1 + V3((0, .01, .44)), rot=(-90, 0, -16)); k(h, t1, loc=a1 + V3((.15, .5, .85)), rot=(-80, 0, -16))
    lampu("LGT_Bak", "SPOT", (4.3, 6.2, 3.0), (3.2, 4.4, .95), 170, (1, .80, .54), spot=38); lampu("LGT_BakRim", "AREA", (2.2, 3.6, 2.6), (3.2, 4.4, 1), 30, (.45, .62, 1), .8)
    kamera(55, (t0, (3.62, 5.75, 2.42), a0 + V3((0, 0, .20)), .42, .56), (m + .2, (3.62, 5.75, 2.42), a0 + V3((0, 0, .20)), .42, .56), (m + 1.2, (3.62, 5.62, 2.36), a1 + V3((0, 0, .18)), .42, .56), (t1, (3.62, 5.62, 2.36), a1 + V3((0, 0, .18)), .42, .56), f=4)


def S10():
    t0, t1 = mulai("S10", "toko_parkiran"); preset("siang"); dunia((.42, .55, .72), .8); tokoh("CHR_Pegawai"); ambil("PROP_disketbtk", "PROP_sereal"); r = ob("PEGAWAI_Root"); r.location = (1.42, 5.95, .13); r.rotation_euler.z = R(14); b = "PROP_sereal"; j = 25.55
    pose("PEGAWAI", "idle", t0, Head=(16, 0, 4)); pose("PEGAWAI", "idle", 25.05, Head=(14, 0, 4)); pose("PEGAWAI", "idle", 25.25, Head=(-4, 0, -14), Spine=(-4, 0, 0)); pose("PEGAWAI", "idle", j, Head=(4, 0, 30), Spine=(0, 0, -14)); pose("PEGAWAI", "idle", j + .22, Head=(8, 0, 34), Spine=(8, 0, 26)); pose("PEGAWAI", "idle", t1, Head=(2, 0, 10), Spine=(0, 0, 4))
    h0, h1, h2 = V3((1.44, 5.62, .98)), V3((1.40, 5.66, 1.08)), V3((1.72, 5.86, 1.14)); tg = V3((2.35, 6.35, .72))
    k(b, t0, loc=h0, rot=(-12, 0, 180)); k(b, 25.05, loc=h0, rot=(-12, 0, 176)); k(b, 25.25, loc=h1, rot=(-6, 0, 190)); k(b, j, loc=V3((1.34, 5.62, 1.0)), rot=(-6, 0, 180)); k(b, j + .2, loc=h2, rot=(0, 30, 180))
    lembut("LINEAR")
    for i in range(1, 9): u = i / 8; k(b, j + .2 + .42 * u, loc=h2.lerp(tg, u) + V3((0, 0, 1.15 * u * (1 - u))), rot=(0, 30 + 190 * u, 180 + 60 * u))
    lembut("BEZIER"); ikut("PEGAWAI", "R", b, (.09, 0, .12), t0, j + .2, .1); ikut("PEGAWAI", "L", b, (-.09, 0, .12), t0, j + .1, .1)
    for s, x in (("R", 1.24), ("L", 1.66)): raih("PEGAWAI", s, (x + .1, 5.62, 1.02), j + .5); raih("PEGAWAI", s, (x, 5.80, .82), t1)
    kamera(35, (t0, (1.22, 2.75, 1.32), mata("PEGAWAI", t0), .333, .667), f=5.6)


def S11():
    t0, t1 = mulai("S11", "toko_parkiran"); preset("siang"); dunia((.42, .55, .72), .8); tokoh("CHR_maneh"); ambil("PROP_disketbtk", "PROP_surat"); sembunyi("Amplop"); r = ob("MANEH_Root"); r.location = (2.35, 6.82, .13); ob("PROP_surat").scale = (.62,) * 3
    pose("MANEH", "idle", t0, Spine=(20, 0, 0), Head=(10, 0, 0)); pose("MANEH", "idle", t0 + .7, Spine=(34, 0, 0), Head=(24, 0, 0)); pose("MANEH", "idle", 28.2, Spine=(36, 0, 6), Head=(26, 0, 10)); pose("MANEH", "idle", 28.9, Spine=(38, 0, -5), Head=(24, 0, -8)); pose("MANEH", "idle", 29.5, Spine=(30, 0, 0), Head=(18, 0, -4)); pose("MANEH", "idle", t1, Spine=(28, 0, 0), Head=(16, 0, -4))
    muka("MANEH", "neutral", t0); muka("MANEH", "kaget", 29.4); L = "Tong_Tutup_Pivot"; k(L, t0, rot=(0, 0, 0)); k(L, t0 + .12, rot=(-4, 0, 0)); k(L, t0 + .75, rot=(-100, 0, 0)); c = pos("TONG_Root"); rnd = random.Random(4)
    for i in range(26):
        o = ob(f"Sampah{i}"); a = i * 2.4; q = .16 + .05 * (i % 3) / 2; z = .50 + .10 * (i % 4) / 3
        if i > 15: o.hide_render = o.hide_viewport = True; continue
        w = V3((q * math.cos(a), q * math.sin(a), z)); o.scale = [v * .62 for v in o.scale]; x = V3((w.x * .55, w.y * .55, z + .04)) if i % 2 else w; k(o, 27.3 + .06 * i, loc=x); k(o, 27.7 + .06 * i, loc=w, rot=(rnd.uniform(-90, 90), 0, rnd.uniform(-90, 90)))
    for t, dx, dz in ((t0 + .8, -.10, .80), (27.9, -.02, .70), (28.3, -.13, .72), (28.7, .0, .68), (29.1, -.10, .70)): raih("MANEH", "R", c + V3((dx, .03, dz)), t)
    for t, dx, dz in ((t0 + .8, .15, .86), (27.8, .13, .74), (28.4, .05, .70), (28.9, .14, .74), (29.4, .14, .80), (t1, .14, .80)): raih("MANEH", "L", c + V3((dx, .06, dz)), t)
    s = "PROP_surat"; k(s, 28.95, loc=c + V3((-.09, .0, .58)), rot=(150, 10, 0)); k(s, 29.45, loc=c + V3((-.145, .0, .87)), rot=(200, 6, -8)); k(s, t1, loc=c + V3((-.145, .0, .89)), rot=(200, 4, -6)); ada("Surat_Lembar", t0, False); ada("Surat_Lembar", 28.95, True); ikut("MANEH", "R", s, (-.08, .02, 0), 29.15, t1)
    lampu("LGT_Tong", "AREA", tuple(c + V3((.05, -.12, .55))), tuple(c + V3((0, .15, 1.2))), 1.6, (1, .9, .76), .25); e = mata("MANEH", 28.4)
    kamera(24, (t0, tuple(c + V3((.02, -.10, .30))), e, .56, .64, None, (0, -1, 0)), f=8)


def S12():
    t0, t1 = meja_kerja("S12", .78, ("gelap",)); sembunyi("Monitor_", "CPU_", "Keyboard", "Tuts", "Mouse", "TELEPON", "Telepon"); ambil("PROP_disketbtk", "PROP_monitor_cctv"); m = ob("PROP_monitor_cctv"); m.location = (1.52, .62, .755); m.rotation_euler.z = R(-90)
    layar("CCTV_Layar", (t0, "cctv_layar" if (UI / "cctv_layar.png").exists() else "siaran_0")); [energi(n, (t0, e)) for n, e in (("LGT_Isi", 16), ("LGT_Papan", 20), ("LGT_Rim", 40), ("LGT_LayarCCTV", 12))]; lampu("LGT_Kamera12", "AREA", (-.6, -1.5, 2.1), (.9, .5, 1.2), 22, (.55, .68, .95), 1.0); sembunyi("Lampu_Cahaya")
    for t, x in ((t0, 6), (31.4, 12), (t1, 15)): pose("MANEH", "sit", t, Spine=(x, 0, 0), Head=(-4, 0, 4))
    for i, t in enumerate((t0, 30.9, 31.4, 31.9, t1)): raih("MANEH", "R", (1.30, .47, .90 + .012 * (i % 2)), t); raih("MANEH", "L", (1.16, .80, .82), t); k("CCTV_Kenop0", t, rot=(90, i * 55, 0))
    e = mata("MANEH", 31.4); kamera(45, (t0, (-.52, -1.34, 1.36), e, .40, .667), (t1, (-.36, -1.48, 1.36), e, .38, .667), f=4)


def S13():
    t0, t1 = mulai("S13", "toko_parkiran"); preset("malam"); sembunyi("Pikap"); ambil("VEH_disketbtk", "VEH_jip"); tokoh("CHR_Pelaku"); j = ob("VEH_jip"); BC.apply_pose("PELAKU", "idle"); b = 35.08
    k(j, t0, loc=(-.75, -5.2, 0), rot=(0, 0, 180)); k(j, t0 + 1.55, loc=(-.75, 2.1, 0), rot=(0, 0, 180)); P = "PELAKU_Root"; ob(P).rotation_euler.z = R(205); ada_ = [o for o in ob(P).children_recursive if o.type == "MESH"]
    for o in ada_: ada(o, t0, False); ada(o, t0 + 1.7, True)
    k(P, t0 + 1.7, loc=(-1.95, 1.2, 0)); k(P, b, loc=(-2.25, 2.35, 0))
    for i in range(8): s = 1 if i % 2 else -1; t = t0 + 1.7 + i * .11; k("PELAKU_Leg_L", t, rot=(18 * s, 0, 0)); k("PELAKU_Leg_R", t, rot=(-18 * s, 0, 0))
    for n in ("PELAKU_Leg_L", "PELAKU_Leg_R"): k(n, b, rot=(6 if n.endswith("L") else -6, 0, 0))
    for o in j.children_recursive:
        if "Ban" in o.name or "Velg" in o.name: pass
    lampu("LGT_CCTV", "AREA", (-.8, 6.4, 4.8), (-1.4, 1.8, .6), 330, (.82, .92, .88), 2.0); lampu("LGT_JipRim", "SPOT", (-5.5, -2.5, 4.5), (-1.2, 1.8, .7), 700, (.7, .85, 1), spot=60)
    T = (-.75, 1.9, .9); K = (.35, 6.1, 5.0); o = kamera(28, (t0, K, T, .36, .58), (b, K, T, .34, .58), (b + .45, K, (-2.25, 2.35, 1.05), .66, .64, 34), (t1, K, (-2.25, 2.35, 1.05), .66, .64, 35), f=8)
    m = bpy.data.materials.new("LapisanCCTV"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(UI / "cctv_lapisan.png")); em, tr, mx, ou = (nt.nodes.new(f"ShaderNode{x}") for x in ("Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    nt.links.new(im.outputs[0], em.inputs[0]); nt.links.new(im.outputs[1], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0]); C.set_blended(m)
    p = C.plane("Lapisan_CCTV", (0, 0, -.5), (1, 1), m, bpy.context.scene.collection); p.parent = o
    for t, L in ((t0, 28), (b, 28), (b + .45, 34), (t1, 35)): h = .5 * 36 / L; k(p, t, sc=(h * .5625, h, 1))


def S14():
    t0, t1 = mulai("S14", "percetakan"); tokoh("CHR_maneh"); r = ob("MANEH_Root"); r.location = (1.78, -.30, 0); g = next(m for m in bpy.data.materials if m.name.startswith("IMG_KoranJalan")).node_tree.nodes["GERAK"].inputs["Location"]; lembut("LINEAR")
    for t, y in ((t0, 0), (t1, 7)): g.default_value = (0, y, 0); g.keyframe_insert("default_value", frame=F(t))
    for o in bpy.data.objects:
        if o.name.startswith("Rol_") and o.name.endswith("_Pivot"): k(o, t0, rot=(0, 0, 0)); k(o, t1, rot=(-1500, 0, 0))
    lembut("BEZIER"); K = pos("KORAN_Root"); T = lambda x, y: K + V3((x, y, .05))
    pose("MANEH", "idle", t0, Spine=(20, 0, 0), Head=(24, 0, 0)); pose("MANEH", "idle", t1, Spine=(24, 0, 0), Head=(26, 0, 0)); raih("MANEH", "L", T(.16, .16), t0); raih("MANEH", "L", T(.16, .16), t1)
    for t, x, y in ((t0, -.14, .20), (39.0, -.14, .20), (39.6, -.13, .02), (39.8, -.05, .18), (40.4, -.05, .09), (t1, -.05, .09)): raih("MANEH", "R", T(x, y), t)
    lampu("LGT_Koran", "SPOT", (1.4, -1.8, 2.5), tuple(K), 60, (1, .82, .56), spot=50)
    kamera(28, (t0, (.42, -2.35, 1.02), (-.05, .7, 1.0), .56, .62), (38.4, (.50, -2.30, 1.02), (-.05, .7, 1.0), .54, .62), (39.5, (1.42, -2.02, 1.18), mata("MANEH", 39.6), .60, .70), (t1, (1.50, -1.92, 1.18), mata("MANEH", t1), .60, .70), f=5.6)


def S15():
    t0, t1 = mulai("S15", "kantor_polisi"); ambil("PROP_disketbtk", "PROP_koran"); sembunyi("Koran_"); p = V3((1.36, 1.13, .757)); r = ob("PROP_koran"); r.rotation_euler.z = R(-90); r.location = p + V3((0, .55, 0)); layar("IklanDekat_Lembar", (t0, "iklan_dekat"), *[(41.62 + i * .06, f"iklan_lingkar_{i:02d}") for i in range(1, 12)], (42.34, "iklan_dekat_lingkar")); q = "Pena_Pivot"
    k(q, t0, loc=(.72, -.05, .03), rot=(38, 0, 40)); lembut("LINEAR")
    for i in range(13): a = R(20 - i * 30); k(q, 41.62 + i * .06, loc=(.55 + .098 * math.cos(a), .040 * math.sin(a) - .001, .006), rot=(38, 0, 40))
    lembut("BEZIER"); k(q, t1 - .1, loc=(.66, -.035, .02), rot=(38, 0, 40)); lampu("LGT_Iklan", "SPOT", (1.6, 1.5, 1.7), tuple(p), 34, (1, .82, .56), spot=50)
    kamera(90, (t0, (1.25, 1.13, 1.83), p, .47, .62), f=8)


def S16():
    t0, t1 = meja_kerja("S16", .74); ambil("PROP_disketbtk", "PROP_koran"); sembunyi("Iklan", "Pena", "Koran_Lapis"); c = "PROP_koran"; [energi(n, (t0, e)) for n, e in (("LGT_Isi", 7), ("LGT_Papan", 40), ("LGT_Rim", 20))]
    pose("MANEH", "sit", t0, Spine=(6, 0, 0), Head=(10, 0, 0)); pose("MANEH", "sit", 43.5, Spine=(0, 0, 0), Head=(3, 0, 0)); pose("MANEH", "sit", 43.95, Spine=(0, 0, -3), Head=(2, 0, -26)); pose("MANEH", "sit", t1, Spine=(0, 0, -3), Head=(4, 0, -29))
    k(c, t0, loc=(1.14, .55, .96), rot=(62, 0, -90)); k(c, 43.45, loc=(1.16, .55, .80), rot=(12, 0, -90)); ikut("MANEH", "R", c, (.17, -.10, 0), t0, 43.5); ikut("MANEH", "L", c, (-.17, -.10, 0), t0, 43.5)
    lampu("LGT_Separuh", "SPOT", (1.90, .80, 1.80), (.88, .52, 1.36), 34, (1, .74, .44), spot=45); e = mata("MANEH", 43.95); kamera(85, (t0, (1.80, -1.05, 1.27), e, .382, .667), (t1, (1.72, -.90, 1.27), e, .382, .667), f=2.8)


def S17():
    t0, t1 = meja_kerja("S17", .74, ("siang",)); layar("Monitor_Layar", (t0, "pc_kosong"));  # disket belum datang
    sembunyi("Lampu_Cahaya"); ob("TELEPON_Root").location = (1.27, .16, .755); ob("TELEPON_Root").rotation_euler.z = R(-60); c = ob("KALENDER_Root"); c.location = (1.54, -.08, .765); c.rotation_euler = (R(-8), 0, R(-32)); w = {i: ob(f"Kalender_Lembar{i}_Pivot").location.copy() for i in (0, 1)}
    for i, t in ((0, 46.68), (1, 47.70)): n = f"Kalender_Lembar{i}_Pivot"; k(n, t - .05, loc=w[i], rot=(0, 0, 0)); k(n, t + .15, loc=w[i], rot=(-70, 0, 8)); k(n, t + .55, loc=w[i] + V3((.05, -.28, -.42)), rot=(-95, 20, 30)); o = next(x for x in ob(n).children); ada(o, t0, True); ada(o, t + .56, False)
    J = next(m for m in bpy.data.materials if "LangitJendela" in m.name).node_tree.nodes; em = next(n for n in J if n.type == "EMISSION"); t = t0; i = 0
    while t <= t1:
        sg = i % 2 == 0; energi("LGT_Siang", (t, 95 if sg else 3)); energi("LGT_Isi", (t, 22 if sg else 5)); energi("LGT_Papan", (t, 30 if sg else 14)); em.inputs[0].default_value = (*((.62, .70, .80) if sg else (.03, .06, .15)), 1); em.inputs[1].default_value = 1.5 if sg else .6
        for q in (0, 1): em.inputs[q].keyframe_insert("default_value", frame=F(t))
        t += .55; i += 1
    for t, a, b in ((t0, 4, 0), (46.2, 6, -8), (47.2, 12, 6), (48.3, 16, -4), (t1, 20, 2)): pose("MANEH", "sit", t, Spine=(a, 0, 0), Head=(a * .5, 0, b)); raih("MANEH", "R", (1.13, .40, .80), t); raih("MANEH", "L", (1.13, .72, .80), t)
    kamera(35, (t0, (-.62, -1.98, 2.12), mata("MANEH", 47.2), .29, .64), f=8)


def S18():
    t0, t1 = mulai("S18", "stasiun_tv"); p = "PAKET_Root"; lembut("LINEAR"); k(p, t0, loc=(-.35, 2.6, .73), rot=(0, 0, 8)); lembut("BEZIER"); k(p, 51.9, loc=(-.35, -.75, .73), rot=(0, 0, 4)); k(p, t1, loc=(-.35, -.85, .73), rot=(0, 0, 4)); lembut("LINEAR")
    for i in range(13): o = ob(f"Ban_Alur{i}"); y = o.location.y; k(o, t0, loc=(-.35, y, .732)); k(o, 51.9, loc=(-.35, y - .43, .732))
    kamera(28, (t0, (.22, -1.75, 1.02), (-.35, .4, .95), .42, .55), (t1, (.30, -2.55, 1.00), (-.35, -.85, .84), .40, .52), f=5.6)


def S19():
    t0, t1 = mulai("S19", "stasiun_tv"); ambil("PROP_disketbtk", "PROP_disket"); p = V3((-.35, -.85, .73)); ob("PAKET_Root").location = p; ob("PAKET_Root").rotation_euler.z = 0; sembunyi("Paket_Lakban"); datar("PROP_disket", p + V3((.0, -.045, .135)), 0); ob("PROP_disket").rotation_euler.z = R(9)
    C.rbox("Alas_Disket", tuple(p + V3((0, 0, .06))), (.33, .33, .13), C.make_clay_mat("DB_KertasAlas", (.42, .36, .27), .9, 0), bpy.context.scene.collection, None, .03)
    for n, d in (("Kiri", 0), ("Kanan", 0), ("Depan", .12), ("Belakang", .18)): o = ob(f"Paket_Lidah{n}_Pivot"); g = o["buka_deg"]; ax = lambda a: (a, 0, 0) if n in ("Depan", "Belakang") else (0, a, 0); k(o, t0 + d, rot=ax(g * .12)); k(o, t0 + .55 + d, rot=ax(g)); k(o, t0 + .75 + d, rot=ax(g * .94))
    lampu("LGT_Disket", "SPOT", (.1, -1.3, 2.3), tuple(p + V3((0, 0, .13))), 55, (1, .88, .70), spot=26); q = p + V3((0, 0, .14)); kamera(65, (t0, tuple(q + V3((0, -.12, 1.12))), q, .46, .60), (53.6, tuple(q + V3((0, -.12, 1.12))), q, .46, .60), (t1, tuple(q + V3((0, -.075, .70))), q, .46, .60), f=5.6)


def S20():
    t0, t1 = mulai("S20", "kantor_polisi"); sembunyi("TELEPON", "Telepon", "CPU_LampuDisket"); ambil("PROP_disketbtk", "PROP_disket", "PROP_tangan_maneh"); s = pos("ANCHOR_SlotDisket"); PP.pose_tangan("TManeh", "jepit"); d = ob("PROP_disket"); d.rotation_mode = "XYZ"; d.rotation_euler = Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))).to_euler(); h = "PROP_tangan_maneh"; ob(h).rotation_euler = (0, 0, R(-90)); j = 55.85
    for t, x in ((t0, -.10), (55.15, -.040), (j - .1, .072), (j, .096), (t1, .096)): k(d, t, loc=s + V3((x, 0, 0)))
    for t, x in ((t0, -.10), (55.15, -.040), (j - .1, .072), (j, .096), (j + .2, .085), (t1, -.08)): k(h, t, loc=s + V3((x - .187, .002, .018)))
    m = C.make_emit_mat("LampuDisketNyala", (.25, 1, .4), 12); o = C.box("LED_Disket", (0, 0, 0), (.004, .010, .005), m, bpy.context.scene.collection, None, 0); o.location = s + V3((-.003, .040, -.015)); ada(o, t0, False)
    for i in range(7): ada(o, j + .05 + i * .12, i % 2 == 0)
    lampu("LGT_Slot", "SPOT", tuple(s + V3((-.7, -.6, .8))), tuple(s + V3((-.05, 0, 0))), 26, (1, .84, .62), spot=30); lampu("LGT_SlotRim", "AREA", tuple(s + V3((-.3, .5, .35))), tuple(s), 3, (.5, .7, 1), .2)
    kamera(100, (t0, tuple(s + V3((-.36, -.72, .30))), s + V3((-.02, 0, 0)), .52, .64), f=8)


def S21():
    t0, t1 = mulai("S21", "kantor_polisi"); sembunyi("KursiManeh"); layar("Monitor_Layar", (t0, "pc_ikon"), (58.2, "pc_pilih")); T = (1.45, .679, 1.055); kamera(58, (t0, (.27, .679, 1.055), T, .46, .62), f=8)


def S22():
    t0, t1 = meja_kerja("S22", .82); layar("Monitor_Layar", (t0, "pc_pilih"), (59.75, "pc_kosong")); lampu("LGT_LayarPC", "AREA", (1.36, .66, 1.06), (.95, .55, 1.25), 3, (.72, .86, 1), .3); energi("LGT_LayarPC", (t0, 3), (59.7, 3), (59.85, 6)); energi("LGT_Isi", (t0, 7)); energi("LGT_Papan", (t0, 30))
    for t, a, b in ((t0, 4, 2), (59.5, 11, 0), (t1, 14, -2)): pose("MANEH", "sit", t, Spine=(a, 0, 0), Head=(b, 0, 0)); raih("MANEH", "L", (1.16, .78, .82), t)
    for t, z in ((t0, .835), (59.62, .835), (59.70, .825), (59.80, .835), (t1, .835)): raih("MANEH", "R", (1.27, .36, z), t)
    e = mata("MANEH", t1); kamera(50, (t0, (1.74, -1.02, 1.28), e, .46, .667), (t1, (1.68, -.86, 1.28), e, .48, .667), f=2.8)


def S23():
    t0, t1 = mulai("S23", "kantor_polisi"); sembunyi("KursiManeh"); n = [(t0, "pc_kosong"), (61.79, "pc_tes"), (62.05, "pc_tes_b"), (62.30, "pc_tes"), (62.55, "pc_tes_b")]; layar("Monitor_Layar", *n); T = (1.45, .648, 1.043); kamera(85, (t0, (.32, .648, 1.043), T, .48, .62), f=8)


def S24():
    t0, t1 = meja_kerja("S24", .74); ambil("PROP_disketbtk", "PROP_disket", "PROP_tangan_maneh"); sembunyi("TELEPON", "Telepon"); PP.pose_tangan("TManeh", "jepit"); d, h = "PROP_disket", "PROP_tangan_maneh"; p = V3((1.16, .12, 1.12)); pose("MANEH", "sit", t0, Spine=(6, 0, -8), Head=(4, 0, -28)); pose("MANEH", "sit", t1, Spine=(8, 0, -8), Head=(6, 0, -28))
    g = C.empty("Genggam", p, None, bpy.context.scene.collection); ob(d).parent = g; ob(h).parent = g; ob(d).location = (0, 0, 0); ob(h).location = (-.006, .022, -.105); ob(h).rotation_euler = (R(84), 0, R(180))
    for t, a in ((t0, 8), (63.30, 18), (63.72, 190), (t1, 200)): k(g, t, rot=(-6, 0, a))
    lampu("LGT_Label", "SPOT", (1.5, -.5, 1.9), tuple(p + V3((0, 0, .05))), 16, (1, .82, .58), spot=26); T = p + V3((0, 0, .055)); kamera(85, (t0, (1.34, -.46, 1.02), T, .60, .64), (t1, (1.26, -.48, 1.02), T, .60, .64), f=4)


def S25():
    t0, t1 = mulai("S25", "perpustakaan"); ambil("PROP_disketbtk", "PROP_tangan_sarung"); PP.pose_tangan("TSarung", "jepit"); a, h, L = "Kartu_Dicabut_Pivot", "PROP_tangan_sarung", "Katalog_LaciBuka_Pivot"; p = pos(a); w = ob(a).matrix_world.copy(); ob(a).parent = None; ob(a).matrix_world = w; l = p.copy(); y = ob(L).location.copy(); up = V3((.0, .02, .20)); A1, A2 = V3((0, -.02, .16)), V3((.05, -.06, .24)); j = 66.05
    k(h, t0, loc=p + up + V3((.12, -.02, .16)), rot=(-90, 0, 0)); k(h, t0 + .45, loc=p + up, rot=(-90, 0, 0))
    for t, q in ((t0 + .5, V3()), (65.75, A1), (66.35, A2)): k(a, t, loc=l + q); k(h, t, loc=p + up + q, rot=(-90, 0, 0))
    k(L, j + .2, loc=y); k(L, j + .85, loc=y + V3((0, .30, 0))); k(L, j + .92, loc=y + V3((0, .294, 0)))
    kamera(50, (t0, (-3.22, -1.42, 1.86), p + V3((0, 0, .06)), .42, .52), f=5.6)


def S26():
    t0, t1 = meja_kerja("S26", .74); layar("Monitor_Layar", (t0, "pc_tes")); energi("LGT_Isi", (t0, 20)); energi("LGT_Rim", (t0, 40)); lampu("LGT_Wajah26", "AREA", (1.38, .60, 1.12), (.95, .52, 1.3), 2.5, (.72, .86, 1), .3); m = 68.25
    for t, a, b in ((t0, 2, 4), (m, 10, 4), (m + .25, 9, -2), (t1, 11, -3)): pose("MANEH", "sit", t, Spine=(a, 0, 0), Head=(b, 0, 4)); raih("MANEH", "L", (1.14, .80, .82), t)
    for t, x in ((t0, 1.06), (m, 1.24), (t1, 1.23)): raih("MANEH", "R", (x, .49, .88), t)
    muka("MANEH", "neutral", t0); e = mata("MANEH", m); kamera(50, (t0, (.12, -1.62, 1.40), e, .35, .667), f=4)


def S27():
    t0, t1 = mulai("S27", "kantor_polisi"); sembunyi("KursiManeh"); ambil("PROP_disketbtk", "PROP_file_kertas"); layar("Monitor_Layar", (t0, "pc_ikon")); layar("FileKertas_Belakang", (t0, "catatan_kosong"), (73.61, "catatan_dennis")); r, v = "PROP_file_kertas", "FileKertas_Pivot"; Q = V3((1.02, .60, .93))
    k(r, t0, loc=(1.43, .679, 1.045), rot=(0, 0, -90), sc=.12); k(r, 70.9, loc=Q, rot=(0, 0, -108), sc=1); k(v, 70.9, rot=(0, 0, 0)); k(v, 71.95, rot=(0, 0, 180)); k(v, t1, rot=(0, 0, 184)); [energi(n, (t0, 10)) for n in ("LGT_Isi", "LGT_Papan")]
    lampu("LGT_Kertas", "AREA", (.35, .95, 1.55), tuple(Q + V3((0, 0, .13))), 5, (1, .88, .68), .4); energi("LGT_Kertas", (t0, 4), (73.55, 4), (73.75, 7)); T = Q + V3((0, 0, .125)); S = V3((1.44, .679, 1.06))
    kamera(65, (t0, (.36, .50, 1.13), S, .45, .62), (70.9, (.27, .36, 1.12), T, .47, .62), (t1, (.31, .28, 1.12), T, .47, .60), f=5.6)


def S28():
    t0, t1 = mulai("S28", "perpustakaan"); b = "BukuKunci_Pivot"; l = ob(b).location.copy(); B = pos(b); j = t0 + .25; z = V3((0, -.42, .02))
    k(b, j, loc=l, rot=(0, 0, 0)); k(b, j + .55, loc=l + z, rot=(0, 0, 0)); k(b, j + 1.0, loc=l + z, rot=(0, 0, 180))
    for n, g in (("Kiri", 1), ("Kanan", -1)): k(f"BukuKunci_Sampul{n}_Pivot", j + .95, rot=(0, 0, 0)); k(f"BukuKunci_Sampul{n}_Pivot", j + 1.5, rot=(0, 0, 72 * g))
    lampu("LGT_BukuDepan", "SPOT", (.6, -1.2, 2.2), tuple(B + V3((0, -.4, .15))), 34, (1, .82, .54), spot=24); T = B + V3((0, -.36, .15)); kamera(35, (t0, (-.62, -.95, 1.02), T, .58, .66), (t1, (-.22, -.98, 1.04), T, .56, .66), f=4)


def S29():
    t0, t1 = mulai("S29", "ruang_serbaguna"); layar("Monitor_Layar", (t0, "pc_kosong")); energi("LGT_Layar", (t0, 60)); energi("LGT_Ujung", (t0, 110)); kamera(24, (t0, (.12, -1.55, 1.42), (-.60, 7.1, 1.05), .43, .60), (t1, (-.10, 2.9, 1.36), (-.60, 7.1, 1.05), .40, .60), f=5.6)


def S30():
    t0, t1 = mulai("S30", "rumah_jalan"); ambil("VEH_disketbtk", "VEH_dasbor"); d = ob("VEH_dasbor"); d.location = (-2.4, -5.4, 0); d.rotation_euler.z = R(180 - 20); bpy.context.view_layer.update(); K = d.matrix_world @ V3((-.30, .55, 1.26)); J = pos("JIP_Root") + V3((0, 0, 1.0)); A0 = V3((-1.0, 5.7, 1.9))
    kamera(35, (t0, K, A0, .45, .62), (80.9, K, A0, .42, .62), (82.45, K, J, .40, .58), (t1, K, J, .40, .58), f=8, goyang=.003)


def S31():
    t0, t1 = mulai("S31", None, (.004, .006, .012)); ambil("PROP_disketbtk", "PROP_dna"); r = ob("PROP_dna"); r.location = (0, 0, 0); r.rotation_euler = (0, R(16), 0); j = 84.84
    for s, x, a in (("A", -.36, 0), ("B", .36, 40)): g = f"DNA_{s}_Pivot"; k(g, t0, loc=(x, 0, 0), rot=(0, 0, a)); k(g, j, loc=(x * .47, 0, 0), rot=(0, 0, a + 70)); k(g, t1, loc=(x * .47, 0, 0), rot=(0, 0, a + 88))
    for m in bpy.data.materials:
        if "TanggaCocok" in m.name:
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (1, .70, .28, 1)
            for t, e in ((t0, 0), (j - .1, 0), (j + .12, 5), (t1, 3.4)): b.inputs["Emission Strength"].default_value = e; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=F(t))
    lampu("LGT_D1", "AREA", (-1.6, -1.6, 2.2), (0, 0, .8), 70, (.62, .82, 1), .8); lampu("LGT_D2", "AREA", (1.6, 1.0, 1.6), (0, 0, .8), 60, (1, .74, .46), .6); lampu("LGT_D3", "AREA", (0, -2.4, .4), (0, 0, .8), 14, (.8, .88, 1), .8); T = (.22, 0, .80)
    kamera(100, (t0, (-.55, -2.85, .95), T, .50, .62), (t1, (.35, -2.75, .95), T, .50, .62), f=8)


def S32():
    t0, t1 = mulai("S32", "rumah_jalan"); preset("sirene"); dunia((.022, .027, .055), .9); energi("LGT_Senja", (t0, .15)); energi("LGT_Langit", (t0, 60)); j = ob("JIP_Root"); j.location = (4.1, -2.9, .01); j.rotation_euler.z = R(118); tokoh("CHR_Pelaku", "CHR_Polisi1", "CHR_Polisi2"); a = 86.95
    for n, x, y in (("PELAKU", .1, -3.45), ("POLISI1", -.56, -3.30), ("POLISI2", .76, -3.30)): o = ob(f"{n}_Root"); o.location = (x, y, .01); o.rotation_euler.z = R(180)
    BC.apply_pose("PELAKU", "idle", F(t0)); BC.apply_pose("PELAKU", "idle", F(86.35)); BC.apply_pose("PELAKU", "borgol", F(a)); BC.apply_pose("PELAKU", "borgol", F(t1))
    for n, s, g in (("POLISI1", "R", -.18), ("POLISI2", "L", .20)): pose(n, "idle", t0, Head=(4, 0, 12 if g < 0 else -12)); [raih(n, s, (.1 + g, -3.42, 1.02), t) for t in (t0, 86.4, a, t1)]
    t = t0; i = 0
    while t < t1: energi("LGT_SireneMerah", (t, 1300 if i % 2 else 100)); energi("LGT_SireneBiru", (t, 100 if i % 2 else 750)); t += .28; i += 1
    T = (.1, -3.45, 1.12); kamera(50, (t0, (.95, -7.2, .62), T, .46, .60), (t1, (1.05, -8.1, .60), T, .44, .60), f=5.6)


def S33():
    t0, t1 = mulai("S33", "kantor_polisi"); sembunyi("TELEPON", "Telepon", "KursiManeh"); tokoh("CHR_maneh"); ambil("PROP_disketbtk", "PROP_hp"); ob("MANEH_Root").location = (.74, -.62, 0); h = ob("PROP_hp"); h.location = (1.24, -.24, .765); h.rotation_euler = (R(-14), 0, R(-8)); h.scale = (1.35,) * 3; n = 88.75
    layar("HP_Layar", (t0, "hp_notif_baru")); y = ob("HP_Layar"); ada(y, t0, False); ada(y, n, True); lampu("LGT_HP33", "AREA", (1.22, -.36, .95), (.9, -.7, 1.2), 0, (.55, .75, 1), .12); energi("LGT_HP33", (t0, 0), (n, 0), (n + .06, 2.4))
    pose("MANEH", "idle", t0, Head=(2, 0, 0)); pose("MANEH", "idle", n + .1, Head=(2, 0, 0)); pose("MANEH", "idle", t1, Head=(10, 0, 26)); c = V3((.74, -.98, 1.06))
    for t, d in ((t0, .15), (88.10, .035), (88.32, .15), (88.52, .035), (88.74, .15), (88.94, .035), (89.25, .06), (t1, .07)): raih("MANEH", "R", c - V3((d, 0, 0)), t); raih("MANEH", "L", c + V3((d, 0, 0)), t)
    kamera(38, (t0, (1.22, -2.85, 1.42), (.74, -.79, 1.455), .333, .68), f=5.6)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for s in a or WAKTU: globals()[s](); simpan()
