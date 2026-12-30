"""S01-S26, frame lokal (1 = awal shot), dikunci ke waktu kata VO.
blender -b -P scripts/shots.py -- cek S01 [frame ...]     -> scenes/shot_S01.blend + qa/gerak/S01_<frame>.png
blender -b -P scripts/shots.py -- video S01 langkah a b   -> qa/video/S01_<frame>.png (dari scenes/shot_S01.blend)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from adegan import *  # noqa
D0 = V((-.35, 0, F))
CEK = {}
RNG = random.Random(3)


def uap(p, n=5, s=.05, naik=.35, induk=None):
    """Gumpalan uap tipis yang naik berulang."""
    m = bpy.data.materials.get("UapTipis")
    if not m:
        m = bpy.data.materials.new("UapTipis"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Roughness"].default_value = 1; nt = m.node_tree; lw, mt = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath"); lw.inputs[0].default_value = .5
        pw = nt.nodes.new("ShaderNodeMath"); mt.operation, pw.operation = "SUBTRACT", "POWER"; mt.inputs[0].default_value = 1.; pw.inputs[1].default_value = 2.2; ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = .16       # tepi memudar
        nt.links.new(lw.outputs["Facing"], mt.inputs[1]); nt.links.new(mt.outputs[0], pw.inputs[0]); nt.links.new(pw.outputs[0], ml.inputs[0]); nt.links.new(ml.outputs[0], b.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=s, segments=20, ring_count=12, location=p); o = bpy.context.object; o.name = f"Uap{i}"; o.data.materials.append(m); o.visible_shadow = False; [setattr(q, "use_smooth", True) for q in o.data.polygons]
        a, u0 = RNG.uniform(-1, 1) * s, i / n; u = lambda t, u0=u0: (t / 110 + u0) % 1  # noqa: E731
        G(o, lz=lambda t, u=u: naik * u(t), lx=lambda t, u=u, a=a: a + s * .7 * math.sin(u(t) * 5 + a * 40), s=lambda t, u=u: .3 + 1.1 * math.sin(math.pi * u(t)))


def portal(n, a, b, kuat=60, dari=(.0, .40, 1.3)):
    """Layar menjadi portal hijau di frame a..b, dengan cahaya hijau ke arah kamera."""
    prop("HP_Root", "portal", K((1, 0), (a, 0), (b, 1)) if a > 1 else (lambda t: 1.)); h = O("HP_Root").location
    l = lampu(V((h.x, h.y - .22, h.z + .1)), V((h.x, h.y - 2, h.z)), 0, HIJAU, .9); nyala(l, lambda t: kuat * K((a, 0), (b, 1))(t) * (.85 + .15 * math.sin(t * .9)))


def helai(p, rz=0, n=1):
    muat(LIBUR, "PROP_HelaiMie"); taruh("HELAI_Root", p, (0, 0, rz), 1.4)


def deyan(loc, rz=0, **k): tokoh("DEYAN"); taruh("DEYAN_Root", loc, (0, 0, rz)); isi("DEYAN_Root", **k)  # noqa: E702,E704
def siluman(loc, rz=0, sc=1., **k): tokoh("MIE"); taruh("MIE_Root", V(loc) + V((0, 0, .09 * sc)), (0, 0, rz), sc); isi("MIE_Root", **k)  # noqa: E702,E704
def teman(i, loc, rz=0, **k): tokoh(f"TMN{i}"); taruh(f"TMN{i}_Root", loc, (0, 0, rz)); isi(f"TMN{i}_Root", **k)  # noqa: E702,E704


def A01(n):
    teras("sore"); deyan(D0, smile=.75, blink=.1); hp(D0.x); f0 = 12
    gerak("DEYAN", L_("DEYAN_POSE_Geser", 1.25, f0)); prop("HP_Root", "geser", GESER(1.25, f0)); kedip("DEYAN", 44, 101); prop("DEYAN_Root", "look_x", K((1, 0), (60, 0), (70, -.4), (110, -.4), (120, 0)))
    helai((D0.x + .29, .45, F + 1.38), 6); G("HELAI_Root", rx=[SIN(3, 34), HIT(-6, 30, 88)], rz=SIN(5, 47), lz=SIN(.012, 48)); prop("HP_Root", "getar", lambda t: .25)
    t = mata("DEYAN"); kamera("S01", t, 36, 2, 2.15); kam((1, {}), (n, dict(h=1.88))); tiga(t, 5, 34, HANGAT, 30, PUTIH); h = O("HP_Root").location; l = lampu(V((h.x + .2, h.y - .2, h.z + .3)), t, 9, (.80, .62, 1), .7)


def A02(n):
    teras("sore"); deyan(D0, smile=.75, blink=.1); hp(D0.x, geser=3)
    gerak("DEYAN", (1, L_("DEYAN_POSE_Geser", 1.25, 40)), (34, P_("DEYAN_POSE_Geser", 1)))
    helai((D0.x + .27, .45, F + 1.46), 2); G("HELAI_Root", rx=[K((1, 14), (40, 14)), HIT(-16, 62, 88, naik=8, turun=12), SIN(2, 40)], rz=SIN(4, 53))
    prop("DEYAN_Root", "smile", K((1, .75), (62, .7), (96, -.35), (n, -.5))); prop("DEYAN_Root", "brow_up", K((1, .3), (62, .3), (72, .9), (n, 1))); prop("DEYAN_Root", "look_x", K((1, 0), (92, 0), (104, 1), (n, 1))); prop("DEYAN_Root", "look_y", K((1, 0), (92, 0), (104, -.2)))
    tb("DEYAN", "head", z=K((1, 0), (112, 0), (150, 13), (n, 15)), x=HIT(3, 63, 89, naik=4, turun=12)); kedip("DEYAN", 30, 92, 140); prop("HP_Root", "getar", K((60, 0), (130, .7)))
    portal(n, 96, 160, 26); t = mata("DEYAN"); kamera("S02", t, 22, 0, 1.08, uv=(.34, .67)); kam((1, {}), (n, dict(h=1.0))); tiga(t, -10, 20, HANGAT, 26, PUTIH)


def A03(n):
    teras("sore"); muat(PROPS, "PROP_PapanPosko"); taruh("PAPAN_Root", (-.27, -1.55, 0), (0, 0, 8)); O("PAPAN_Root").scale = (.74,) * 3
    deyan((.36, -1.0, 0), -8, dompet=1, hp=0, smile=.8, blink=.12); gerak("DEYAN", (1, P_("DEYAN_POSE_Netral")), (22, P_("DEYAN_POSE_Dompet")))
    tb("DEYAN", "head", y=K((20, 0), (44, 7), (n, 7)), x=K((1, 5), (26, -4), (n, -6))); napas("DEYAN"); tb("DEYAN", "chest", x=K((1, 0), (30, -4), (n, -5)))
    prop("DEYAN_Root", "smile", K((1, .3), (30, .9))); prop("DEYAN_Root", "brow_up", [K((1, .2), (30, .5)), HIT(.5, 62, 84, naik=5, turun=9)][0]); kedip("DEYAN", 12, 70)
    t = mata("DEYAN"); kamera("S03", t, -8, -5, 2.95, uv=(.60, .73)); kam((1, {}), (n, dict(h=2.88, az=-7))); tiga(t, -40, 30, HANGAT, 34, PUTIH)


def tumpul():
    """Jempol Deyan diratakan ke kepalan: jempolnya sedang liburan."""
    for s in "LR":
        o = O("DEYAN_Hand_" + s); o.data = o.data.copy(); M = o.matrix_world; N = M.inverted()
        for v in o.data.vertices:
            p = M @ v.co
            if p.y < -.055: p.y = -.055 + (p.y + .055) * .12; v.co = N @ p


def A04(n):
    teras("sore"); deyan((-.05, -.05, F), 0, smile=.6, blink=.15); hp(.22, .62, geser=3); tumpul(); muat(LIBUR, "PROP_LiburL", "PROP_LiburR")
    ac = L_("DEYAN_POSE_Jempol"); setel("DEYAN", ac, 130)
    for s, k in (("L", 1), ("R", -1)):
        p = titik("DEYAN", "hand." + s, (k * .565, -.03, .735)); taruh(f"LIBUR{s}_Root", p + V((0, -.075, .022)), (0, 0, k * 4)); O(f"LIBUR{s}_Root").scale = (1.35,) * 3; pegang(f"LIBUR{s}_Root", "DEYAN", "hand." + s)
        G(f"LIBUR{s}_Root", s=K((1, .001), (92, .001), (112, 1), e="b"), ry=GTR(16, 104, 26, 26))
    gerak("DEYAN", (1, P_("DEYAN_POSE_Netral")), (84, P_("DEYAN_POSE_Netral")), (104, ac)); napas("DEYAN")
    tb("DEYAN", "head", y=K((1, 0), (16, 20), (34, -20), (50, 0)), z=[K((50, 0), (108, 0), (124, 10), (142, -10), (160, 0))], x=HIT(4, 104, naik=8)); prop("DEYAN_Root", "smile", K((1, .5), (50, .5), (66, 1), (108, .6), (126, .1), (n, .1)))
    prop("DEYAN_Root", "brow_up", K((1, .2), (108, .2), (124, .9))); prop("DEYAN_Root", "look_x", K((108, 0), (122, .8), (134, .8), (146, -.8), (158, -.8), (166, 0))); kedip("DEYAN", 52, 116, 162)
    t = mata("DEYAN"); kamera("S04", t, 0, 0, 1.9); kam((1, dict(h=1.70)), (84, dict(h=1.62)), (106, dict(h=2.0)), (n, dict(h=1.9))); tiga(t, -35, 26, HANGAT, 34, PUTIH)


def A05(n):
    muat(LIBUR, "PROP_LiburanGarut"); langit((.72, .86, .98), (.22, .50, .92), .75)
    for i, ph in ((1, 0), (2, .4)):
        r = f"JEMPOL{i}_Root"; G(r, lz=SIN(.016, 62, ph=ph), ry=SIN(5, 74, ph=ph), rz=SIN(7, 90, ph=ph)); G(r, s=lambda t, ph=ph: 1 + .02 * math.sin(t / 31 * 6.283 + ph * 6))
    l = lampu((-3, -4, 6), (0, 0, 0), 3.0, (1, .95, .84), 2, "SUN"); kamera("S05", (0, .05, .36), -14, 8, 2.1, uv=(.44, .50), tembus=False); O("CAM_S05").data.dof.use_dof = False; kam((1, dict(az=-17)), (n, dict(az=-11, h=1.95)))
    for o in bpy.data.objects:
        if o.name.startswith("GRT_Uap"): o.hide_render = True
    [uap((x, .2, .15), 5, .16, .8) for x in (-.3, .4)]


def A06(n):
    teras("sore"); deyan(D0, smile=.8, blink=.12); hp(D0.x, geser=3); laju, f0 = 2.1, 0     # tiga geseran: puncak di "baru", "tilu", "kali geser"
    gerak("DEYAN", (1, L_("DEYAN_POSE_Geser", laju, f0)), (84, L_("DEYAN_POSE_Geser", laju, f0)), (90, P_("DEYAN_POSE_Geser", 1))); g = GESER(laju, f0, 3); prop("HP_Root", "geser", lambda t: g(min(t, 84)))
    prop("HP_Root", "keranjang", K((1, 0), (74, 1), (84, 0), e="c")); prop("HP_Root", "getar", K((84, 0), (100, 1))); portal(n, 84, 104, 55)
    prop("DEYAN_Root", "smile", K((1, .8), (92, .8), (104, .1))); prop("DEYAN_Root", "brow_up", K((90, .2), (102, 1))); kedip("DEYAN", 50)
    t = V((D0.x, .25, 1.35)); kamera("S06", t, 58, -4, 2.75, uv=(.50, .55)); tiga(mata("DEYAN"), 20, 30, HANGAT, 26, PUTIH)


def A07(n):
    teras("sore"); deyan(D0 + V((-.12, -.10, 0)), smile=-.2, blink=0, brow_up=1); hp(D0.x + .12, portal=1, getar=.6); H = O("HP_Root").location; sc = 1.0
    siluman((H.x + .13, H.y + .30, F), 0, sc, menganga=0, noodle_sway=1); a = P_("POSE_Netral")
    P1 = ubah("MIE", a, L=((.26, -.05, 1.05), (1, .2, -.4), (0, -1, 0)), R=((-.16, -.05, 1.12), (-1, .2, -.4), (0, -1, 0)))
    P2 = ubah("MIE", a, L=((.27, -.36, 1.16), (1, .1, -.5), (.1, -1, .55)), R=((-.13, -.36, 1.24), (-1, .1, -.5), (-.1, -1, .55)))
    P3 = ubah("MIE", a, L=((.27, -.44, 1.06), (1, .1, -.5), (0, -.75, -.9)), R=((-.11, -.42, 1.13), (-1, .1, -.5), (0, -.75, -.9)))
    gerak("MIE", (1, P1), (34, P2), (58, P2), (70, P3), (n, P3)); G("MIE_Root", ly=K((1, .22), (34, -.14), (70, -.20), (n, -.38))); tb("MIE", "hand.L", x=SIN(9, 13, 20, 70)); tb("MIE", "hand.R", x=SIN(9, 13, 20, 70, ph=.4)); prop("MIE_Root", "nyala", lambda t: .8 + .2 * math.sin(t * .7)); prop("MIE_Root", "menganga", K((70, 0), (110, .8)))
    gerak("DEYAN", P_("DEYAN_POSE_Geser", 1)); prop("DEYAN_Root", "look_x", K((1, 0), (30, .9))); tb("DEYAN", "head", z=K((1, 4), (60, 4), (104, 22))); tb("DEYAN", "chest", y=lambda t: .5 * math.sin(t * 1.7)); prop("DEYAN_Root", "mouth_open", K((40, 0), (76, .35)))
    portal(n, 0, 1, 34); t = V((-.225, -.1, F + 1.42)); kamera("S07", t, 13, -7, 1.62, uv=(.50, .64)); O("CAM_S07").data.dof.use_dof = False; kam((1, {}), (n, dict(h=1.42))); getar(rz=GTR(.7, 34, 6, 12)); tiga(mata("DEYAN"), -10, 16, HANGAT, 16, HIJAU, 3)


def mini(p, rz=0, sc=.155, **k):
    """Siluman kecil dan sandalnya; p = pijakan di bahu."""
    siluman(p, rz, sc, **k); O("MIE_Root").location.z = p[2] + .02 * sc; muat(PROPS, "PROP_SandalMini"); taruh("SANDAL_Root", p, (0, 0, rz), .30)


def bahu():
    """Titik tertinggi jaket di sisi telinga kiri Deyan (dunia)."""
    segar(); dg = bpy.context.evaluated_depsgraph_get(); q = O("DEYAN_Root").matrix_world.translation
    for dx in (.30,):
        hit, p, nr, i, o, m = bpy.context.scene.ray_cast(dg, q + V((dx, .02, 1.50)), V((0, 0, -1))); print("QA bahu", o and o.name, tuple(round(x, 3) for x in p - q)); return p


def A08(n):
    teras("sore"); deyan((-.2, 0, F), 0, smile=-.1, blink=.1, brow_up=.6); gerak("DEYAN", P_("DEYAN_POSE_Netral")); p = bahu(); p1 = V((p.x, p.y, p.z)); mini(p1, -62, noodle_sway=1, goyang=1)
    # jalan dari ujung bahu ke telinga (f1-108), berhenti, melayang keluar dari sandal (f130-150), membungkuk merapikan sandal
    X = K((1, .17), (108, .0), e="l"); dz = lambda t: -.42 * max(0, X(t)) ** 1.0  # noqa: E731
    lompat = lambda t: .016 * abs(math.sin(t / 27 * math.pi)) if t < 108 else 0.  # noqa: E731
    gerak("MIE", (1, P_("POSE_Netral")), (128, P_("POSE_Netral")), (146, P_("POSE_Panik"))); G("MIE_Root", lx=[X, K((126, 0), (150, -.055))], lz=[dz, lompat, HIT(.03, 138, naik=10, turun=14), K((150, 0), (166, .012))], ry=lambda t: 7 * math.sin(t / 27 * math.pi) * (t < 108), rz=K((108, 0), (126, 40), (150, 40), (170, 8)))
    tb("MIE", "spine", x=[K((150, 0), (168, 34), (200, 34), (n, 10))]); G("SANDAL_Root", lx=X, lz=[dz, lambda t: .010 * abs(math.sin(t / 27 * math.pi)) * (t < 108)], rz=[K((1, 0), (134, 0), (140, 22), (170, 22), (184, 0)), lambda t: 9 * math.sin(t / 27 * math.pi) * (t < 108)])
    prop("DEYAN_Root", "look_x", K((1, .2), (60, .5), (100, 1))); prop("DEYAN_Root", "look_y", K((60, 0), (100, -.5))); kedip("DEYAN", 118, 122)
    prop("MIE_Root", "nyala", lambda t: .9); t = p1 + V((.02, 0, .10)); kamera("S08", t, 38, 4, .62, uv=(.56, .53)); c = O("CAM_S08").data; c.dof.aperture_fstop = 9; tiga(t, 10, 5, HANGAT, 6, HIJAU, 1.6, r=1.1)


def A09(n):
    teras("sore"); deyan((-.2, 0, F), 0, smile=-.1, blink=.1, brow_up=.6); gerak("DEYAN", P_("DEYAN_POSE_Netral")); p = bahu(); mini(p, -30, noodle_sway=1); G("SANDAL_Root", lz=lambda t: .002, rz=lambda t: 34.)
    s = ubah("MIE", P_("POSE_Netral"), R=((-.24, -.24, 1.12), (-1, 0, -.6), (-.1, -.3, 1))); gerak("MIE", (1, P_("POSE_Netral")), (14, P_("POSE_Netral")), (26, s), (80, s), (90, P_("POSE_Netral")))
    q = titik("DEYAN", "head", (.225, .0, 1.575)); r = O("MIE_Root").location.copy(); d = q - r; e = K((92, 0), (112, 1), e="g")
    G("MIE_Root", lx=lambda t: -.045 + (d.x + .045) * e(t), ly=lambda t: d.y * e(t), lz=lambda t: .010 + d.z * e(t), ry=K((92, 0), (110, -80)), sx=K((92, 1), (100, .5), (113, .05), (114, .001)), sy=K((92, 1), (100, .5), (113, .05), (114, .001)), sz=K((92, 1), (100, 1.5), (112, .5), (114, .001)))
    tb("MIE", "spine", x=[HIT(20, 34, 62, naik=10, turun=16)]); tb("MIE", "hand.R", y=SIN(16, 16, 26, 82)); prop("MIE_Root", "menganga", lambda t: .5 * abs(math.sin(t * .22)) * (17 < t < 92))
    prop("DEYAN_Root", "look_x", K((1, 1), (112, 1), (120, 0))); prop("DEYAN_Root", "look_y", K((1, -.3), (112, -.3), (120, 0))); prop("DEYAN_Root", "blink", K((1, .05), (108, .05), (113, 1), (118, 1), (124, 0))); tb("DEYAN", "head", y=[HIT(-7, 114, naik=5, turun=10)], z=GTR(5, 113, 7, 9)); kk = K((1, -.1), (108, -.1), (116, -.7)); prop("DEYAN_Root", "smile", kk)
    t = mata("DEYAN"); kamera("S09", t, 14, 1, 1.0, uv=(.32, .67)); O("CAM_S09").data.dof.aperture_fstop = 8; tiga(t, -25, 15, HANGAT, 18, HIJAU)


def A10(n):
    teras("sore"); deyan((-.1, 0, F), 0, smile=.2, blink=.1, brow_up=.4); gerak("DEYAN", P_("DEYAN_POSE_Netral")); napas("DEYAN")
    # "ngabangus": mencoba bicara dua kali; "yang keluar mie": mie meluncur
    b = lambda t: HIT(.7, 22, 38, naik=8, turun=8)(t) if t < 56 else K((56, 0), (66, 1))(t)  # noqa: E731
    prop("DEYAN_Root", "mouth_open", b); prop("DEYAN_Root", "mie_mulut", K((1, 0), (64, 0), (104, 1), (118, .92), (n, 1))); prop("DEYAN_Root", "brow_up", K((1, .3), (62, .3), (72, 1))); prop("DEYAN_Root", "smile", K((1, .3), (62, 0), (76, -.2)))
    prop("DEYAN_Root", "look_y", K((1, 0), (88, 0), (98, -1), (128, -1), (138, 0))); prop("DEYAN_Root", "blink", lambda t: max(.05, 1 - abs(t - 50) / 5, 1 - abs(t - 132) / 5, 1 - abs(t - 142) / 5)); tb("DEYAN", "head", x=[HIT(-5, 22, 38, naik=8, turun=8), K((60, 0), (72, -7), (100, 3))], z=SIN(2, 30, 10, 56))
    t = mata("DEYAN"); kamera("S10", t, 12, -5, 1.12, uv=(.44, .69)); kam((1, {}), (n, dict(h=1.0))); tiga(t, -35, 18, HANGAT, 28, PUTIH)


def A11(n):
    teras("sore"); deyan((-.1, 0, F), 0, smile=-.3, blink=.1, brow_up=1, kuah=1, mie_mulut=1, mouth_open=.85); gerak("DEYAN", P_("DEYAN_POSE_Netral")); napas("DEYAN"); tb("DEYAN", "head", z=lambda t: -8., x=lambda t: 4.)
    prop("DEYAN_Root", "look_x", K((1, 0), (44, 0), (56, .9), (n, .9))); prop("DEYAN_Root", "look_y", K((44, 0), (56, -.8))); kedip("DEYAN", 20, 70, 78); M = titik("DEYAN", "head", (.10, -.20, 1.35))
    m = mangkok("Tadah", M + V((.05, -.10, -.17)), 1.25); G(m, lx=K((30, .5), (54, 0), e="k"), lz=[K((30, -.14), (54, 0)), SIN(.004, 40)], ry=K((30, 14), (56, 0))); uap(M + V((.05, -.10, .0)), 5, .035, .22)
    teman(1, (.62, -.42, F), -70); d = O("TMN1_Root"); w = O("TMN1_Root").matrix_world.inverted() @ (m.matrix_world.translation + V((.07, .01, -.02))); s_ = ubah("TMN1", P_("TMN1_POSE_Netral"), R=(w + V((0, .06, 0)), (-1, .3, -.8), (w - (d.matrix_world.inverted() @ V((.62, -.42, 1.2)))).normalized())); gerak("TMN1", s_); G("TMN1_Root", lx=K((30, .5), (54, 0), e="k"), lz=K((30, -.14), (54, 0)))
    t = mata("DEYAN"); kamera("S11", t, 34, 2, .84, uv=(.44, .70)); O("CAM_S11").data.dof.aperture_fstop = 6; tiga(t, -5, 15, HANGAT, 24, PUTIH)


def A12(n):
    teras("sore"); C = V((0, -1.55, 0)); deyan(C, 0, smile=-.3, blink=.1, brow_up=.9, kuah=1, mie_mulut=1, mouth_open=.85); gerak("DEYAN", P_("DEYAN_POSE_Netral")); napas("DEYAN"); prop("DEYAN_Root", "look_x", lambda t: math.sin(t / 26 * 6.283) if t < 128 else 0.); kedip("DEYAN", 60, 150, 158)
    st, r = 130, .92
    for i, (akhir, ph) in enumerate(((224, 0), (316, 20), (62, 40)), 1):
        P = f"TMN{i}"; teman(i, C, 0, blink=.05, brow_up=1); th = lambda t, a=akhir: a - 400 * (1 - K((1, 0), (st, 1), e="l")(t))  # noqa: E731
        gerak(P, (1, L_(f"{P}_POSE_Panik", 1.7, ph)), (st - 2, L_(f"{P}_POSE_Panik", 1.7, ph)), (st + 7, P_(f"{P}_POSE_Netral"))); rr = r * (1.0 if i < 3 else .95)
        G(P + "_Root", lx=lambda t, th=th, rr=rr: rr * math.cos(R(th(t))), ly=lambda t, th=th, rr=rr: rr * math.sin(R(th(t))), rz=lambda t, th=th, i=i: th(t) + 180 + K((st - 4, 0), (st + 10, 90))(t), lz=HIT(.03, st + 4, naik=5, turun=7))
        prop(P + "_Root", "mouth_open", lambda t, ph=ph: K((st, 1), (st + 8, 0))(t) * (.6 + .3 * math.sin(t * .5 + ph))); prop(P + "_Root", "smile", K((st, -.4), (st + 34, -.1), (st + 50, .25))); prop(P + "_Root", "brow_up", K((st, 1), (st + 36, .4))); kedip(P, st + 24 + 5 * i, dasar=.08); tb(P, "head", x=GTR(8, st + 3, 10, 8))
    t = C + V((0, 0, 1.50)); kamera("S12", t, 0, 17, 3.35, uv=(.50, .63), tembus=False); getar(rz=lambda t: .35 * math.sin(t * .5) * (t < st)); tiga(t, -35, 60, HANGAT, 60, PUTIH, 10, r=2.4)


def A13(n):
    teras("sore"); teman(1, (-.10, -1.35, 0), 6, blink=.12, smile=.3); teman(2, (.52, -.72, 0), -8, blink=.12, smile=.4); teman(3, (-.70, -.62, 0), 10, blink=.12, smile=.4)
    tl = P_("TMN1_POSE_Telunjuk", 1); isi("TMN1_Root", telunjuk=1); gerak("TMN1", (1, P_("TMN1_POSE_Mangkok")), (8, P_("TMN1_POSE_Mangkok")), (24, tl)); m = mangkok("Pesan", (.085, -.335, .975), 1., "TMN1_Root"); G(m, lx=K((1, -.085), (8, -.085), (24, 0)), lz=K((1, -.02), (8, -.02), (24, 0)))
    prop("TMN1_Root", "telunjuk", K((1, 0), (14, 1), e="c")); tb("TMN1", "hand.R", y=[SIN(22, 15, 58, 96)]); tb("TMN1", "head", z=[SIN(9, 24, 60, 100)], x=[HIT(5, 26, naik=8), HIT(4, 112, naik=6)]); napas("TMN1"); bicara("TMN1", (22, 46), (61, 122)); prop("TMN1_Root", "smile", K((1, .2), (20, .6), (n, .7))); kedip("TMN1", 52, 118)
    for i, x in ((2, 0), (3, 0)): P = f"TMN{i}"; gerak(P, P_(P + "_POSE_Mangkok")); napas(P, i * .3); mangkok(f"Antre{i}", (0, -.335, .955), 1., P + "_Root"); tb(P, "head", x=HIT(6, 34 + 8 * i, 118, naik=7)); kedip(P, 40 + 15 * i)
    # sawi terlempar pada kata "sawi" (30,64 dtk = f96)
    s0 = m.matrix_world.translation + V((0, 0, .11)); src = next(o for o in m.instance_collection.objects if o.name.startswith("Mkk_Sawi"))
    for j in range(2):
        o = bpy.data.objects.new(f"SawiTerbang{j}", src.data); bpy.context.scene.collection.objects.link(o); o.location = s0; c = sum((V(v) for v in src.bound_box), V()) / 8; o.data = src.data.copy(); o.data.transform(Matrix.Translation(-c)); f0 = 94 + 7 * j; v = V((1.0 - .35 * j, -.5, 1.9))
        G(o, lx=lambda t, f0=f0, v=v: v.x * max(0, t - f0) / 60, ly=lambda t, f0=f0, v=v: v.y * max(0, t - f0) / 60, lz=lambda t, f0=f0, v=v: v.z * max(0, t - f0) / 60 - 2.6 * (max(0, t - f0) / 60) ** 2, rx=lambda t, f0=f0: 700 * max(0, t - f0) / 60, rz=lambda t, f0=f0: 420 * max(0, t - f0) / 60, s=K((1, .001), (f0, 1.5), e="c"))
    t = mata("TMN1"); kamera("S13", t, 8, 2, 1.42, uv=(.56, .70)); O("CAM_S13").data.dof.aperture_fstop = 5; kam((1, {}), (n, dict(h=1.33))); tiga(t, -35, 24, HANGAT, 30, PUTIH)


def malam_teras():
    teras("malam"); muat(LIBUR, "PROP_LampuPosko"); taruh("LAMPU_Root", (0, -.42, 2.32)); O("LAMPU_Root")["nyala"] = 0.


def cahaya_hantu(t, hijau=16, rim=40, muka=4):
    lampu(t + V((.1, -1.0, -1.25)), t, hijau, HIJAU, .9); lampu(t + V((-1.3, .5, .25)), t, rim, BIRU, .5); lampu(t + V((1.3, .5, .2)), t, rim, (.35, 1, .6), .5); lampu(t + V((-.8, -1.6, .5)), t, muka, (.6, .75, 1), 1.)


def A14(n):
    malam_teras(); deyan((0, .12, F), 0, blink=1, smile=-.2); gerak("DEYAN", P_("DEYAN_POSE_Netral")); tb("DEYAN", "head", x=lambda t: 24.); tb("DEYAN", "chest", x=lambda t: 5., y=SIN(1.5, 200)); f = lambda t: 1. if t < 52 else (.15 if (t % 9) < 4 else 1.) if t < 78 else 1. if t < 100 else (.1 if (t % 7) < 4 else .8) if t < 116 else 0.  # noqa: E731
    f.loncat = True; prop("LAMPU_Root", "nyala", f); G("LAMPU_Root", ry=SIN(3.5, 130), rx=SIN(1.5, 170)); t = V((0, .05, 1.95)); kamera("S14", t, 0, -9, 2.75, uv=(.50, .66), tembus=False); kam((1, {}), (n, dict(h=2.5)))
    q = V((0, .1, 1.5)); lampu(q + V((-1.5, .5, .1)), q, 30, BIRU, .5); lampu(q + V((1.5, .5, .1)), q, 24, BIRU, .5); lampu(q + V((-.5, -2.0, .1)), q, 9, BIRU, 1.4); w = lampu(q + V((.2, -1.5, .1)), q, 0, HANGAT, 1.); nyala(w, lambda t: 9 * f(t))


NAIK = .42


def A15(n):
    malam_teras(); G("LAMPU_Root", s=lambda t: .001); deyan((0, .12, F), 0, blink=1, smile=-.1); L = ubah("DEYAN", P_("DEYAN_POSE_Netral"), L=((.62, -.12, .92), (1, .5, 0), (.5, -.5, -.7)), R=((-.62, -.12, .92), (-1, .5, 0), (-.5, -.5, -.7)))
    gerak("DEYAN", (1, P_("DEYAN_POSE_Netral")), (30, P_("DEYAN_POSE_Netral")), (92, L)); G("DEYAN_Root", lz=[K((16, 0), (98, NAIK)), lambda t: SIN(.022, 110)(t) * min(1, t / 98)]); tb("DEYAN", "head", x=K((1, 24), (92, 22), (118, -4), (n, -6)))
    prop("DEYAN_Root", "mie_rambut", K((30, 0), (108, 1))); prop("DEYAN_Root", "mata_merah", lambda t: K((112, 0), (120, 1))(t) * (.85 + .15 * math.sin(t * .8))); prop("DEYAN_Root", "blink", K((1, 1), (110, 1), (118, 0))); prop("DEYAN_Root", "smile", K((120, -.1), (170, .7)))
    for s, k in (("L", 1), ("R", -1)): tb("DEYAN", "foot." + s, x=K((16, 0), (60, 28)))
    c = V((0, .12, F + 1.56)); t = c + V((0, -.15, 0)); kamera("S15", t, 0, -4, 3.25, uv=(.50, .60), tembus=False); kam((1, {}), (90, dict(t=t + V((0, 0, NAIK)), h=3.15, uv=(.50, .72))), (n, dict(t=t + V((0, 0, NAIK)), h=1.7, el=-9, uv=(.50, .665)))); cahaya_hantu(c + V((0, 0, NAIK)), 10, 40, 5)
    l = lampu(c + V((0, -.6, NAIK + .05)), c + V((0, 0, NAIK)), 0, MERAH, .3); nyala(l, K((112, 0), (122, .7)))


def A16(n):
    teras("malam")
    for i, (x, y) in enumerate(((.36, -1.86), (0, -1.46), (-.36, -1.92)), 1):
        P = f"TMN{i}"; teman(i, (x, y, 0), 180, blink=0, brow_up=1, smile=0); jerit(P, K((4 + i, 0), (13 + i, 1), (112, 1), (124, .7))); prop(P + "_Root", "brow_up", K((4, .5), (13, 1.8))); a, z = P_(P + "_POSE_Netral"), P_(P + "_POSE_Mangkok"); d = ubah(P, z, L=((.115, -.29, 1.10), (1, .2, -.8), None), R=((-.115, -.29, 1.10), (-1, .2, -.8), None)); gerak(P, (1, z), (8, z), (16, d)); m = mangkok(f"Mk{i}", (0, -.335, .955), 1., P + "_Root"); G(m, lz=[K((8, 0), (16, .13)), lambda t: .006 * math.sin(t * 1.9 + i) * (t > 14)], ry=lambda t, i=i: 4 * math.sin(t * 1.3 + i) * (t > 14))
        prop(P + "_Root", "mouth_open", lambda t, i=i: K((4 + i, .1), (13 + i, 2.3), (108, 2.3), (120, 1.2))(t) * (.92 + .08 * math.sin(t * .9 + i))); tb(P, "head", x=[K((4 + i, 6), (13 + i, -9)), lambda t, i=i: 1.3 * math.sin(t * 1.5 + i)]); G(P + "_Root", lz=HIT(.05, 12 + i, naik=6, turun=9))
    t = V((0, -1.6, 1.46)); kamera("S16", t, 180, 9, 1.9, uv=(.50, .66), tembus=False); O("CAM_S16").data.dof.use_dof = False; kam((1, dict(h=2.1)), (14, dict(h=1.85)), (n, dict(h=1.72))); getar(rz=RIAK(.7), rx=RIAK(.25, 2), lx=lambda t: .006 * math.sin(t * 1.1) * (10 < t < 108))
    lampu(t + V((0, 1.5, .4)), t, 16, MERAH, .8); lampu(t + V((.7, 1.6, .9)), t, 26, (1, .86, .7), .8); lampu(t + V((-1.2, -1.1, .9)), t, 50, BIRU, .7); lampu(t + V((1.2, -1.1, .9)), t, 40, BIRU, .7)
    for x, y, e in ((-2.4, -5.0, 60), (2.6, -5.6, 60)): lampu((x, y + 1, 2.4), (x * .8, y - 1, 0), e, (.3, .45, .9), 2.)


def melayang(loc, rz=0, src=None, **k):
    deyan(loc, rz, **{**dict(mata_merah=1, mie_rambut=1, blink=0, smile=.35), **k}); gerak("DEYAN", src or P_("DEYAN_POSE_Netral")); G("DEYAN_Root", lz=SIN(.022, 110)); [tb("DEYAN", "foot." + s, x=lambda t: 28.) for s in "LR"]; tb("DEYAN", "head", y=SIN(2.5, 140)); prop("DEYAN_Root", "mata_merah", lambda t: .85 + .15 * math.sin(t * .8))


def A17(n):
    teras("malam"); melayang((0, .12, F + NAIK)); a = P_("DEYAN_POSE_Netral"); muat(PROPS, "PROP_BotolSambal", "PROP_NotaPesanan"); pk = {}
    for nm, l, r in (("0", .95, .95), ("1", .95, 1.22), ("2", 1.20, 1.10)): pk[nm] = ubah("DEYAN", a, R=((-.40, -.40, r), (-1, .3, -.7), (.15, -.4, 1)), L=((.40, -.40, l), (1, .3, -.7), (-.15, -.4, 1)))
    setel("DEYAN", pk["2"]); o = O("DEYAN_Root").matrix_world
    taruh("SAMBAL_Root", titik("DEYAN", "hand.R", (-.565, -.03, .70)) + V((0, -.03, -.02)), (0, 0, 8), 1.35); pegang("SAMBAL_Root", "DEYAN", "hand.R"); taruh("NOTA_Root", titik("DEYAN", "hand.L", (.565, -.03, .70)) + V((-.03, -.05, -.02)), (-8, 0, -6), 1.55); pegang("NOTA_Root", "DEYAN", "hand.L")
    gerak("DEYAN", (1, a), (14, pk["0"]), (66, pk["0"]), (80, pk["1"]), (100, pk["1"]), (112, pk["2"]), (n, pk["2"])); [tb("DEYAN", "foot." + s, x=lambda t: 28.) for s in "LR"]
    tb("DEYAN", "head", y=[K((62, 0), (78, 9), (100, 9), (112, -9), (136, -9), (150, 0))], x=[K((1, -4), (20, 5), (n, 6)), HIT(4, 142, naik=8)]); bicara("DEYAN", (13, 56), (71, 146), amp=.5, per=14); prop("DEYAN_Root", "smile", K((1, .2), (140, .3), (156, .9)))
    prop("DEYAN_Root", "look_x", K((62, 0), (74, -.7), (100, -.7), (110, .7), (134, .7), (142, 0)))
    t = mata("DEYAN"); kamera("S17", t, 0, -9, 2.2, uv=(.50, .70), tembus=False); O("CAM_S17").data.dof.aperture_fstop = 7; cahaya_hantu(t, 9, 30, 3); lampu(t + V((-.5, -1.3, .1)), t + V((0, -.3, -.3)), 9, HANGAT, .6)


def A18(n):
    teras("malam"); melayang((.46, -1.05, .24), -34); teman(2, (-.52, -1.30, 0), 74, blink=.1, brow_up=.6, smile=-.2); muat(PROPS, "PROP_Garam", "PROP_GaramTabur")
    lempar = 74; f = K((1, 1), (18, 9), (58, 23), (lempar, 31), (104, 44), (n, 50), e="l"); gerak("TMN2", lambda t: baca("TMN2_POSE_Tabur", f(t)))
    for r, p in (("GARAM_Root", (.085, -.325, .975)), ("TABUR_Root", (-.19, -.52, 1.36))): O(r).parent = O("TMN2_Root"); O(r).matrix_parent_inverse.identity(); O(r).location = p
    O("TABUR_Root").scale = (1.5,) * 3; O("TABUR_Root").rotation_euler.x = R(-24)
    prop("TABUR_Root", "tabur", K((lempar - 1, 0), (n + 20, .62), e="l")); kt = K((1, .001), (lempar, 1), e="c"); G("TABUR_Root", s=kt)
    prop("DEYAN_Root", "smile", K((1, .35), (88, .3), (104, -.3))); prop("DEYAN_Root", "blink", lambda t: K((86, 0), (94, .7), (n, .6))(t)); prop("DEYAN_Root", "brow_up", K((70, .2), (92, .9))); tb("DEYAN", "head", x=K((82, 0), (94, -9), (n, -5)))
    t = mata("DEYAN"); kamera("S18", V((0, -1.2, 1.40)), -12, 1, 2.25, uv=(.50, .60), tembus=False); O("CAM_S18").data.dof.use_dof = False; kam((1, {}), (n, dict(h=2.05))); cahaya_hantu(t, 10, 34, 8); q = titik("TMN2", "chest"); lampu(q + V((-.4, -1.5, .7)), q, 24, HANGAT, .7); lampu((0, .1, 2.2), (0, -1.2, 1.4), 40, PUTIH, .3)


def A19(n):
    teras("malam"); teman(2, (-.10, -1.55, 0), 0, blink=.1, brow_up=.4, smile=0); melayang((.46, .25, F + .12), -6, blink=.45, smile=-.3); a = P_("TMN2_POSE_Mangkok"); m = mangkok("Icip", (0, -.335, .955), 1.05, "TMN2_Root")
    U = ubah("TMN2", a, L=((.125, -.27, 1.345), (1, .3, -.6), (-.3, -.6, .5)), R=((-.125, -.27, 1.345), (-1, .3, -.6), (.3, -.6, .5)), head=(0, -.02, 1)); B = ubah("TMN2", a, L=((.13, -.32, 1.12), (1, .3, -.6), None), R=((-.13, -.32, 1.12), (-1, .3, -.6), None))
    gerak("TMN2", (1, B), (6, B), (22, U), (56, U), (74, B)); G(m, ly=K((1, 0), (6, 0), (22, -.012), (56, -.012), (74, 0)), lz=K((1, .165), (6, .165), (22, .345), (56, .345), (74, .165)), rx=K((8, 0), (24, 30), (54, 38), (70, 0))); tb("TMN2", "head", x=[K((8, 0), (24, -8), (54, -10), (72, 2)), HIT(11, 106, 122, 138, naik=7, turun=9)])
    prop("TMN2_Root", "blink", lambda t: max(K((20, .1), (28, .9), (54, .9), (66, 0), (100, 0), (112, .75), (146, .75))(t), 0)); prop("TMN2_Root", "brow_up", K((60, .3), (72, 1), (98, 1), (112, .5))); prop("TMN2_Root", "smile", K((76, -.1), (100, 0), (112, 1))); prop("TMN2_Root", "look_x", K((72, 0), (80, .6), (90, -.6), (100, 0)))
    uap(m.matrix_world.translation + V((0, 0, .26)), 4, .035, .22); prop("DEYAN_Root", "look_x", lambda t: -.5); prop("DEYAN_Root", "look_y", lambda t: -.4)
    t = mata("TMN2"); kamera("S19", t, 0, 1, 1.12, uv=(.33, .68), tembus=False); O("CAM_S19").data.dof.aperture_fstop = 5.6; kam((1, {}), (n, dict(h=1.04))); lampu(t + V((-.6, -1.2, .3)), t, 20, HANGAT, .7); lampu(t + V((.9, -.8, -.1)), t, 5, HANGAT, .8); lampu(t + V((-.7, 1.0, .6)), t, 30, BIRU, .5); d = mata("DEYAN"); lampu(d + V((.2, -.9, -.6)), d, 9, HIJAU, .6); lampu(d + V((.6, .8, .4)), d, 26, HIJAU, .5)


def A20(n):
    teras("malam"); tokoh("WOWO"); taruh("WOWO_Root", (-.44, -1.50, 0), (0, 0, 44)); isi("WOWO_Root", galak=.6, frown=.7, asap_kuping=.4); gerak("WOWO", P_("POSE_Galak")); melayang((.46, -1.05, .20), -42, smile=.3)
    tb("WOWO", "head", z=lambda t: 14., x=[HIT(6, 102, 122, 146, naik=6, turun=10), lambda t: -12.], y=SIN(3, 60, 90, 180)); tb("WOWO", "spine", x=HIT(3, 104, 146, naik=8)); bicara("WOWO", (98, 178), amp=.75, per=12); prop("WOWO_Root", "asap_fase", lambda t: (t / 60) % 1); prop("WOWO_Root", "asap_kuping", K((1, .2), (90, .5), (150, .9))); kedip("WOWO", 40, 88)
    prop("DEYAN_Root", "look_x", lambda t: -.6); prop("DEYAN_Root", "blink", lambda t: max(.0, 1 - abs(t - 70) / 5, 1 - abs(t - 184) / 5)); t = V((0, -1.25, 1.30)); kamera("S20", t, 10, -2, 2.75, uv=(.50, .56), tembus=False); kam((1, {}), (n, dict(h=2.5)))
    w, d = mata("WOWO"), mata("DEYAN"); lampu(w + V((-.5, -1.5, .5)), w, 22, HANGAT, .7); lampu(w + V((-.8, 1.1, .7)), w, 40, HANGAT, .5); cahaya_hantu(d, 12, 34, 4)


def A21(n):
    teras("malam"); melayang((-.02, -.9, .22), 0, smile=.1); tokoh("MIE"); isi("MIE_Root", nyala=0)
    for o in [x for x in list(bpy.data.collections["CHR_HantuMie_Siluman"].all_objects) if x]:
        if o.type not in ("EMPTY", "ARMATURE") and not (o.name.endswith("_R") and o.name.split("_")[1] in ("Lengan", "Pergelangan", "Telapak", "Jari", "Kuku", "Lonceng")):
            if o.animation_data: [o.driver_remove(q) for q in ("hide_render", "hide_viewport")]
            o.hide_render = o.hide_viewport = True
    # hanya tangan kanan siluman yang tampil; pangkalnya di dalam kerah
    sc = 1.0; b = V((-.02 + .10, -.9 - .03, .22 + 1.10)); taruh("MIE_Root", b - V((-.17, 0, .93)) * sc, (0, 0, 0), sc); a = P_("POSE_Netral"); P0 = ubah("MIE", a, R=((-.10, .0, .72), (0, 1, 0), (0, 0, -1))); P1 = ubah("MIE", a, R=((-.08, -.16, 1.20), (-.2, 1, .6), (0, -.3, 1))); P2 = ubah("MIE", a, R=((-.02, -.33, 1.08), (.2, .5, 1), (.1, -1, -.25)))
    gerak("MIE", (1, P0), (8, P0), (26, P1), (44, P2), (n, P2)); setel("MIE", P2); u = T("MIE_Rig", (0, 0, 0)); h = O("MIE_Rig").matrix_world @ O("MIE_Rig").pose.bones["hand.R"].tail; muat(PROPS, "PROP_StrukPanjang"); taruh("STRUK_Root", h + V((0, -.035, .02)), (0, 0, 0), h.z / 1.05 * 1.0); pegang("STRUK_Root", "MIE", "hand.R"); prop("STRUK_Root", "panjang", K((1, .02), (40, .02), (n - 4, 1), e="l")); G("STRUK_Root", s=K((1, .001), (30, .001), (44, 1)))
    prop("DEYAN_Root", "look_y", K((8, 0), (24, -1))); prop("DEYAN_Root", "brow_up", K((6, .2), (18, 1))); prop("DEYAN_Root", "mata_merah", K((1, 1), (n, .7))); tb("DEYAN", "head", x=K((6, 0), (22, -10)))
    t = h.copy(); d = mata("DEYAN"); kamera("S21", d, 14, 0, 1.45, uv=(.44, .72), tembus=False); O("CAM_S21").data.dof.use_dof = False; kam((1, {}), (44, dict(h=1.55)), (n, dict(h=2.15, uv=(.44, .80)))); cahaya_hantu(d, 6, 32, 3); lampu(h + V((-.5, -1.4, .3)), h, 7, HANGAT, .7)


def A22(n):
    teras("sore"); deyan((-.43, -.02, F), 0, smile=.85, blink=.12); hp(.24, .56, 12.5, keranjang=0); L = 60 / 45; gerak("DEYAN", L_("DEYAN_POSE_Geser", L, 0)); prop("HP_Root", "geser", lambda t: 3.)
    k = K((1, 0), (22, 1), (67, 2), (112, 3), (157, 4), e="c"); prop("HP_Root", "keranjang", k); prop("HP_Root", "getar", lambda t: HIT(1, 22, 67, 112, 157, naik=2, turun=12)(t)); kedip("DEYAN", 60, 140); prop("DEYAN_Root", "look_x", K((90, 0), (110, -.5), (150, -.5), (164, 0)))
    G("HP_Root", s=lambda t: 1 + .022 * HIT(1, 24, 69, 114, 159, naik=4, turun=10)(t)); O("HP_Root")["keranjang"] = 4.; prop("DEYAN_Root", "smile", K((1, .85), (196, .85), (212, .2)))
    t = V((.10, .45, F + 1.28)); kamera("S22", t, 0, 0, 2.7, uv=(.55, .64)); kam((1, {}), (150, dict(h=2.55)), (190, dict(h=2.2)), (n, dict(h=2.15))); tiga(mata("DEYAN"), -35, 22, HANGAT, 24, PUTIH)


def terang_lagi():
    """Malam, lampu posko menyala lagi."""
    teras("malam"); muat(LIBUR, "PROP_LampuPosko"); taruh("LAMPU_Root", (0, -.42, 2.32)); O("LAMPU_Root")["nyala"] = .55


def A23(n):
    terang_lagi(); deyan((-.42, -1.15, 0), 8, smile=-.1, blink=.1, brow_up=.9); gerak("DEYAN", P_("DEYAN_POSE_Netral")); napas("DEYAN"); siluman((.42, -1.2, 0), -14, 1.05, tas=1, noodle_sway=1, menganga=.1); gerak("MIE", (1, P_("POSE_Netral")), (70, P_("POSE_Netral")), (88, L_("MIE_POSE_Nagih"))); tb("MIE", "head", x=HIT(7, 92, 112, naik=7))
    muncul = [];
    for b in range(8):
        for q in range(5): muncul.append((b, q))
    for i, (b, q) in enumerate(muncul):
        m = mangkok(f"M{i:02d}", ((q - 2) * .40 + (.0 if b % 2 else .10), -1.75 - b * .36, 0), 1.55); m.rotation_euler.z = R(RNG.uniform(-40, 40)); f0 = 2 + i * 1.75; G(m, s=K((f0, .001), (f0 + 11, 1), e="b"), lz=HIT(.05, f0 + 7, naik=6, turun=8))
    prop("DEYAN_Root", "look_y", K((1, -.4), (60, -1))); prop("DEYAN_Root", "look_x", K((70, 0), (92, .8))); tb("DEYAN", "head", x=K((1, 0), (50, 9)), z=K((1, -12), (60, 12), (90, 16))); kedip("DEYAN", 30, 110)
    t = V((0, -1.2, 1.35)); kamera("S23", t, 0, 22, 2.6, uv=(.50, .72), tembus=False); kam((1, {}), (n - 14, dict(h=4.3, el=30, uv=(.50, .77))), (n, dict(h=4.4, el=30, uv=(.50, .77)))); lampu((-1.8, -3.6, 3.2), (0, -2, 0), 95, HANGAT, 1.); lampu((1.9, -.6, 2.2), (0, -1.6, .8), 70, BIRU, 1.); lampu((1.5, -4.5, 2.2), (0, -1.6, .8), 22, BIRU, 1.4)


def A24(n):
    terang_lagi(); deyan((-.30, -1.75, 0), 0, smile=.2, blink=.05, brow_up=.7); siluman((.52, -.86, 0), -34, 1.05, tas=1, noodle_sway=1, menganga=.15); gerak("MIE", L_("MIE_POSE_Nagih")); a, z = P_("DEYAN_POSE_Netral"), P_("DEYAN_POSE_Rebahan")
    gerak("DEYAN", (1, a), (48, a), (76, z), (n, z)); G("DEYAN_Root", rz=K((48, 0), (76, 50)), lx=K((48, 0), (76, .42)), lz=[HIT(.05, 80, naik=4, turun=8), lambda t: .012 * math.sin((t - 110) / 38 * 6.283) * (t > 110)]); prop("DEYAN_Root", "look_x", K((1, 0), (16, .9), (48, .9), (60, 0), (170, 0), (182, 1), (222, 1), (232, 0)))
    prop("DEYAN_Root", "masker", K((1, 0), (82, 0), (100, 1), (164, 1), (178, .45), (226, .45), (236, 1))); prop("DEYAN_Root", "blink", K((1, .05), (80, .05), (92, 1), (166, 1), (176, .2), (224, .2), (232, 1))); prop("DEYAN_Root", "mouth_open", lambda t: max(0, .45 * math.sin((t - 110) / 38 * 6.283)) * (104 < t < 166) + max(0, .45 * math.sin((t - 110) / 38 * 6.283)) * (t > 238)); prop("DEYAN_Root", "smile", K((60, .2), (90, .5)))
    tb("MIE", "head", x=[K((60, 0), (88, 20)), HIT(6, 124, 146, naik=8)], z=SIN(9, 40, 186, 226)); prop("MIE_Root", "worry", K((90, 0), (190, .9)))
    setel("DEYAN", z); q = mata("DEYAN"); setel("DEYAN", a); s = V((.18, -1.6, 1.30)); kamera("S24", s, 6, 14, 3.3, uv=(.50, .67), tembus=False); kam((1, {}), (50, {}), (84, dict(t=V((-.02, -1.25, .80)), az=-4, el=26, h=3.0, uv=(.50, .60))), (n, dict(t=V((-.05, -1.25, .78)), az=-6, el=27, h=2.75, uv=(.50, .60))))
    lampu((-1.6, -3.2, 2.6), (0, -1.4, .5), 62, HANGAT, 1.); lampu((1.9, -.6, 2.2), (0, -1.4, .8), 60, BIRU, 1.); lampu(q + V((.3, -.9, 1.5)), q, 16, HANGAT, .8)


def A25(n):
    terang_lagi(); deyan((-.33, -1.5, 0), 6, smile=.7, blink=.3); siluman((.34, -1.46, 0), -8, 1.08, tas=1, noodle_sway=1); gerak("MIE", P_("POSE_Netral")); a = P_("DEYAN_POSE_Netral"); r = O("DEYAN_Root").matrix_world.inverted() @ T("MIE_Root", (-.10, -.06, .96))
    b0 = ubah("DEYAN", a, L=(r + V((-.03, .0, .14)), (.6, .5, -.4), (1, -.1, .1))); b1 = ubah("DEYAN", a, L=(r + V((-.03, .0, .06)), (.6, .5, -.4), (1, -.1, -.35))); tepuk = lambda t: b1(t)  # noqa: E731
    gerak("DEYAN", (1, a), (4, a), (22, b0), (30, b1), (78, b1), (84, b0), (90, b1), (98, b0), (104, b1), (n, b1)); tb("DEYAN", "head", y=K((1, 0), (30, -6)), z=K((30, 0), (60, 18), (n, 20)), x=HIT(4, 72, 90, 104, naik=6)); bicara("DEYAN", (68, 138), amp=.6); prop("DEYAN_Root", "look_x", K((30, 0), (56, .8))); kedip("DEYAN", 50, 146)
    prop("MIE_Root", "nyala", lambda t: 1. if t < 92 else (.2 if t % 8 < 4 else .9) if t < 112 else K((112, .9), (122, 0))(t)); prop("MIE_Root", "worry", K((90, .1), (124, 1))); prop("MIE_Root", "mouth_open", K((110, 0), (124, .3))); prop("MIE_Root", "frown", K((100, 0), (126, 1))); tb("MIE", "head", x=[HIT(5, 30, 90, 104, naik=4, turun=8), K((112, 0), (142, 17))], z=K((40, 0), (60, -12), (112, -12), (140, 0))); G("MIE_Root", lz=[HIT(-.018, 30, 90, 104, naik=3, turun=9), K((112, 0), (144, -.05))]); prop("MIE_Root", "panic", K((112, 0), (130, .4)))
    t = V((.03, -1.6, 1.40)); kamera("S25", t, 0, 2, 2.1, uv=(.50, .63), tembus=False); O("CAM_S25").data.dof.use_dof = False; kam((1, {}), (n, dict(h=1.9))); lampu(t + V((-.8, -1.6, .7)), t, 26, HANGAT, .7); lampu(t + V((1.1, -1.3, .1)), t, 7, HANGAT, 1.); lampu(t + V((.9, 1.2, .7)), t, 44, BIRU, .6); lampu(t + V((-1., 1.2, .7)), t, 40, HANGAT, .6)


def A26(n):
    teras("pagi"); siluman(D0, 0, 1., deyan=1, noodle_sway=1, menganga=0, worry=0); hp(D0.x, .62, 11); f0 = 12; gerak("MIE", L_("MIE_POSE_Geser", 1.25, f0)); prop("HP_Root", "geser", GESER(1.25, f0)); tb("MIE", "head", y=SIN(4, 96), z=SIN(5, 130)); prop("MIE_Root", "smile", K((1, .6), (n, 1)))
    # Deyan menongol dari layar dan menepuk bahu siluman: cermin S01 (dikecilkan supaya muat di bingkai HP)
    deyan((D0.x + .23, .80, F + .42), 0, blink=.1, smile=.9); r = O("DEYAN_Root"); r.scale = (.70,) * 3; r.rotation_euler.x = R(20); bpy.context.view_layer.update()
    a = P_("DEYAN_POSE_Netral"); s = r.matrix_world.inverted(); w = lambda x, y, z: s @ V((D0.x + x, y, z))  # noqa: E731
    p0 = ubah("DEYAN", a, L=(w(.44, .40, F + 1.05), (1, .3, -.6), (0, -1, 0))); p1 = ubah("DEYAN", a, L=(w(.34, .12, F + 1.30), (1, .3, -.4), (0, -1, .25))); p2 = ubah("DEYAN", a, L=(w(.32, .10, F + 1.17), (1, .3, -.4), (0, -1, -.35)))
    G("DEYAN_Root", ly=K((70, 1.1), (102, 0)))      # menunggu di balik layar sampai portal terbuka
    gerak("DEYAN", (1, p0), (92, p0), (110, p1), (118, p2), (126, p1), (134, p2), (148, p2), (156, p1), (164, p2), (n, p2)); prop("HP_Root", "portal", K((62, 0), (78, .85), (n, .85))); tb("MIE", "head", x=HIT(5, 118, 134, 164, naik=4, turun=10)); tb("DEYAN", "head", z=K((104, 0), (124, -12)))
    t = V((D0.x, -.16, F + 1.32)); kamera("S26", t, 36, 2, 2.05); kam((1, {}), (n, dict(h=1.80))); tiga(t, 5, 26, PUTIH, 30, PUTIH, 4); h = O("HP_Root").location; l = lampu(V((h.x + .2, h.y - .3, h.z + .2)), t, 0, HIJAU, .7); nyala(l, K((66, 0), (90, 12)))


def susun(s):
    mulai(); n = panjang(s); globals()["A" + s[1:]](n); bakar(n); (ROOT / "scenes").mkdir(exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
    for i in bpy.data.images:
        if i.source == "FILE" and not i.packed_file: i.pack()
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / f"scenes/shot_{s}.blend"), compress=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; s = a[1]; n = panjang(s)
    if a[0] == "cek": susun(s); [p.unlink() for p in (ROOT / "qa/gerak").glob(s + "_*.png")]; gambar(s, [int(x) for x in a[2:]] or (1, n // 2, n), "gerak", 36, 10)
    else: bpy.ops.wm.open_mainfile(filepath=str(ROOT / f"scenes/shot_{s}.blend")); gambar(s, range(int(a[3]), min(int(a[4]), n) + 1, int(a[2])), "video", 36, 8)
    print("QA JADI", a)
