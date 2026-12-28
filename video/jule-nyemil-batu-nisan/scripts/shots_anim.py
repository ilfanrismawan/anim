"""Animasi per shot. Frame lokal (1 = awal shot), waktu kata dari audio/vo_words.json.
blender -b -t 2 --factory-startup --python-exit-code 1 -P scripts/shots_anim.py -- [--cek 5] [--skala 22] [--simpan 1] S01 S02 ...
Hasil: scenes/shot_Sxx.blend (siap Vast.ai) dan gambar cek kecil qa/gerak/Sxx_<frame>.png. Tidak merender penuh."""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shots_diam as SD
from shots_diam import *  # noqa
from anim_lib import *  # noqa
GERAK, SCN = ROOT / "qa" / "gerak", ROOT / "scenes"
CEK = {}                                     # frame cek tambahan per shot


def napas(ph=0., kepala=1.2, badan=.9):
    J("Spine", x=SIN(badan, 170, ph=ph)); J("Head", y=SIN(kepala, 230, ph=ph + .2), z=SIN(kepala, 310, ph=ph))


def pegang():
    """Nisan ikut siku kanan, jadi bergerak bersama tangan."""
    tempel("NISAN_Root", "JULE_Elbow_R")


def kunyah(a, b, per=22, amp=3.):
    J("Head", x=SIN(amp, per, a, b))
    J("Elbow_R", x=SIN(amp * .5, per, a, b, ph=.4)); J("Elbow_L", x=SIN(amp * .5, per, a, b, ph=.4))


def gigit(*k, dari=1):
    """Hentakan kepala + naiknya tahap gigitan + remah. k = (frame, tahap atau None)."""
    J("Head", x=HIT(9, *[f for f, _ in k], naik=9, turun=20)); J("Spine", x=HIT(3, *[f for f, _ in k], naik=9, turun=20))
    st = [(1, dari)] + [(f, s) for f, s in k if s is not None]
    prop("NISAN_Root", "gigit", K(*st, e="c"))
    p = T("JULE_Head", (0, -.27, .09)); m = O("JULE_Root").matrix_world.to_3x3()
    for f, _ in k:
        remah(p, f, 8, m @ V((0, -.35, .25)))


def A01():
    pegang(); napas(); kunyah(8, 86); kunyah(112, 180, 20, 2.5); gigit((1, None), (97, 2)); lirik((1, -9, -4), (112, -9, -4), (126, 9, 2)); kedip(58, 118)
    kam((1, dict(h=1.06)), (180, dict(h=.90)))


def A02():
    pegang(); napas(badan=1.5); kunyah(12, 280, 19, 2.5); gigit((30, None), (73, None), (110, 3), (158, None), (217, None), dari=2); J("Spine", y=SIN(3.5, 76)); kedip(50, 140, 230); G("NISAN_Root", ry=SIN(3, 76))


def A03():
    napas(); J("Head", x=SIN(2.2, 26, 1, 160), y=K((1, -5), (80, 5), (160, 0), (219, -4)))
    prop("JULE_Root", "ompong", K((1, 0), (168, 1), e="c"))
    r = O("GIGI_Root").matrix_world.to_3x3().inverted(); m = T("JULE_Head", MULUT) + V((0, .012, .012))
    for i, f in enumerate((168, 179, 190)):
        d = r @ (m - O(f"Gigi_{i}").matrix_world.translation)
        for o in [x for x in bpy.data.objects if x.name.startswith(f"Gigi_{i}") and (x.parent is None or not x.parent.name.startswith("Gigi_"))]:
            G(o, lx=K((1, d.x), (f, d.x), (f + 26, 0)), ly=K((1, d.y), (f, d.y), (f + 14, 0)), lz=lambda t, f=f, z=d.z: z - .00022 * max(0, t - f) ** 2, s=K((1, 0), (f - 1, 0), (f + 9, 1), e="k"), ry=lambda t, f=f, k=(1, -1, 1)[i]: k * 1.4 * max(0, t - f))
    J("Head", x=HIT(-5, 168, 179, 190, naik=3, turun=8)); CEK["S03"] = (172, 184, 196)


def A04():
    napas(); J("Head", z=K((1, 52), (22, 52), (40, 0), (84, 0), (104, 52), (122, 52), (138, 0)), y=K((1, 0), (134, 0), (146, 8)))
    lirik((1, 6, 0), (34, 6, 0), (40, -7, 0), (94, -7, 0), (102, 6, 0), (128, 6, 0), (136, -7, 0)); kedip(31, 95, 130)
    for o in bpy.data.objects:
        if o.name.startswith("JULE_Brow_jule_pout_L"):
            G(o, lz=K((1, 0), (138, 0), (147, .012)))
    hidup("BPK"); kam((1, dict(uv=(.42, .67))), (22, {}), (42, dict(uv=(.5, .67))), (84, {}), (104, dict(uv=(.42, .67))), (122, {}), (138, dict(uv=(.5, .67))))


