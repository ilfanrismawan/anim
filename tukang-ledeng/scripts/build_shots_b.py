"""S19-S37 tukang-ledeng; dipanggil lewat build_shots.py."""
import random
from build_shots import *  # noqa: F401,F403
from build_shots import KAM03, KAM11, CAM01


def rumah(s): t = mulai(s, "potongan_rumah"); preset(); [setattr(o, "visible_shadow", False) for o in bpy.data.objects if o.name.startswith(("LampuKamar", "Cahaya_Titik", "PipaCahaya"))]; return t
def pipa(*kt):
    """Cahaya merambat: z puncak cahaya pada tiap waktu (dasar -0,55; loteng 6,72)."""
    lembut("LINEAR")
    for t, z in kt: k("PipaCahaya_Pivot", t, sc=(1, 1, max(.01, (z + .55) / 7.27))); k("Cahaya_Titik_Pivot", t, loc=(1.02, .30, z))
    lembut("BEZIER")
def S19():
    t0, t1 = rumah("S19"); pipa((t0, -.45), (t0 + .25, -.35), (t1, 4.75))
    kamera(50, (t0, (.75, -10.5, 1.3), (1.02, .30, .55), .42, .52), (t0 + .5, (.75, -10.5, 1.7), (1.02, .30, .95), .42, .54), (t1, (.75, -10.5, 5.2), (1.02, .30, 4.75), .42, .60), f=11)
def S20():
    t0, t1 = rumah("S20"); pipa((t0, 4.75), (49.75, 6.72), (t1, 6.72)); T = 49.93; energi("CahayaKamarLoteng", (t0, 0), (T, 0), (T + .10, 24), (t1, 24)); nyala("TL_LampuKamarLoteng", (t0, .05), (T, .05), (T + .10, 7), (t1, 7))
    kamera(62, (t0, (.9, -8.2, 5.2), (.05, 1.1, 7.75), .47, .62), f=11)
def S21():
    t0, t1 = halaman("S21"); tokoh("CHR_maneh"); prop("bilik_telepon"); taruh("PROP_bilik_telepon", (0, -3.2, 0)); letak("MANEH", (0, -3.28, .08), 14); muka("MANEH", "neutral", t0); muka("MANEH", "kaget", 51.35); muka("MANEH", "neutral", 52.0)
    for o in ob("Bilik_Pintu_Pivot").children_recursive: o.hide_render = o.hide_viewport = True
    for t, h in ((t0, (6, -4, 0)), (51.3, (2, -5, 6)), (51.8, (10, -3, -3)), (t1, (4, -4, 2))): k("MANEH_Head", t, rot=h)
    g = "Bilik_Gagang_Pivot"; o = ob(g); o.parent = None; t = t0
    while t <= t1 + .01:
        bpy.context.scene.frame_set(F(t)); m = ob("MANEH_Head").matrix_world; p = m @ V3((-.215, -.150, .135)); ob(g).scale = (1.4,) * 3; raih("MANEH", "R", m @ V3((-.285, -.13, .10)), t, (-.8, -.2, -.6)); e = (m.to_3x3() @ Matrix.Rotation(R(-28), 3, "X") @ Matrix.Rotation(R(90), 3, "Z")).to_euler(); k(g, t, loc=p, rot=[math.degrees(q) for q in e]); t += .1
    kedip("MANEH", 51.2, 52.1); wajah("MANEH", (.5, -.9, .1), 9, HANGAT, .4); e = mata("MANEH", t0); kamera(65, (t0, (.95, -5.35, 1.46), e, .60, .66), f=4)
