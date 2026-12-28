"""Animasi per shot, frame lokal (1 = awal shot), waktu kata dari VO.
blender -b -P shots_anim.py -- cek S01 [frame ...]      -> qa/gerak/S01_<frame>.png + scenes/shot_S01.blend
blender -b -P shots_anim.py -- video S01 langkah a b    -> qa/video/S01_<frame>.png (dari scenes/shot_S01.blend)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from adegan import *  # noqa
import random
HANGAT, PUTIH = (1, .86, .68), (1, .96, .9)
JR = .43                                       # jarak duduk antar anak
CEK = {"S01": (1, 72, 139), "S02": (1, 70, 132), "S03": (8, 66, 132, 215), "S04": (4, 60, 108), "S05": (1, 90, 165, 224)}


def duduk_bertiga(ek=("neutral", "neutral"), ganti=None, perut=0., **muka):
    pose("JULEK", "sit", (-JR, .02, 0), 0, ek[0])
    pose("ASEP", "sit", (0, .02, 0), 0, ek[1])
    orang("ABEL", "duduk", loc=(JR, .02, -.36), ganti=ganti or {}, perut=perut, **muka)
    orang_("ABEL", (1, "duduk", ganti or {}), loc=(JR, .02, -.36), rz=0)
    for P, x in (("JULEK", -JR), ("ASEP", 0)):
        for s, k in (("R", -1), ("L", 1)):
            tangan(P, s, (1, (x + k * .13, -.33, .765)))


def cahaya_kelas(t, kuat=1.):
    langit((.62, .72, .85), (.45, .62, .85), .24)
    O("LGT_Sun").data.energy = 3.6
    for i in range(4):
        O(f"LGT_Neon.{i}").data.energy = 10
    O("LGT_WindowFill").data.energy = 34
    x, y, z = t
    lampu((x - 1.5, y - 1.5, z + 1.1), t, 40 * kuat, HANGAT, .7)
    lampu((x + 1.6, y - 1.3, z + .3), t, 6 * kuat, (.78, .88, 1), 1.4)
    lampu((x + .9, y + 1.5, z + 1.3), t, 34 * kuat, PUTIH, .7)


def A01():
    kelas(-.62); muat_trio(); n = panjang("S01")
    B = V((0, -.10, 1.12))
    O("BEL_Root").location = B
    pose("JULEK", "sit", (-.345, .02, .015), 62, "kaget")
    pose("ASEP", "sit", (.355, .03, -.015), -62, "ketawa")
    kaki = dict(spine=(0, -.42, 1), neck=(0, -.55, 1), head=(0, -.42, 1))
    orang("ABEL", loc=(0, .45, 0), ganti=kaki, mouth_open=.8, brow_up=1., smile=-.6, blink=.25)
    # mulut Abel tepat di pinggir atas bel
    mu = titik_abel((0, -.14, 1.41)); ls = V((0, .45, 0)) + (B + V((.01, -.005, .195)) - mu)
    orang("ABEL", loc=ls, ganti=kaki)
    t = ganti_tangan(L=((.19, -.03, 1.27), (1, .3, .1)), R=((-.20, .02, 1.33), (-1, .3, .3)))
    orang_("ABEL", (1, (), {**kaki, **t}), (n, (), {**kaki, **t}), loc=ls, rz=0)
    for P, s1, s2, k in (("JULEK", "L", "R", -1), ("ASEP", "R", "L", 1)):
        tangan(P, s1, (1, B + V((k * .11, -.10, -.165)))); tangan(P, s2, (1, B + V((k * .15, .05, -.14))))
    gehu((-.20, -.50, .73), 8); O("GEHU_Root")["blink"] = 1.
    prop("BEL_Root", "gigit", K((1, 1), (74, 2), e="c")); prop("BEL_Root", "getar", lambda t: max(0, 1 - abs(t - 80) / 22) * .8)
    m = bahan_bel()
    for f, x, z in ((-9, -.17, .0), (-5, .17, .02), (30, .17, .02), (74, .17, 0), (76, -.17, .02), (78, 0, .18), (112, -.1, .1)):
        remah(B + V((x, -.09, z)), f, 9, (x * 2.2, -.45, .55), .5, (.005, .014), m)
    for P, ph, fs in (("JULEK", 0, (3, 76, 112)), ("ASEP", .4, (30, 74, 120))):
        napas(P, ph); kunyah(P, 8, 66, 15, 3.); kunyah(P, 84, n, 15, 3.); J("Head", P, x=HIT(7, *fs, naik=6, turun=14), y=SIN(2.5, 47, ph=ph)); J("Spine", P, x=HIT(3, *fs, naik=6, turun=14))
    tl("ABEL", "head", "x", SIN(3, 16), HIT(6, 78, naik=6)); tl("ABEL", "spine", "x", SIN(1.2, 60))
    prop("ABEL_Root", "mouth_open", lambda t: .55 + .4 * math.sin(t / 16 * 6.283)); air_mata(n)
    G("BEL_Root", rz=SIN(2.2, 15), lz=HIT(.012, 3, 74, 78, naik=4, turun=10))
    J("Head", "ASEP", z=K((1, 0), (120, 0), (n, 4)))
    SN.kamera("S01", B, -12, 3, 1.36)
    kam((1, dict(h=1.36)), (n, dict(h=1.20))); getar(rz=HIT(.5, 3, 76, naik=3, turun=12))
    cahaya_kelas(B)


def A02():
    kelas(); muat_trio(); n = panjang("S02")
    duduk_bertiga(("neutral", "neutral"), dict(neck=(0, .10, 1), head=(0, .60, 1)), .25, brow_up=.7, smile=.1)
    O("BEL_Root").location = (0, -.36, 1.0); O("BEL_Root")["gigit"] = 2.; O("BEL_Root").rotation_euler.x = R(-25)
    for s, k in (("R", -1), ("L", 1)):
        tangan("ASEP", s, (1, (k * .165, -.33, .97)))
    for P, ph in (("JULEK", 0), ("ASEP", .35)):
        O(f"{P}_Head").rotation_euler.x = R(-33); napas(P, ph); kunyah(P, 1, n, 19, 3.5)
    tl("ABEL", "head", "x", SIN(3, 21))
    prop("ABEL_Root", "mouth_open", lambda t: max(0, .35 * math.sin(t / 21 * 6.283)))
    J("Head", "JULEK", z=K((1, 0), (60, 0), (72, 14), (100, 14), (112, 0)))
    kedip(40, 96, P="JULEK"); kedip(64, P="ASEP")
    gehu((.36, -.66, .73), 6)
    SN.kamera("S02", (0, -.02, 1.12), 0, 37, 2.62, uv=(.52, .37))
    KA.load(KA.KELAS, "PROP_JamDinding")
    c = bpy.context.scene.camera; j = O("JAM_Root")
    j.location = titik_layar(.41, .70, 1.20)
    d = c.matrix_world.translation - j.location
    j.rotation_euler = (R(-24), 0, math.atan2(d.x, -d.y))
    c.data.dof.use_dof = False
    prop("JAM_Root", "detik", lambda t: 4 + math.floor(t / 60 + .35) + .25 * math.exp(-(((t / 60 + .35) % 1) * 14)) * math.cos((t / 60 % 1) * 60))
    G("JAM_Root", ry=SIN(1.2, 150))
    cahaya_kelas((0, 0, 1.1), 1.1); lampu(c.matrix_world.translation + V((-.5, .1, .1)), j.location, 9, PUTIH, .5)


def A03():
    kelas(-.60); muat_trio(); n = panjang("S03")
    kaki = dict(spine=(0, .06, 1))
    duduk_bertiga(("neutral", "neutral"), kaki, .55, smile=.5)
    for P in ("JULEK", "ASEP"):
        for o in bpy.data.objects:
            if o.name == f"{P}_Torso": o.scale.y *= 1.35; o.scale.x *= 1.1
    # sisa bel di meja
    O("BEL_Root").location, O("BEL_Root").rotation_euler, O("BEL_Root")["gigit"] = (-.02, -.60, .735), (R(-90), 0, 0), 3.
    random.seed(5); m = bahan_bel()
    for i in range(26):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(.006, .015), location=(random.uniform(-.62, .62), random.uniform(-.80, -.45), .732)); bpy.context.object.data.materials.append(m)
    gehu((.27, -.70, .73), -6)
    # Jule menyeka mulut
    M = V((-JR - .03, -.215, 1.085))
    tangan("JULEK", "R", (1, M), (10, M + V((.07, 0, 0))), (20, M + V((-.02, 0, 0))), (30, M + V((.07, 0, 0))), (40, M + V((-.03, 0, 0))), (58, (-JR - .13, -.33, .765)))
    J("Head", "JULEK", z=K((1, 6), (10, -6), (20, 6), (30, -6), (40, 5), (56, 0)))
    ex("JULEK", (1, "neutral"), (44, "ketawa"), (120, "neutral"), (172, "kaget"), (204, "ketawa"))
    # Asep mengacungkan jempol
    tangan("ASEP", "R", (1, (-.13, -.33, .765)), (52, (-.13, -.33, .765)), (64, (-.13, -.47, 1.03)), (108, (-.13, -.47, 1.03)), (124, (-.13, -.33, .765)))
    G("ASEP_Thumb_R", sy=K((1, 1), (54, 1), (66, 2.7), (108, 2.7), (120, 1)), sx=K((1, 1), (54, 1), (66, 1.15), (108, 1.15), (120, 1))); G("ASEP_Thumb_R", ly=K((1, 0), (54, 0), (66, -.030), (108, -.030), (120, 0))); G("ASEP_Root", lz=HIT(.02, 66, naik=8, turun=16))
    ex("ASEP", (1, "neutral"), (56, "ketawa"), (124, "neutral"), (172, "kaget"), (204, "ketawa")); J("Head", "ASEP", y=K((52, 0), (66, -9), (108, -9), (122, 0)))
    # Abel cegukan
    ik = dict(kaki, neck=(0, .1, 1), head=(0, .22, 1))
    orang_("ABEL", (1, "duduk", kaki), (124, "duduk", kaki), (130, "duduk", ik), (146, "duduk", kaki), (n, "duduk", kaki), loc=(JR, .02, -.36), rz=0)
    G("ABEL_Root", lz=HIT(.035, 131, 152, naik=5, turun=12))
    prop("ABEL_Root", "mouth_open", lambda t: HIT(.9, 131, 152, 178, 195, naik=5, turun=12)(t)); prop("ABEL_Root", "brow_up", K((1, 0), (126, 0), (131, 1), (164, 1), (176, 0)))
    prop("ABEL_Root", "perut_goyang", K((1, 0), (128, 0), (132, 1), (165, 1), (180, 0))); prop("ABEL_Root", "blink", lambda t: max([.05] + [1 - abs(t - q) / 5 for q in (60, 170)]))
    prop("ABEL_Root", "smile", K((1, .5), (126, .3), (166, .3), (180, .9)))
    remah(titik_abel((0, -.16, 1.41)), 131, 6, (0, -.7, .4), .3, (.004, .009), m)
    # "menghabiskan bel sekolah": bertiga bersandar kekenyangan serempak
    for P, ph in (("JULEK", 0), ("ASEP", .3)):
        napas(P, ph); J("Spine", P, x=[K((1, 0), (204, 0), (222, -7), (n, -7)), HIT(15, 181, 198, naik=9, turun=10)]); J("Head", P, x=HIT(13, 181, 198, naik=9, turun=10), y=SIN(4, 40, 206, n))
    tl("ABEL", "spine", "x", K((204, 0), (222, 6), (n, 6)), HIT(-13, 181, 198, naik=9, turun=10)); tl("ABEL", "head", "z", SIN(4, 40, 206, n))
    G("Bel_Tahap3", s=K((1, 1), (181, 1), (184, .72), (198, .72), (201, .001)))                # "ngabisin": dua kali caplok, tinggal baut
    for f in (182, 199): remah(V((-.02, -.60, .78)), f, 10, (0, -.35, .75), .55, (.005, .013), m)
    G("BEL_Root", lz=[HIT(.05, 206, naik=6, turun=8), HIT(.018, 221, naik=5, turun=6)])
    kedip(75, 200, P="ASEP"); kedip(26, 210, P="JULEK")
    SN.kamera("S03", (0, -.17, 1.21), 0, 7, 2.52); kam((1, {}), (n, dict(h=2.42)))
    cahaya_kelas((0, -.1, 1.15), 1.25)


def A04():
    kelas(-.56); muat_trio(); n = panjang("S04")
    sembunyi = [c for c in bpy.data.collections if c.name in ("CHR_jule_kerudung", "CHR_Abel")]
    for c in sembunyi:
        c.hide_render = True
    pose("ASEP", "sit", (0, .02, 0), 0, "neutral"); tangan("ASEP", "R", (1, (-.20, -.36, .765)))
    A, KT = V((.04, -.40, .97)), V((.27, -.10, .60))
    tangan("ASEP", "L", (1, A), (36, A), (48, A + V((-.022, .01, 0))), (62, A + V((.022, -.01, 0))), (76, A + V((0, .03, .01))), (92, A + V((0, .05, 0))), (114, KT), (n, KT + V((0, .02, -.05))), pole=(.8, .5, -.8))
    b = O("BAUT_Root"); segar()
    h = O("ASEP_Hand_L"); c = sum((h.matrix_world @ V(q) for q in h.bound_box), V()) / 8
    h.scale.y *= .62                                          # telapak pipih, menghadap atas
    e = O("ASEP_Elbow_L"); d = (c - e.matrix_world.translation).normalized(); sp = d.cross(V((0, 0, 1))).normalized(); at = sp.cross(d).normalized()
    for i in range(4):                                        # empat jari sedikit melengkung
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=20, ring_count=12, location=c + sp * (-.039 + .026 * i) + d * (.062 - .006 * abs(i - 1.5)) + at * .010)
        q = bpy.context.object; q.name = f"JariAsep{i}"; q.scale = (.0145, .0145, .034); q.rotation_mode = "QUATERNION"
        q.rotation_quaternion = (d + at * .45).to_track_quat("Z", "Y"); q.data.materials.append(h.data.materials[0]); bpy.ops.object.shade_smooth(); segar(); tempel(q.name, "ASEP_Elbow_L")
    b.location, b.rotation_euler = c + V((-.004, -.012, .052)), (R(18), 0, R(-38)); segar()
    tempel("BAUT_Root", "ASEP_Elbow_L")
    up = V((0, 0, 1))                                         # lokasi baut tetap berkoordinat dunia (matrix_parent_inverse)
    lompat = lambda t: .10 * (1 - t / 9) ** 2 if t < 9 else .028 * math.sin((t - 9) / 13 * math.pi) if t < 22 else .010 * math.sin((t - 22) / 8 * math.pi) if t < 30 else 0  # noqa: E731
    G(b, **{"l" + "xyz"[i]: (lambda t, u=up[i]: u * lompat(t)) for i in range(3)}); G(b, rz=K((1, -80), (9, -30), (22, 0), e="l"))
    ujung = V((.0, 0, 0))
    J("Elbow_L", "ASEP", x=HIT(3, 10, naik=3, turun=12)); J("Spine", "ASEP", y=K((1, 0), (40, 0), (52, -3), (66, 3), (80, 0)))
    SN.kamera("S04", c + V((0, -.02, .06)), 8, 35, .44)
    kam((1, dict(h=.44)), (92, dict(h=.35)), (n, dict(h=.38)))
    cahaya_kelas(c, .5)
    lampu(c + V((-.25, -.35, .45)), c, 2.2, (1, .98, .92), .12); kl = lampu(c + V((.3, .1, .5)), c + V((0, 0, .06)), 0, (1, 1, 1), .06)
    AL.lapis(kl.data, "energy", -1, lambda t: 5 * max(0, 1 - abs(t - 34) / 14) + 5 * max(0, 1 - abs(t - 72) / 14), mutlak=True)


def A05():
    langit((.75, .82, .9), (.35, .55, .85), 1.)
    KA.load(SEKOLAH / "SET_school_campus_mini.blend", "SET_school_campus_mini")
    O("CAM_Root").location.y += 11.4; O("LGT_CamSun").hide_render = True
    O("CAM_CorridorA_Pillar.4").hide_render = True          # tiang ini tumbuh dari kepala Jule
    for nm in ("SET_Furniture", "SET_Decor", "SET_Lights", "SET_Anchors", "SET_SeatAnchors"):
        if nm in bpy.data.collections: bpy.data.collections[nm].hide_render = True
    muat_trio(False); n = panjang("S05"); dx = .40
    KA.load(KA.MINI, *[f"CHR_KepsekMini_{p}" for p in KA.DUDUK])
    B = SN.N._bc()
    for P, x, e in (("JULEK", 0, "neutral"), ("ASEP", dx, "neutral")):
        B.apply_pose(P, "idle"); B.set_expression(P, e); taruh(f"{P}_Root", (x, 0, 0))
    taruh("ABEL_Root", (-dx, .02, 0))
    for p in KA.DUDUK: KA.pasang(p)
    for p, f in (("JULE", 10), ("ASEP", 24), ("ABEL", 38)): KA.cangkok(p, f, f + 146)
    for p, f in (("JULE", 166), ("ASEP", 180), ("ABEL", 194)):
        KA.set(f"KEPSEK_{p}_Root", "lipat", 0, f=f); KA.set(f"KEPSEK_{p}_Root", "lipat", 1, f=f + 12)
    # gerbang
    import lib_trio as LT
    C = LT.newcol("GERBANG"); CAT, TUA, BESI = LT.clayb("GB_Cat", (236, 214, 164), .85, .3, 20), LT.clayb("GB_Tua", (150, 62, 48), .8, .3, 20), LT.clayb("GB_Besi", (40, 92, 74), .45)
    for s in (-1, 1):
        LT.box("Gb_Pilar", (s * .98, .95, 1.35), (.34, .34, 5.), CAT, C, None, .02); LT.box("Gb_Dasar", (s * .98, .95, .30), (.40, .40, .60), TUA, C, None, .02)
        for i in range(9): LT.cyl("Gb_Jeruji", (s * (1.22 + i * .11), 1.0, .95), .014, 1.7, BESI, C)
        for z in (.25, 1.0, 1.72): LT.box("Gb_Rel", (s * 1.68, 1.0, z), (1.06, .035, .04), BESI, C, None, .004)
    # akting: mematung seperti patung timelapse, lalu sadar satu per satu
    for P, f in (("JULEK", 172), ("ASEP", 186)):
        ex(P, (1, "neutral"), (f, "kaget")); J("Head", P, x=lambda t, f=f: (-7 * min(1, max(0, (t - f) / 8))), z=GTR(3, f, 9, 14)); kedip(28, 74, 121, P=P)
    ab = O("ABEL_Root")
    prop("ABEL_Root", "mouth_open", K((1, 0), (198, 0), (207, .8))); prop("ABEL_Root", "brow_up", K((1, .3), (196, .3), (205, 1))); prop("ABEL_Root", "smile", K((1, -.35), (n, -.6))); prop("ABEL_Root", "look_y", K((1, 0), (196, 0), (206, .8)))
    prop("ABEL_Root", "blink", lambda t: max([.05] + [1 - abs(t - q) / 4 for q in (45, 98, 150)]))
    # matahari melintas tiga kali; langkah 3 frame supaya terasa timelapse
    s = bpy.context.scene; bg = s.world.node_tree.nodes["Background"]
    su = lampu((0, 0, 5), (0, 0, 0), 3, PUTIH, 3, "SUN"); su.rotation_mode = "XYZ"
    dp = lampu((-1.3, -2.8, 2.2), (0, 0, 1.6), 30, PUTIH, 1.8); lampu((1.6, 1.4, 2.8), (0, 0, 1.7), 60, HANGAT, .8)
    fase = lambda t: 3 * min(1, (3 * ((t - 1) // 3)) / 174) + .30  # noqa: E731
    sg = lambda t: .5 + .5 * math.sin(math.tau * (fase(t) - .05))  # noqa: E731
    AL.lapis(su, "rotation_euler", 0, lambda t: R(50), mutlak=True); AL.lapis(su, "rotation_euler", 2, lambda t: R(-70 + 140 * (fase(t) % 1)), mutlak=True)
    AL.lapis(su.data, "energy", -1, lambda t: .7 + 3.6 * sg(t), mutlak=True); AL.lapis(dp.data, "energy", -1, lambda t: 16 + 22 * sg(t), mutlak=True)
    for i, (a, b) in enumerate(((1, 0), (.72, .22), (.48, .42))): AL.lapis(su.data, "color", i, lambda t, a=a, b=b: a + b * sg(t), mutlak=True)
    AL.lapis(s.world.node_tree, 'nodes["Background"].inputs[1].default_value', -1, lambda t: .16 + .34 * sg(t), mutlak=True)
    SN.kamera("S05", (0, -.17, 1.44), 0, -9, 2.16, tembus=False); bpy.context.scene.camera.data.dof.aperture_fstop = 4.
    kam((1, dict(t=V((0, -.17, 1.38)), h=2.10)), (n, dict(t=V((0, -.17, 1.44)), h=2.18)))


def susun(sid):
    import time; t0 = time.time()
    AL.mulai(); SN.baru(); random.seed(11)
    s = bpy.context.scene; s.render.use_simplify, s.render.simplify_subdivision = True, 0      # hanya saat menyusun
    globals()["A" + sid[1:]]()
    t1 = time.time(); bakar(panjang(sid))
    s.render.use_simplify = False
    print(f"QA waktu {sid} susun {t1 - t0:.0f} bakar {time.time() - t1:.0f}", flush=True)
    CC.setup_guides(s.camera)
    (ROOT / "scenes").mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / f"scenes/shot_{sid}.blend"), compress=True)
    bpy.context.preferences.filepaths.save_version = 0


def gambar(sid, frames, folder, skala, sampel):
    s = bpy.context.scene
    s.render.resolution_percentage, s.eevee.taa_render_samples = skala, sampel
    s.render.use_simplify, s.render.simplify_subdivision, s.eevee.use_raytracing = True, 1, False
    s.render.use_persistent_data = True
    (ROOT / "qa" / folder).mkdir(parents=True, exist_ok=True)
    for f in frames:
        s.frame_set(f); s.render.filepath = str(ROOT / "qa" / folder / f"{sid}_{f:04d}.png"); bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "cek":
        susun(a[1]); gambar(a[1], [int(x) for x in a[2:]] or CEK[a[1]], "gerak", 30, 12)
    else:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT / f"scenes/shot_{a[1]}.blend"))
        gambar(a[1], range(int(a[3]), min(int(a[4]), panjang(a[1])) + 1, int(a[2])), "video", 40, 8)
    print("QA JADI", a)