def A05():
    napas(); J("Shoulder_R", x=SIN(7, 24, 14, 108), ); J("Spine", x=K((1, 0), (14, 0), (26, 9), (96, 9), (112, 0))); G("NISAN_Root", rx=SIN(1.2, 24, 14, 108))
    orang_("BPK", (1, "ulur", None), (40, "ulur", dict(forearm_R=(0, -1, .25))), (62, "ulur", None), (84, "ulur", dict(forearm_R=(0, -1, .25))), (110, "ulur", None), (170, "ulur", None), (186, "berdiri", dict(forearm_R=(-.2, -.6, -.7))), loc=(.26, .18, 0), rz=-52)
    hidup("BPK", (58, 120)); prop("BPK_Root", "brow_worry", K((1, .2), (120, 1))); prop("BPK_Root", "mouth_open", K((1, 0), (164, 0), (172, .7)))
    a = T("SELIMUT_Root"); b = wajah("BPK") + V((0, 0, -.24))
    J("Root", rz=K((1, 0), (112, 0), (134, 24))); J("Shoulder_R", x=K((1, 0), (116, 0), (138, -48), (168, -48), (190, 0)))
    G("SELIMUT_Root", lx=K((1, 0), (122, 0), (164, b.x - a.x)), ly=K((1, 0), (122, 0), (164, b.y - a.y)), lz=lambda t: K((1, 0), (120, 0), (150, b.z - a.z + .30), (168, b.z - a.z))(t), rz=K((1, 0), (122, 0), (164, 110)), s=K((1, 1), (130, 1), (164, .78)))
    CEK["S05"] = (140, 160)


def A06():
    pegang(); napas(); kunyah(1, 150, 26, 2.5); J("Head", z=K((1, -24), (48, -24), (72, 26), (112, 26), (134, -20), (170, -20), (188, 0))); G("NISAN_Root", rx=SIN(1, 26, 1, 150))
    ex("JULE", (1, "neutral"), (186, "kaget")); prop("KUB_Root", "lampu_rumah", K((1, 0), (186, 1), e="c")); kedip(92, 150)
    for l in [o for o in bpy.data.objects if o.name.startswith("Lampu") and o.type == "LIGHT"][-3:-1]:
        lapis(l.data, "energy", -1, K((1, l.data.energy * .28), (185, l.data.energy * .28), (189, l.data.energy)), mutlak=True)
    J("Spine", x=HIT(-6, 190, naik=4, turun=26)); kam((1, dict(el=31, h=5.2)), (178, dict(el=20, h=4.3))); CEK["S06"] = (180, 192)


def A07():
    napas(); J("Head", z=K((1, 14), (50, -10), (90, 0)), y=K((1, 0), (96, 0), (112, -12), (160, -12), (172, 4)), x=K((1, 0), (96, 0), (112, 6)))
    J("Shoulder_L", x=K((1, 0), (78, 0), (96, 6))); J("Elbow_R", x=HIT(-30, 95, 112, 128, naik=8, turun=8)); G("NISAN_Root", rx=lambda t: sum(GTR(1.4, f + 6)(t) for f in (95, 112, 128)))
    lirik((1, 0, 0), (30, -8, 0), (60, 8, -2), (92, -6, -6)); kedip(45, 88, 150); CEK["S07"] = (95, 112)


def A08():
    pegang(); napas(); G("NISAN_Root", ry=SIN(2.5, 34, 1, 80)); G("NISAN_Root", ry=SIN(2.5, 34, 114, 226))
    kunyah(1, 80, 9, 2.6); kunyah(112, 226, 8, 2.8); J("Head", z=K((1, 0), (82, 0), (92, 16), (106, 16), (114, 0))); lirik((1, -5, -5), (82, -5, -5), (90, 9, 1), (107, 9, 1), (114, -5, -5)); kedip(99)
    prop("NISAN_Root", "gigit", K((1, 2), (150, 3), e="c")); p = T("JULE_Head", (0, -.27, .08)); m = O("JULE_Root").matrix_world.to_3x3()
    for f in (1, 18, 36, 54, 70, 116, 130, 150, 166, 184, 202):
        remah(p, f, 5, m @ V((0, -.25, .25)), .4)