def S22():
    t0, t1 = mulai("S22", None, (.05, .055, .065)); prop("formulir", "kotak_bukti"); alas(0); taruh("PROP_kotak_bukti", (.055, .285, 0), -14); a, b = 54.62, 55.0; c = "Formulir_Coret_Pivot"; p = "Formulir_Pena_Pivot"; k(c, t0, sc=(.001, 1, 1)); lembut("LINEAR"); k(c, a, sc=(.001, 1, 1)); k(c, b, sc=(1, 1, 1)); lembut("BEZIER"); h = math.tan(R(5)) * .075
    for t, x, y, z in ((t0, .16, -.02, .05), (54.0, .15, -.02, .045), (54.45, -.074, .0265 - h, .02), (a, -.074, .0265 - h, .009), (b, .076, .0265 + h, .009), (55.25, .10, .05, .03), (t1, .11, .045, .032)): k(p, t, loc=(x, y, z))
    lampu("K1", "SPOT", (-.55, .45, 1.0), (0, .05, 0), 20, (1, .84, .60), spot=55); lampu("K2", "AREA", (.6, -.6, .9), (0, 0, 0), 4, DINGIN, .6); kamera(70, (t0, (.03, -.62, 1.02), (0, .0265, .008), .44, .60), f=8)


# ------------------------------------------------------------------ kantor polisi
def meja(s): t = mulai(s, "kantor_polisi"); preset("tanya"); return t
def duduk_meja(polisi_pose="catat"):
    letak("PELAKU", (-1.12, .25, 0), 90, "sit"); letak("POLISI1", (.62, .25, 0), -90, polisi_pose); t = KINI["t0"]
    for n, v in BC.POSES["sit"].items():
        if n.startswith(("Leg", "Knee")): k(f"POLISI1_{n}", t, rot=v)
    k("POLISI1_Pelvis", t, loc=(0, 0, .47)); sc = bpy.context.scene.collection
    for g in (-1, 1): C.rbox(f"BukuCatatan{g}", (.06, .27 + g * .062, .765), (.17, .118, .012), PP.kertas() if hasattr(PP, "kertas") else C.make_clay_mat("TL_KertasBuku", (.74, .70, .60), .9, 0), sc, None, .003, (R(5 * g), 0, 0))
def S23():
    t0, t1 = meja("S23"); tokoh("CHR_maneh"); letak("MANEH", (-.95, -.62, 0), 12, "topi_dada"); CH.topi(False, True); muka("MANEH", "neutral", t0); kin = {n: [math.degrees(q) for q in ob(f"MANEH_{n}").rotation_euler] for n in ("Shoulder_R", "Elbow_R")}
    for t, h, a in ((t0, 2, -11), (t0 + .75, 24, 0), (t1, 26, 0)): k("MANEH_Head", t, rot=(h, 0, 0)); v = kin["Shoulder_R"]; k("MANEH_Shoulder_R", t, rot=(v[0] + a, v[1], v[2]))
    k("MANEH_Spine", t0, rot=(0, 0, 0)); k("MANEH_Spine", t1, rot=(6, 0, 0)); kedip("MANEH", t0 + .6); wajah("MANEH", (-.7, -.8, .4), 7, HANGAT, .5); e = mata("MANEH", t0 + .3); kamera(65, (t0, (-.55, -2.72, 1.22), e, .36, .67), f=2.8)
def S27():
    t0, t1 = meja("S27"); tokoh("CHR_Pelaku", "CHR_Polisi1"); duduk_meja(); muka("POLISI1", "neutral", t0); P = "POLISI1"
    for t, h, s in ((t0, (14, 0, 0), 4), (62.7, (2, 0, 0), 5), (63.5, (0, 0, 3), 8), (64.15, (3, 0, -5), 8), (64.5, (0, 0, 5), 9), (64.95, (-2, 0, 0), 10), (t1, (-2, 0, 0), 10)): k(f"{P}_Head", t, rot=h); k(f"{P}_Spine", t, rot=(s, 0, 0))
    b = ob(f"{P}_Brow_L"); z = b.location.copy(); [k(b, t, loc=z + V3((0, 0, d))) for t, d in ((t0, 0), (64.6, 0), (64.85, .02), (t1, .02))]; kedip(P, 63.1, 64.3); wajah(P, (-.8, -.7, .3), 5, HANGAT, .5); lampu("LGT_Bahu", "AREA", (-1.9, 1.3, 2.1), (-1.12, .25, 1.2), 14, DINGIN, .6); e = mata(P, 63.5)
    kamera(65, (t0, (-2.25, -.30, 1.40), e, .62, .66), (t1, (-2.10, -.29, 1.39), e, .62, .66), f=4)