def A09():
    pegang(); napas(); kunyah(1, 228, 24, 2.5); jalan = K((1, -.38), (228, .28), e="l")
    J("Root", lx=jalan, lz=lambda t: .022 * abs(math.sin(t * math.pi / 26)), ry=SIN(3.2, 52), rx=K((1, 0), (2, 0)))
    J("Leg_L", x=SIN(16, 52)); J("Leg_R", x=SIN(-16, 52)); kam((1, dict(h=2.35)), (228, dict(h=3.15)))


def A10():
    J("Spine", x=SIN(.9, 170)); ex("JULE", (1, "ketawa"), (62, "neutral"), (214, "kaget")); prop("JULE_Root", "dingin", K((1, 0), (184, 0), (276, 1)))
    J("Elbow_L", x=HIT(16, 22, 46, 70, 94, naik=9, turun=12)); J("Head", x=K((1, -14), (60, -10), (180, 0), (210, 4)), z=SIN(1.8, 5, 216, 303), y=K((1, -6), (90, 6), (190, 0)))
    J("Root", lx=SIN(.0035, 4.6, 222, 303)); J("Shoulder_L", x=SIN(2.5, 5, 222, 303)); J("Shoulder_R", x=SIN(2.5, 5.4, 222, 303), z=K((1, 14), (190, 14), (222, 0)))
    kedip(130, 205, 262); kam((1, dict(h=1.95)), (303, dict(h=1.5))); CEK["S10"] = (22, 210, 260)


def A11():
    ex("JULE", (1, "neutral"), (100, "ketawa")); prop("JULE_Root", "bau", K((1, .15), (24, .3), (70, 1))); prop("JULE_Root", "bau_fase", lambda t: .3 + t / 105)
    J("Spine", x=SIN(1, 120)); J("Head", x=[K((1, 14), (88, 10), (102, 0)), HIT(-7, 10, 26, 42, 68, naik=5, turun=9), SIN(5, 24, 108, 168)]); J("Elbow_R", x=K((1, -10), (90, -6), (112, 0))); kedip(56, 92); lirik((1, 0, -6), (80, 0, -6))


def A12():
    prop("JULE_Root", "marmer", K((1, 0), (130, 0), (292, 1))); prop("JULE_Root", "marmer_baju", K((1, 0), (150, 0), (292, .5)))
    q = lambda t: 1 - K((1, 0), (240, 0), (330, 1))(t)
    J("Spine", x=lambda t: q(t) * SIN(1.4, 150)(t)); J("Head", y=lambda t: q(t) * SIN(3, 170)(t), z=[K((1, 0), (170, 0), (190, -16), (228, -16), (246, 6))])
    a = K((1, 0), (232, 0), (256, 1), (306, 1), (336, .0))
    J("Shoulder_R", x=lambda t: -64 * a(t), z=lambda t: 24 * a(t)); J("Elbow_R", x=[lambda t: -112 * a(t), HIT(14, 262, 278, 294, naik=7, turun=8)], z=lambda t: 8 * a(t))
    lirik((1, 0, 0), (172, 0, 0), (184, -8, -6), (232, -8, -6), (246, 0, 0)); kedip(60, 150, 236); kam((1, dict(az=14, h=1.42)), (360, dict(az=-10, h=1.16))); CEK["S12"] = (210, 264)


def A13():
    kedip(86, 168, 176); tidur(81); lirik((1, 0, 0), (92, 0, 0), (98, 11, 0), (112, 11, 0), (117, -11, 0), (128, -11, 0), (134, 9, 3), (188, 9, 3), (194, -8, 0), (206, 8, 4), (218, 8, 8))
    J("Root", rz=SIN(.35, 5, 196, 236)); bx = K((1, .5), (100, .5), (140, 0), (196, 0), (236, .42)); by = K((1, .1), (100, .1), (140, 0), (196, 0), (236, .2)); bz = K((1, .3), (100, .3), (126, .10), (140, 0), (196, 0), (236, .4))
    w = lambda t: 1. if t < 138 or t > 198 else .0
    G("NYAMUK_Root", lx=[bx, lambda t: w(t) * .016 * math.sin(t * .55)], ly=[by, lambda t: w(t) * .012 * math.sin(t * .43 + 1)], lz=bz, rx=HIT(9, 152, 164, naik=6, turun=6), rz=K((1, 40), (110, 40), (138, 0), (196, 0), (212, -70)))
    prop("NYAMUK_Root", "bengkok", K((1, 0), (160, 0), (168, 1))); prop("NYAMUK_Root", "sayap", lambda t: math.sin(t * 1.9) * (1 if w(t) else .15)); CEK["S13"] = (90, 150, 176)