def S28():
    """Yang bereaksi hanya tangan polisi: menulis, lalu berhenti tepat di kata "Lima" (66,40)."""
    t0, t1 = meja("S28"); tokoh("CHR_Pelaku", "CHR_Polisi1"); duduk_meja(); sembunyi("POLISI1_"); prop("tangan_pelaku"); h = "PROP_tangan_pelaku"; ob(h).scale = (.85,) * 3; ob(h).rotation_euler.z = R(80); m = ob("TPelaku_Lengan").data.materials[0]; warna(m.name, (.035, .055, .11))
    C.capsule("TPolisi_LenganPanjang", (0, -.50, 0), (R(90), 0, 0), .050, .90, m, ob(h), bpy.context.scene.collection); [setattr(ob(f"BukuCatatan{g}"), "location", (-.56, .02 + g * .062, .765)) for g in (-1, 1)]; d = Matrix.Rotation(R(80), 3, "Z") @ (UJUNG * .85); T = 66.40; lembut("LINEAR"); t = t0; i = 0
    def pena_di(x, y, t, z=0): k(h, t, loc=(x - d.x, y - d.y, .776 - d.z + z))
    while t < T: u = (t - t0) / (T - t0); pena_di(-.62 + .10 * u, -.045 + .011 * math.sin(i * 2.2), t, .004 if i % 6 == 5 else 0); t += .05; i += 1
    lembut("BEZIER"); pena_di(-.52, -.045, T); pena_di(-.52, -.045, 66.72); pena_di(-.515, -.045, t1, .010); k("PELAKU_Head", t0, rot=(0, 0, 0)); k("PELAKU_Head", t1, rot=(1.5, 0, 0)); lampu("LGT_Tepi", "AREA", (-1.7, 1.2, 1.9), (-1.12, .25, 1.2), 16, DINGIN, .6); lampu("LGT_Tangan", "SPOT", (-.2, -.7, 1.7), (-.5, 0, .78), 16, HANGAT, .3, 30); e = mata("PELAKU", t0); kamera(42, (t0, (.10, -2.0, 1.30), e, .28, .71), f=5.6)
def S35():
    t0, t1 = meja("S35"); taruh("MAP_Root", (-.28, .10, .758), 6); q = pos("Map_Label"); lampu("LGT_Label", "SPOT", q + V3((-.55, .35, .6)), q, 14, (1, .82, .55), .1, 40); kamera(100, (t0, q + V3((-.30, -.62, .78)), q, .44, .61), (t1, q + V3((-.28, -.585, .735)), q, .44, .61), f=5.6)


# ------------------------------------------------------------------ koridor loteng
def loteng(s, *p): t = mulai(s, "koridor"); preset(*p); hilang("GRP_Mandi"); return t
def S24():
    t0, t1 = loteng("S24", "loteng"); d = V3((8.93, 4.12, 2.95)); kamera(35, (t0, (8.72, -1.75, 1.95), d, .40, .64), (t1, (8.76, -1.05, 2.22), d, .40, .64), f=8)
def S25():
    t0, t1 = loteng("S25", "loteng"); tokoh("CHR_Penghuni1", "CHR_Penghuni2"); T = 59.42
    for P, loc, rz, g in (("PENGHUNI1", (8.65, .775, .38), 42, 1), ("PENGHUNI2", (9.41, 1.025, .57), -42, -1)):
        letak(P, loc, rz, "idle"); muka(P, "neutral", t0); k(f"{P}_Head", t0, rot=(0, 0, -20 * g)); d = t0 + (.12 if g > 0 else .30); k(f"{P}_Head", d + .35, rot=(-2 * g, 0, 30 * g)); BC.apply_pose(P, "idle", F(T + (0 if g > 0 else .10))); k(f"{P}_Head", T, rot=(-2 * g, 0, 30 * g)); BC.apply_pose(P, "bahu", F(T + .32 + (0 if g > 0 else .10))); k(f"{P}_Head", T + .42, rot=(0, 9 * g, 12 * g)); BC.apply_pose(P, "bahu", F(t1 - .12)); k(f"{P}_Head", t1, rot=(2, 7 * g, 6 * g)); kedip(P, T - .15 + (.2 if g < 0 else 0))
    lampu("LGT_Muka", "AREA", (8.6, -1.4, 2.4), (9.0, .9, 1.7), 34, HANGAT, 1); e = mata("PENGHUNI1", t0 + .4); kamera(41, (t0, (9.05, -1.75, 1.72), e, .27, .66), f=5.6)