def A14():
    tempel_tulang("SENDOK_Root", "BPK", "hand.R"); h = POSE["sendok"]; ketuk = dict(forearm_R=(.25, -.95, .12)); ka = dict(spine=(0, -.12, 1), neck=(0, -.15, 1), head=(0, -.2, 1), upperarm_R=(-.35, -.1, -1), forearm_R=(-.25, -.85, .0), hand_R=(-.2, -.8, .1))
    k = [(1, "sendok", None)]
    for f in (64, 92, 120):
        k += [(f - 12, "sendok", None), (f, "sendok", ketuk), (f + 9, "sendok", None)]
    orang_("BPK", *k, (178, "sendok", None), (190, "sendok", ka), (287, "sendok", {**ka, "head": (.12, -.3, 1)}), loc=(.27, .60, 0), rz=-12)
    orang_("IBU", (1, "bungkuk", None), (120, "bungkuk", dict(head=(-.12, -.75, 1))), (178, "bungkuk", None), (190, "bungkuk", dict(spine=(0, -.1, 1), neck=(0, -.2, 1), head=(0, -.25, 1), upperarm_R=(-.3, -.8, -.4), forearm_R=(.35, -.4, .9), upperarm_L=(.3, -.8, -.4), forearm_L=(-.35, -.4, .9))), loc=(-.26, .55, 0), rz=10)
    for P in ("IBU", "BPK"):
        hidup(P, (40, 140, 250)); prop(f"{P}_Root", "mouth_open", K((1, .1), (178, .15), (186, 1), (287, .7))); prop(f"{P}_Root", "brow_worry", K((1, .5), (184, 1))); prop(f"{P}_Root", "eye_look_y", K((1, -.3), (184, -.6)))
        G(f"{P}_Root", ly=K((1, 0), (178, 0), (194, .22)), lx=K((1, 0), (178, 0), (194, .07 if P == "BPK" else -.03)))
    getar(rx=RIAK(.35), ry=RIAK(.35, 2), rz=RIAK(.3, 4)); CEK["S14"] = (64, 190)


def A15():
    prop("JULE_Root", "ukiran", K((1, 0), (69, 0), (150, .62), (205, 1))); lirik((1, 0, 0), (66, 0, 0), (80, 0, 13), (190, 0, 13), (204, -9, 12), (240, 9, 12), (270, 9, 12), (284, 0, -2)); kedip(40, 160, 278)
    kam((1, dict(h=1.10)), (317, dict(h=.88))); hidup("IBU"); getar(rx=GTR(.35, 100), ry=GTR(.3, 100)); CEK["S15"] = (100, 150)


def A16():
    l = [o for o in bpy.data.objects if o.name.startswith("Lampu") and o.type == "LIGHT"][-2]; G(l, lx=K((1, -.25), (60, -.1), (196, 1.45)), ly=K((1, 0), (120, -.25), (196, 0)))
    lirik((1, 0, 10), (60, -8, 11), (190, 9, 11), (214, 0, 0)); kedip(28, 205); bt = O("JULE_PelatKening").data.materials[0]; p = T("JULE_Head", (-.16, -.30, .36)); m = O("JULE_Head").matrix_world.to_3x3()
    for f in (4, 9, 14):
        remah(p + m @ V((.05 * (f % 5), 0, .02)), f, 8, m @ V((.6, -.25, .05)), .16, (.002, .005), bt, g=.2, umur=46)
    kam((1, dict(uv=(.54, .66))), (223, dict(uv=(.45, .66))))


def A17():
    maju = K((1, -.95), (201, .42), e="l"); per = 30
    lari = lambda s: dict(thigh_L=(0, -.75 * s, -1), shin_L=(0, .15 + .35 * (s < 0), -1), thigh_R=(0, .75 * s, -1), shin_R=(0, .15 + .35 * (s > 0), -1))
    for P, x, o in (("BPK", 0., 0), ("IBU", -.78, 1)):
        orang_(P, *[(1 + i * per // 2, "gotong", lari(1 if (i + o) % 2 else -1)) for i in range(201 * 2 // per + 2)], loc=(x, -.74, 0), rz=90)
        G(f"{P}_Root", lx=maju, lz=lambda t, o=o: .035 * abs(math.sin(t * math.pi / (per / 2) + o))); prop(f"{P}_Root", "mouth_open", lambda t, o=o: .55 + .4 * math.sin(t * .3 + o)); prop(f"{P}_Root", "breath", SIN(.5, 30)); prop(f"{P}_Root", "brow_worry", lambda t: 1.)
    J("Root", lx=maju, lz=lambda t: .03 * math.sin(t * math.pi / 7.5), ry=SIN(1.8, 30)); lirik((1, 9, 0), (90, 9, 0), (100, -9, 0), (160, -9, 0), (168, 0, 8)); t = SN.KAM["t"]
    kam((1, dict(t=t + V((-.45, 0, 0)))), (201, dict(t=t + V((.12, 0, 0)))), e="l"); getar(rz=RIAK(.4), rx=RIAK(.3, 2)); CEK["S17"] = (75,)


def A18():
    J("Spine", "DOKTER", x=[SIN(1, 140), HIT(-6, 54, naik=8, turun=30)]); J("Head", "DOKTER", z=[SIN(15, 34, 66, 134), K((1, 0), (182, 0), (204, -42), (246, -42), (264, -6))], x=K((1, 0), (182, 0), (204, -6)))
    for s in "LR":
        J("Elbow_" + s, "DOKTER", x=HIT(20, 54, 74, naik=8, turun=14)); J("Shoulder_" + s, "DOKTER", x=[K((1, 42), (34, 42), (52, 0)), K((1, 0), (182, 0), (206, 24 if s == "L" else 0))])
    prop("RS_Root", "pindai", K((1, 0), (278, .55), e="l")); kedip(40, 150, 240, P="DOKTER"); CEK["S18"] = (210,)


def A19():
    prop("RS_Root", "hasil", K((1, 0), (104, 1), e="c")); prop("RS_Root", "alarm", lambda t: 0. if t < 104 else .5 + .5 * math.sin((t - 104) * .42)); prop("RS_Root", "pindai", K((1, 0), (100, .3), e="l"))
    kam((1, dict(h=3.5)), (92, dict(h=3.3)), (106, dict(h=2.5))); getar(rx=GTR(.5, 106), ry=GTR(.4, 106)); J("Root", lz=lambda t: 0); CEK["S19"] = (100, 108)


def A20():
    prop("KIPAS_Root", "scroll", lambda t: t / 40); prop("KIPAS_Root", "swipe", lambda t: max(0, math.sin(t * 6.283 / 40)) ** 2); prop("KIPAS_Root", "layar_nyala", lambda t: 1.); G("KIPAS_Root", rz=SIN(5, 46))
    prop("KIPAS_Root", "look_y", lambda t: -.2 - .3 * max(0, math.sin(t * 6.283 / 40))); prop("KIPAS_Root", "putar", lambda t: t / 60); lirik(*[(1 + 20 * i, 0, 10 if i % 2 else -10) for i in range(6)])


def A21():
    ex("PETUGAS", (1, "neutral"), (104, "kaget")); J("Elbow_R", "PETUGAS", x=HIT(48, 14, 36, 58, 80, naik=8, turun=12)); J("Head", "PETUGAS", x=K((1, 14), (88, 14), (102, 0)), z=K((1, -14), (88, -14), (102, 0)))
    J("Spine", "PETUGAS", x=[SIN(1, 130), HIT(-7, 108, naik=5, turun=30)]); prop("KEL_Root", "kipas", lambda t: t / 45)
    J("Root", ry=[K((1, 15), (20, 0), e="g"), GTR(4, 20, 16, 14)]); lirik((1, 0, 0), (60, 9, 4), (120, 9, 4), (130, -9, 0)); kedip(110)
    orang_("IBU", *[(1 + 20 * i, "ulur", dict(forearm_R=(0, -1, .5 if i % 2 else .0))) for i in range(9)], loc=(-.40, -.86, -.12), rz=168); kam((1, dict(h=3.35)), (168, dict(h=2.95)))


def A22():
    """KTP biru sendiri yang menjelma jadi nasi kuning: melayang, berputar, mengecil; piring keluar dari titik yang sama dan mendarat di kata "nasi" (178)."""
    G("KTP_Root", lz=K((1, 0), (136, 0), (156, .16)), lx=GTR(.004, 122, 6, 60)); G("KTP_Pivot", ry=K((1, 0), (136, 0), (164, 400)), s=K((1, 1), (142, 1), (150, 1.08), (163, 0)))
    G("NASI_Root", s=K((1, 0), (154, 0), (170, 1.1), (178, 1)), rz=K((1, -420), (154, -420), (178, 0)), lz=[K((1, .16), (154, .16), (166, .16), (178, 0)), HIT(.02, 184, naik=5, turun=7)])
    G("NASI_Root", rz=SIN(4, 40, 192, 238)); remah(V((0, .29, 1.2)), 156, 34, V((0, -.05, .5)), .75, (.004, .009), O("Nasi_Tumpeng").data.materials[0], g=2.6, umur=50)
    kam((1, dict(h=1.34)), (132, dict(h=1.26)), (178, dict(h=1.24, el=50, uv=(.48, .66))), (238, dict(h=1.12, el=48, uv=(.48, .66)))); CEK["S22"] = (146, 152, 157, 162, 168, 186)


def A23():
    for s, z in (("L", 0), ("R", 1)):
        prop("JULE_Root", "sein_" + s, K(*[(1 + 21 * i, float((i % 2 == z) and i > 0)) for i in range(15)], e="c"))
    prop("JULE_Root", "air_terjun", K((1, 0), (228, 0), (258, 1), e="g")); prop("JULE_Root", "aliran", lambda t: t / 50); J("Head", y=K((1, -6), (110, -6), (128, 8), (190, 8), (212, 0)), x=HIT(-7, 236, naik=14, turun=40)); J("Root", lx=SIN(.003, 6, 240, 302))
    kam((1, dict(h=1.25)), (170, dict(h=1.35)), (302, dict(h=1.95))); CEK["S23"] = (30, 245)


def ambang(a=.012, per=200, ph=0.):
    """Mengapung di air + gelembung + tanaman."""
    J("Root", lz=SIN(a, per, ph=ph), rz=SIN(2.2, 260, ph=ph)); f0 = O("AKUARIUM_Root")["gelembung_fase"]
    prop("AKUARIUM_Root", "gelembung_fase", lambda t: f0 + t / 170); prop("AKUARIUM_Root", "ayun", SIN(.7, 240))


def lengan_air(a=6):
    for s, p in (("L", 0), ("R", .3)):
        J("Shoulder_" + s, z=SIN(a * (1 if s == "L" else -1), 150, ph=p), x=SIN(a * .6, 190, ph=p)); J("Elbow_" + s, x=SIN(a, 130, ph=p))


def A24():
    ambang(.006); lengan_air(8); J("Root", lz=K((1, .52), (150, -.13), (168, -.15))); J("Head", x=K((1, -8), (150, 6)), z=SIN(4, 200)); kedip(60, 140); kam((1, dict(el=-13)), (193, dict(el=-3))); tl_debu()


def tl_debu():
    p = AK + V((0, -.02, .36)); mat = bpy.data.materials.new("DebuPasir"); mat.use_nodes = True; mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.55, .42, .26, 1)
    remah(p, 152, 14, V((0, -.1, .22)), .35, (.004, .009), mat, g=.5, umur=42)


def A25():
    ambang(); lengan_air(4); prop("JULE_Root", "lumut", K((1, .05), (24, .05), (190, 1))); prop("AKUARIUM_Root", "lumut", K((1, .2), (24, .2), (190, 1)))
    lirik((1, 0, 0), (66, 0, 0), (76, 9, 4), (88, 5, 11), (100, -6, 11), (112, -10, 3), (126, 0, -2), (150, 0, 0)); J("Head", z=K((1, 0), (66, 0), (112, 12), (140, 0)), y=K((1, 0), (70, 6), (140, 0))); kedip(60, 130)
    kam((1, {}), (196, dict(h=1.40)), (228, dict(t=T("Aku_Papan"), h=1.25, uv=(.5, .60), az=-14, el=6))); CEK["S25"] = (95, 232)


def A26():
    tempel_tulang("SENTER_Root", "WOWO", "hand.R"); g = dict(head=(.18, -.05, 1), upperarm_R=(-.10, -.45, -.85), forearm_R=(.65, -.65, .35), hand_R=(-.3, -.8, .3)); g0 = {**g, "head": (0, -.1, 1), "upperarm_L": (.35, .1, -1), "forearm_L": (.1, -.5, -.8), "hand_L": (.1, -.5, -.8)}
    orang_("WOWO", (1, "senter", g0), (64, "senter", g0), (84, "senter", {**g, "head": (-.30, -.1, 1), "spine": (-.12, -.05, 1)}), (136, "senter", {**g, "head": (-.36, -.1, 1), "spine": (-.18, -.05, 1)}), loc=(.55, -2.6, 0), rz=-6)
    G("WOWO_Root", lx=K((1, .42), (56, 0), e="k"), lz=lambda t: .02 * abs(math.sin(t * math.pi / 14)) if t < 56 else 0, ry=SIN(2.5, 28, 1, 56)); hidup("WOWO", (30, 74, 112)); prop("WOWO_Root", "look_x", K((1, .3), (62, .3), (72, -.8))); ambang()


def A27():
    pegang(); ambang(); kunyah(1, 213, 62, 4); gigit((112, 3), dari=2); lirik((1, -4, -3), (80, -4, -3), (130, 5, -1)); kedip(70, 175)
    orang_("WOWO", (1, "berdiri", None), (150, "berdiri", dict(head=(.1, -.12, 1))), loc=(-.60, -1.32, 0), rz=165); hidup("WOWO"); kam((1, dict(h=3.1)), (54, dict(h=2.9)), (150, dict(h=1.16, uv=(.5, .765))), (213, dict(h=1.08, uv=(.5, .775)))); CEK["S27"] = (150,)


def A28():
    ambang(); kam((1, dict(h=SN.KAM["h"] * 1.32, uv=(.56, .66)))); J("Elbow_R", z=SIN(20, 34, 10, 150), x=SIN(6, 34, 10, 150)); J("Shoulder_L", z=SIN(4, 160)); J("Head", y=K((1, -5), (70, 7), (130, -4), (177, 3)), x=SIN(2, 60))


def A29():
    ambang(); J("Root", lz=lambda t: 0)
    for P, x, rz, f, dy in (("IBU", (-.10, 0, 0), 180, 34, 0), ("BPK", (.28, -.06, 0), 176, 40, 4), ("WOWO", (.60, .10, .08), 186, 47, 9)):
        n = dict(spine=(0, -.45, 1), neck=(0, -.6, 1), head=(0, -.7, 1))
        orang_(P, (1, "hormat", None), (f, "hormat", None), (f + 16, "hormat", n), (f + 34, "hormat", n), (f + 52, "hormat", None), (118 + dy, "hormat", None), (150 + dy, "hormat", dict(head=(.2, -.1, 1))), loc=AK + V((.08, -1.35, 0)) + V(x), rz=rz)
        hidup(P, (28 + dy, 108 + dy)); G(P + "_Root", ly=K((1, 0), (116 + dy, 0), (183, -.55)), lz=lambda t, dy=dy: .02 * abs(math.sin(t * math.pi / 15)) if t > 118 + dy else 0)
    CEK["S29"] = (60,)


def A30():
    ambang(); J("Elbow_R", x=SIN(16, 40), z=SIN(12, 40, ph=.25)); J("Shoulder_R", x=SIN(7, 80)); J("Elbow_L", x=SIN(14, 44, ph=.4)); J("Head", z=SIN(8, 90))
    c = AK + V((0, -2.45, -.16)); buka = dict(forearm_L=(-.35, -.7, .55), hand_L=(-.2, -.6, .8), forearm_R=(.35, -.7, .55), hand_R=(.2, -.6, .8))
    for P, ps, x, rz, a in (("IBU", ("duduk", "tepuk"), (-.82, .10, -.25), 172, 100), ("BPK", ("duduk", "tepuk"), (-.38, .02, -.25), 176, 106), ("WOWO", ("tepuk",), (.70, 0, 0), 188, 112)):
        orang_(P, (1, ps, buka), *[(a + 8 * i, ps, buka if i % 2 == 0 else None) for i in range((258 - a) // 8 + 1)], loc=c + V(x), rz=rz); hidup(P, (60, 170))
    prop("MIMBAR_Root", "lampu_mic", lambda t: 1. if (t // 30) % 2 == 0 else .25); kam((1, dict(h=4.4)), (150, dict(h=6.2)), (258, dict(h=6.4))); CEK["S30"] = (150,)


def A31():
    ambang(.004); a, _ = batas(lambda n: n.startswith("JULE")); _, b = batas(lambda n: n.startswith(("JULE_Head", "JULE_Face", "JULE_Hair", "JULE_Rambut", "JULE_Poni")))
    L, Rr = T("Aku_KacaKiri").x + .05 - a.x, T("Aku_KacaKanan").x - .02 - b.x; print(f"RENANG {L:.2f} {Rr:.2f}", flush=True)
    J("Root", lx=K((1, L), (34, L), (82, Rr), (92, Rr - .02), (130, L), (150, L), (194, Rr), (204, Rr - .02), (250, L)), ry=[GTR(5, 82, 16, 16), GTR(6, 194, 16, 18)])
    kayuh = K((1, 0), (10, 0), (36, 1), (90, .92), (126, 0), (130, 0), (152, 1), (202, .92), (244, 0), (262, 0), (280, .6), (295, .3))
    for s, k in (("L", 1), ("R", -1)):
        J("Shoulder_" + s, x=lambda t: 88 * kayuh(t), z=lambda t, k=k: 52 * k * kayuh(t)); J("Leg_" + s, x=SIN(12 * k, 26))
    J("Head", x=[HIT(14, 84, 196, naik=3, turun=18)]); ex("JULE", (1, "neutral"), (82, "kaget"), (124, "neutral"), (194, "kaget")); getar(rx=lambda t: GTR(.5, 82)(t) + GTR(.7, 194)(t), lx=lambda t: GTR(.012, 82)(t) + GTR(.016, 194)(t)); CEK["S31"] = (36, 84, 196)


def A32():
    ambang(.004); kedip(66); tidur(62); lirik((1, 0, 0), (76, 0, 0), (84, 0, -14), (118, 0, -15)); l = [o for o in bpy.data.objects if o.name.startswith("Lampu") and o.type == "LIGHT"][-1]
    lapis(l.data, "energy", -1, K((1, l.data.energy * .1), (54, l.data.energy)), mutlak=True); G(l, lx=K((1, .8), (64, 0))); J("Head", x=K((1, 5), (62, 4), (78, 0), (90, 7)), y=K((1, 9), (62, 9), (74, 0)))
    for o in bpy.data.objects:
        if o.get("expr") == "kaget" and "EyeWhite" in o.name:
            G(o, sx=K((1, 1), (90, 1), (104, 1.14)))
        if o.name.startswith("JULE_Mouth_Kaget"):
            G(o, s=K((1, .45), (86, .45), (100, 1.15)))


def A33():
    pegang(); G("NISAN_Root", ly=K((1, -.07), (98, -.07), (110, 0), (115, 0), (126, -.08), (133, -.08), (145, 0)), lz=K((1, -.06), (98, -.06), (110, 0), (115, 0), (126, -.08), (133, -.08), (145, 0))); ambang(.02, 90); prop("JULE_Root", "kibas", K((1, -.4), (28, 1), (62, -1), (92, .8), (148, -.4))); prop("JULE_Root", "ayun", SIN(.5, 74)); gigit((110, 1), (146, None), dari=0); kunyah(116, 140, 12, 2.5)
    kam((1, dict(h=4.4)), (16, dict(h=2.95)), (86, dict(h=2.75)), (106, dict(h=1.25, el=-2, t=T("JULE_Head", MULUT), uv=(.5, .61))), (148, dict(h=1.12)), e="k"); CEK["S33"] = (96, 110, 129)


def simpan(s):
    SCN.mkdir(exist_ok=True); bpy.ops.file.pack_all(); f = str(SCN / f"shot_{s}.blend")
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
    return Path(f).stat().st_size / 1e6


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; opt = {"--cek": 5, "--skala": 22, "--simpan": 1}; ids = []
    while a:
        x = a.pop(0)
        if x in opt:
            opt[x] = int(a.pop(0))
        else:
            ids.append(x)
    GERAK.mkdir(parents=True, exist_ok=True); gagal = 0
    for s in ids:
        t0 = time.time()
        try:
            mulai(); getattr(SD, s)(); "JULE_Teeth_Ketawa" in bpy.data.objects and setattr(O("JULE_Teeth_Ketawa").location, "z", .108); globals()["A" + s[1:]]()
            s in {f"S{i}" for i in (24, 25, 27, 28, 30, 31, 32, 33)} and masuk_kaca()
            n = PLAN[s]["end_frame"] - PLAN[s]["start_frame"] + 1; bakar(n); S = bpy.context.scene
            S.render.resolution_percentage, S.eevee.taa_render_samples = 100, 32; S.name = s
            mb = simpan(s) if opt["--simpan"] else 0; t1 = time.time()
            S.render.resolution_percentage, S.eevee.taa_render_samples = opt["--skala"], 6
            for q in GERAK.glob(f"{s}_*.png"):
                q.unlink()
            for f in sorted({1 + round((n - 1) * i / (opt["--cek"] - 1)) for i in range(opt["--cek"])} | set(CEK.get(s, ()))):
                S.frame_set(f); S.render.filepath = str(GERAK / f"{s}_{f:03d}.png"); bpy.ops.render.render(write_still=True)
            print(f"JADI {s} {n} frame {mb:.1f}MB susun {t1 - t0:.0f}s cek {time.time() - t1:.0f}s", flush=True)
        except Exception as e:  # satu shot gagal tidak menghentikan yang lain
            import traceback
            gagal += 1; print(f"GAGAL {s} {type(e).__name__}: {e} | " + " | ".join(x.strip().replace("\n", " ") for x in traceback.format_exc().splitlines()[-7:-1]), flush=True)
    sys.exit(1 if gagal else 0)