def S26():
    t0, t1 = loteng("S26", "tunggu"); tokoh("CHR_Polisi1", "CHR_Polisi2", "CHR_Pelaku"); letak("POLISI1", (9.50, 3.05, 1.71), -35, "idle"); letak("POLISI2", (9.82, 3.62, 1.71), -40, "idle"); [muka(P, "neutral", t0) for P in ("POLISI1", "POLISI2")]
    for t, h in ((t0, -10), (61.4, -10), (61.9, -44), (t1, -46)): k("POLISI1_Head", t, rot=(4, 0, h)); k("POLISI2_Head", t + .1, rot=(4, 0, h))
    letak("PELAKU", (8.98, .2, 0), 180, "idle")
    for o in bpy.data.objects:
        if o.name.startswith("PELAKU_") and o.type == "MESH": o.visible_camera = False; o.visible_glossy = False
    lembut("LINEAR"); n = 14
    for i in range(n + 1): u = i / n; t = t0 + (t1 - t0) * u; y = .10 + 1.35 * u; z = max(0, (y - .25) / .25 * .19); q = math.sin(u * 3 * math.pi); k("PELAKU_Root", t, loc=(8.98, y, z + .02 * abs(q))); [k(f"PELAKU_Leg_{s}", t, rot=(-28 * max(0, q * g), 0, 0)) for s, g in (("L", 1), ("R", -1))]; [k(f"PELAKU_Shoulder_{s}", t, rot=(14 * q * g, 0, 0)) for s, g in (("L", 1), ("R", -1))]
    lembut("BEZIER"); lampu("LGT_Polisi", "AREA", (8.6, 1.4, 4.1), (9.6, 3.2, 2.7), 22, DINGIN, .8); e = mata("POLISI1", t0); kamera(28, (t0, (9.75, -.75, 3.75), e, .62, .60), (t1, (9.72, -.35, 3.68), e, .62, .60), f=5.6)


# ------------------------------------------------------------------ lilin, rumah lama, sel
def S29():
    t0, t1 = mulai("S29", None, (.004, .005, .008)); prop("lilin"); alas(0); r = ob("PROP_lilin"); an = [o for o in bpy.data.objects if anak(o, "PROP_lilin")]; T = [(-.30 + i * .15 + (.075 if j % 2 else 0), .10 + j * .19, 0) for j in range(3) for i in range(5)] + [(.10, -.17, 0)]; rnd = random.Random(4); api = []
    for i, p in enumerate(T):
        e = r if i == 15 else bpy.data.objects.new(f"LILIN{i}", None)
        if i < 15:
            bpy.context.scene.collection.objects.link(e)
            for o in an:
                q = o.copy(); bpy.context.scene.collection.objects.link(q); q.parent = e; q.matrix_parent_inverse = o.matrix_parent_inverse.copy()
                if o.name.startswith("Lilin_Api"): api.append(q)
        else: api += [o for o in an if o.name.startswith("Lilin_Api")]
        e.location = p; e.rotation_euler.z = rnd.uniform(0, 6)
    assert len(T) == 16 and len(api) == 16, (len(T), len(api))
    for i, o in enumerate(api):   # api mengecil ke arah sumbu: skala dari titik z .112
        z0 = o.location.z; t = t0; j = 0
        while t <= t1 + .1:
            if i < 15: s = 1 + .10 * math.sin(j * 1.7 + i * 2.1)
            else: s = (0.01, .01, .35, .05, .75, .30, .95, .12, .60, .25, .85, .20, .55, .7)[min(j, 13)]
            k(o, t, loc=(o.location.x, o.location.y, z0 + .112 * (1 - s)), sc=(min(1, s * 1.1), min(1, s * 1.1), s)); lastS = s
            if i == 15: L16.append((t, 1.6 * s))
            t += .1; j += 1
    for n, x, y, e in (("A", -.25, .22, 1.5), ("B", .25, .22, 1.5), ("C", 0, .48, 2.0)): lampu(f"LGT_{n}", "POINT", (x, y, .26), (0, 0, 0), e, (1, .56, .22), .08)
    lampu("LGT_16", "POINT", (.10, -.17, .22), (0, 0, 0), 0, (1, .56, .22), .05); energi("LGT_16", *L16); L16.clear(); q = (.10, -.17, .12); kamera(35, (t0, (.02, -.95, .30), q, .60, .50), (t1, (.0, -1.32, .52), q, .60, .47), f=8)
L16 = []
def S30(): t0, t1 = mulai("S30", "rumah_lama"); q = V3((-.25, 2.5, 1.20)); kamera(24, (t0, (.55, -2.30, 1.38), q, .42, .58), (t1, (.25, -1.35, 1.36), q, .42, .58), f=11)
def S31():
    t0, t1 = halaman("S31"); a, b = 72.55, 74.05; lampu("LGT_Loteng", "AREA", (-1.8, -1.6, 11.5), (-.2, 3, 8.8), 200, DINGIN, 2); lampu("LGT_Dinding", "AREA", (-3.2, -3.0, 6.5), (.1, 3, 4.5), 260, DINGIN, 2.5)
    kamera(35, (t0, (-.55, -3.3, 9.9), (.0, 2.9, 8.95), .48, .62), (a, (-.55, -3.2, 9.6), (.04, 2.9, 8.45), .46, .62), ((a + b) / 2, (-.4, -3.3, 5.6), (.14, 2.9, 4.0), .42, .58), (b, (-.25, -2.9, 2.3), (0, .0, .05), .42, .56), (t1, (-.25, -2.8, 2.2), (0, .0, .05), .42, .56), f=11)
def S32():
    t0, t1 = halaman("S32"); tokoh("CHR_maneh"); a, b = V3((-.14, -1.15, 0)), V3((.10, -.60, 0)); T = t0 + .62; berjalan("MANEH", a, b, t0, T, 1.6); muka("MANEH", "neutral", t0); [k(f"MANEH_{n}_{s}", T + .22, rot=(0, 0, 0)) for n in ("Leg", "Knee", "Shoulder") for s in "LR"]; [k(f"MANEH_Elbow_{s}", T + .22, rot=(-10, 0, 0)) for s in "LR"]; k("MANEH_Spine", T + .22, rot=(1, 0, 0)); k("MANEH_Spine", t1, rot=(0, 0, 0)); k("MANEH_Pelvis", T + .22, loc=(0, 0, .712))
    for t, h in ((t0, (16, 0, -10)), (T + .15, (17, 0, -10)), (75.75, (2, 0, 0)), (76.05, (-9, 0, 2)), (t1, (-10, 0, 2))): k("MANEH_Head", t, rot=h)
    kedip("MANEH", 75.35); K = []; wajah("MANEH", (1.2, 1.3, .5), 13, HANGAT, .5); lampu("LGT_Isi", "AREA", (2.4, -2.2, 2.0), (0, -.7, 1.2), 26, DINGIN, 1); lampu("LGT_Latar", "AREA", (-1.8, -2.5, 3.2), (-3.4, -1.2, 1), 45, DINGIN, 1.2)
    for t, d in ((t0, 2.55), (t0 + .3, 2.5), (T, 2.45), (T + .3, 2.42), (t1, 2.2)): e = mata("MANEH", t); K.append((t, (e.x + .93 * d, e.y + .37 * d, 1.42), tl(e), .37, .66))
    kamera(85, *K, f=2.8)
def S33():
    t0, t1 = pintu_pelaku("S33"); k("PELAKU_Head", t0, rot=(0, 0, 0)); k("PELAKU_Head", t1, rot=(1, 0, 1)); c = pos("PROP_cangkir_hijau") + V3((0, 0, .06)); m = V3(KAM03[1]); ak = c + (m - c).normalized() * 1.02
    kamera(50, (t0, KAM03[0], c, .40, .56), (77.1, m, c, .40, .56), (78.4, tl(ak), c, .45, .57), (t1, tl(c + (m - c).normalized() * .97), c, .45, .57), f=5.6)
def S34():
    t0, t1 = meja_surat("S34", True); layar("Surat_Lembar", (t0, "surat_24")); taruh("PROP_cangkir_hijau", (.185, -.035, 0), -35, 1.2); x, y = titik_pena(1); tangan_di(x, y, t0); tangan_di(x + .012, y - .02, 80.3, .012); tangan_di(x + .02, y - .035, t1, .016)
    kamera(85, (t0, KAM11, (.0, .055, 0), .47, .62, None, (0, 1, 0)), (80.3, (0, .02, .97), (.0, .055, 0), .47, .62, 85, (0, 1, 0)), (81.35, (.01, -.02, 1.52), (.0, .055, 0), .33, .62, 70, (0, 1, 0)), (t1, (.01, -.02, 1.56), (.0, .055, 0), .33, .62, 70, (0, 1, 0)), f=11)
def S36():
    t0, t1 = mulai("S36", "sel"); preset(); hilang("GRP_DindingKamera"); p = "PintuSel_Pivot"; o = ob("CahayaJendela"); Z = 87.2
    for t, a in ((t0, 74), (84.72, 0), (84.78, 1.5), (84.86, 0)): k(p, t, rot=(0, 0, a))
    lembut("LINEAR"); q = "CahayaJendela_Pivot"; k(q, 84.9, rot=(0, 0, -15)); k(q, Z, rot=(0, 0, 17)); lembut("BEZIER")
    for t, w in ((84.9, (1, .86, .64)), (85.5, (1, .94, .72)), (86.1, (1, .60, .30)), (86.7, (.62, .78, 1)), (Z, (.55, .70, 1))): o.data.color = w; o.data.keyframe_insert("color", frame=F(t))
    energi("CahayaJendela", (t0, 2600), (86.6, 2600), (Z, 0), (t1, 0)); energi("Isi_Sel", (t0, 60), (86.6, 55), (Z + .1, 9), (t1, 8)); energi("Lorong_Cahaya", (t0, 60), (84.72, 12), (t1, 6)); x = (0, .35, 0); kamera(28, (t0, (-.95, -3.0, 3.05), x, .44, .55), (t1, (-1.05, -3.45, 3.45), x, .44, .56), f=11)
def S37():
    t0, t1 = adegan_awal("S37", 0); prop("surat"); p = "Saluran_Tutup_Pivot"; di_saluran(); muka("MANEH", "neutral", t0); muka("MANEH", "kaget", 91.30)
    for t, a in ((t0, 0), (90.35, 0), (90.55, -4), (91.45, -44), (t1, -46)): k(p, t, rot=(a, 0, 0))
    for t, s, h, z in ((t0, 26, 8, 6), (88.7, 28, 14, 10), (89.9, 30, 14, 8), (90.35, 40, 4, 0), (91.3, 33, 0, 0), (t1, 32, -2, 0)): k("MANEH_Spine", t, rot=(s, 0, 0)); k("MANEH_Head", t, rot=(h, 0, z))
    for t, q in ((t0, (-.36, .42, .34)), (89.6, (-.36, .42, .34))): raih("MANEH", "R", q, t)
    pegang_tutup(90.2, t1); raih("MANEH", "L", (.05, .42, .36), t0); raih("MANEH", "L", (.05, .42, .36), 90.9); t = 91.35
    while t < t1: tutup_hidung("MANEH", t); t += .1
    tutup_hidung("MANEH", t1); u = "PROP_surat"; ob(u).scale = (1.25,) * 3
    for t, l, r in ((t0, (.42, -.62, 1.10), (62, 18, -16)), (88.35, (.20, -.70, .82), (80, -16, 8)), (88.8, (.20, -.78, .52), (72, 10, -8)), (89.2, (.13, -.80, .36), (78, 0, 2)), (89.95, (.13, -.80, .335), (76, 1, 3)), (90.35, (.62, -.72, .30), (60, 30, 30)), (90.7, (1.5, -.5, .40), (40, 60, 70)), (t1, (2.6, -.5, .30), (20, 60, 90))): k(u, t, loc=l, rot=r)
    kedip("MANEH", 89.0); bpy.context.scene.frame_set(KINI["n"]); e = mata("MANEH", t1); kamera(28, (t0, CAM01[0], e, .36, .70), f=8)
