"""Kepala sekolah mini x3 -> assets/chr_kepsek_mini/CHR_KepsekMini.blend
Collection CHR_KepsekMini_{JULE,ASEP,ABEL}, root KEPSEK_{X}_Root (alas kaki di root, tinggi jadi 0,37 m). Kontrol: lihat KONTROL.
Dengan argumen `asli`: kepala sekolah asli dari tokoh yang sama (badan dewasa 1,75 m, kaki bisa duduk) -> assets/chr_kepsek_asli/CHR_KepsekAsli.blend, root KEPSEK_ASLI_Root."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_trio import *  # noqa

start()
ASLI = "asli" in sys.argv
SKALA = 1.62 if ASLI else .38
KAKI = .20                                                         # tambahan panjang kaki versi asli
import lib_trio as T  # noqa: E402
POS = {}                                                           # posisi dunia tiap sendi sebelum digerakkan


def pas(o, par):
    """Induk dengan posisi lokal eksplisit (tanpa matrix_parent_inverse), jadi tidak bergantung urutan update."""
    if par is not None:
        o.parent = par
        o.matrix_parent_inverse.identity()
        o.location = V(o.location) - POS[par.name]
    return o


def sph(n, loc, s, m, col, par=None, seg=32): return pas(T.sph(n, loc, s, m, col, None, seg), par)  # noqa: E704
def cyl(n, loc, r, d, m, col, rot=(0, 0, 0), par=None, seg=24): return pas(T.cyl(n, loc, r, d, m, col, rot, None, seg), par)  # noqa: E704
def box(n, loc, s, m, col, par=None, bev=.02, rot=(0, 0, 0)): return pas(T.box(n, loc, s, m, col, None, bev, rot), par)  # noqa: E704
def tor(n, loc, a, b, m, col, rot=(0, 0, 0), par=None): return pas(T.tor(n, loc, a, b, m, col, rot, None), par)  # noqa: E704


def empty(n, loc, col, par=None):
    e = T.empty(n, loc, col, None)
    POS[e.name] = V(loc)
    return pas(e, par)


KONTROL = [("tumbuh", 1, "0 belum ada, 1 berdiri; membal sendiri di tengah", 0, 1), ("cangkok", 1, "dicangkok di kepala: 0 kosong, .1 bungkus, .25 kopiah, .45 kepala, .65 badan, .8 tangan, .9 kaki, 1 jadi", 0, 1), ("bunyi", 0, "angkat dan ayun bel", 0, 1), ("lipat", 0, "tangan dilipat", 0, 1),
           ("tunjuk", 0, "tangan kirinya menunjuk ke samping", 0, 1), ("hidung", 0, "tangan kirinya menutup hidung", 0, 1), ("telinga", 0, "dua tangan menutup telinga", 0, 1),
           ("mouth_open", 0, "mulut terbuka", 0, 1), ("lotot", 0, "mata melotot", 0, 1), ("kedip", 0, "mata menutup / mengantuk", 0, 1), ("geleng", 0, "kepala menoleh", -1, 1),
           ("angguk", 0, "kepala menunduk", -1, 1), ("kopiah", 0, "kopiah terlempar", 0, 1), ("batu", 0, "bel mini mengeras jadi batu dan pemukulnya macet", 0, 1),
           ("baterai", 0, "ikon baterai 1% berkedip", 0, 1)]
KONTROL.append(("bel", 0 if ASLI else 1, "bel di tangan kanannya", 0, 1))
if ASLI:
    KONTROL += [("duduk", 0, "duduk di kursi setinggi 0,38 m", 0, 1), ("nasihat", 0, "telunjuk kiri terangkat", 0, 1), ("jempol", 0, "jempol kiri ke depan", 0, 1), ("gebrak", 0, "tangan kanan menekan meja", 0, 1),
                ("pegang", 0, "memegang surat dua tangan", 0, 1), ("robek", 0, "surat robek dua; naikkan sambil menurunkan pegang", 0, 1), ("gorengan", 0, "gorengan nyangkut di bahu", 0, 1)]
KULIT = clayb("KS_Kulit", (206, 146, 104), .62, .15)
bsdf(KULIT).inputs["Subsurface Weight"].default_value = .12
bsdf(KULIT).inputs["Subsurface Radius"].default_value = (.02, .008, .005)
KHAKI, CELANA = clayb("KS_Khaki", (190, 154, 96), .75, .3), clayb("KS_Celana", (120, 88, 54), .78, .3)
HITAM, PUTIH = clayb("KS_Hitam", (22, 22, 26), .55), clay("KS_Putih", (246, 246, 240), .25, coat=.5)
PUPIL, UBAN = clay("KS_Pupil", (8, 8, 10), .08, coat=1.), clayb("KS_Uban", (120, 120, 124), .8, .4)
PECI = clayb("KS_Peci", (18, 18, 22), .92, .5, 120)
EMAS, KAYU = clayb("KS_Emas", (232, 182, 60), .3, metal=.7), clayb("KS_Kayu", (128, 74, 38), .5)
MULUT, LIDAH = clay("KS_Mulut", (70, 14, 18), .7), clay("KS_Lidah", (214, 92, 96), .5)
AKSEN = {"JULE": (240, 120, 160), "ASEP": (40, 176, 170), "ABEL": (240, 170, 40)}
if ASLI:
    AKSEN = {"ASLI": (200, 40, 40)}
L1 = L2 = .17


def bel_mat(n, root):
    """Kuningan -> batu lewat kontrol batu."""
    m = clayb(n, (236, 176, 48), .25, .06, metal=.9)
    nt, b = m.node_tree, bsdf(m)
    N, L = nt.nodes.new, nt.links.new
    t, rp, mx = N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 26, 6
    L(nt.nodes["Texture Coordinate"].outputs["Object"], t.inputs["Vector"])
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = .38, srgb((84, 86, 94))
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = .62, srgb((168, 170, 176))
    L(t.outputs[0], rp.inputs[0])
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = b.inputs["Base Color"].default_value
    L(rp.outputs[0], mx.inputs[7])
    L(mx.outputs[2], b.inputs["Base Color"])
    drv(mx.inputs[0], "default_value", root, "batu")
    drv(b.inputs["Metallic"], "default_value", root, "0.9*(1-batu)")
    drv(b.inputs["Roughness"], "default_value", root, "0.25+0.6*batu")
    drv(nt.nodes["Bump"].inputs["Strength"], "default_value", root, "0.06+0.9*batu")
    return m


def ik(sh, tgt, pole):
    """Euler bahu & siku supaya tangan sampai di tgt; lengan diam mengarah -Z."""
    d = V(tgt) - V(sh)
    n = min(d.length, L1 + L2 - .002)
    d.normalize()
    p = V(pole) - d * V(pole).dot(d)
    p.normalize()
    ca = (L1 * L1 + n * n - L2 * L2) / (2 * L1 * n)
    el = d * (L1 * ca) + p * (L1 * math.sqrt(max(0, 1 - ca * ca)))
    q1 = V((0, 0, -1)).rotation_difference(el)
    q2 = q1.inverted() @ V((0, 0, -1)).rotation_difference(d * n - el)
    return q1.to_euler(), q2.to_euler()


def lengan(o, root, rest, poses, idx):
    """rotasi = diam + jumlah(kontrol * (pose - diam)); kontrol dipakai bergantian."""
    for a in range(3):
        e = f"{rest[idx][a]:.4f}"
        for k, p in poses.items():
            x = (p[idx][a] - rest[idx][a] + math.pi) % math.tau - math.pi
            e += f"{x:+.4f}*{k}"
        drv(o, "rotation_euler", root, e, a)


NAIK = "smoothstep(.02,.80,cangkok)"                                 # keluar dari ubun-ubun; sebelum itu sembunyi di dalam kepala tokoh
TANAH = stone("CK_Tanah", (150, 92, 48), (84, 50, 26), .98, 1., 40)
RAFIA = clayb("CK_Rafia", (226, 40, 70), .35, .3, 90)
PLASTIK = trans("CK_Plastik", (235, 246, 250), .10, .06)


def helai(n, pj, lb, lengkung, m, col, par, tulang=.18):
    """Daun/kelopak: pangkal di origin, memanjang +Z, muka ke -Y; lengkung>0 merunduk ke -Y."""
    vs, fs, A, S = [], [], 10, 6
    for i in range(A + 1):
        u = i / A
        w = lb * math.sin(math.pi * min(1, .06 + u * .94)) ** .8 * (1 - .35 * u)
        for j in range(S + 1):
            q = j / S * 2 - 1
            vs.append((q * w, -lengkung * u * u * pj - tulang * abs(q) * w, u * pj))
    for i in range(A):
        for j in range(S):
            k = i * (S + 1) + j
            fs.append((k, k + 1, k + S + 2, k + S + 1))
    o = mesh(n, vs, fs, m, col, par, local=True)
    md = o.modifiers.new("Tebal", "SOLIDIFY")
    md.thickness = .0035
    return o


def bungkus(P, C, root):
    """Bungkus cangkok (tanah, plastik, tali rafia) di ubun-ubun tempat kepala sekolahnya keluar. Muncul di 0, lepas menjelang 1. Tanpa bagian tanaman."""
    X = f"CK_{P}_"
    ada = "cangkok > 0.001 and cangkok < 0.999"
    G = []

    def E(n, loc, par):
        e = T.empty(X + n, loc, C, None)
        e.parent = par
        e.empty_display_size = .02
        return e
    # bungkus cangkok: tanah, plastik, tali rafia
    bk = E("Bungkus", (0, 0, .012), root)
    for a in range(3):
        drv(bk, "scale", root, "max(0.0001,smoothstep(0,.09,cangkok)*(1+0.35*smoothstep(.12,.45,cangkok))*(1-smoothstep(.86,.94,cangkok)))", a)
    for q in (T.sph(X + "Tanah", (0, 0, .018), (.065, .063, .044), TANAH, C, None, 32), T.sph(X + "Plastik", (0, 0, .020), (.068, .066, .047), PLASTIK, C, None, 32),
              T.tor(X + "TaliAtas", (0, 0, .054), .040, .0055, RAFIA, C), T.tor(X + "TaliTengah", (0, 0, .024), .0675, .0045, RAFIA, C, (R(6), R(-5), 0)),
              T.sph(X + "Simpul", (.012, -.043, .054), (.011, .008, .009), RAFIA, C, None, 16)):
        q.parent = bk
        G.append(q)
    for s in (-1, 1):
        q = helai(X + f"UjungTali{s}", .045, .006, .5, RAFIA, C, bk, 0)
        q.location, q.rotation_euler = (.012, -.045, .054), (R(150), R(s * 28), 0)
        G.append(q)
    for o in G:
        show_if(o, root, ada)


for n_, (P, ak) in enumerate(AKSEN.items()):
    C = newcol(f"CHR_KepsekAsli" if ASLI else f"CHR_KepsekMini_{P}")
    X = f"KS_{P}_"
    root = empty(f"KEPSEK_{P}_Root", (0, 0, 0), C)
    for k, d, ds, lo, hi in KONTROL:
        prop(root, k, d, ds, lo, hi)
    B = empty(X + "Badan", (0, 0, 0), C, root)
    kepala = empty(X + "Kepala", (0, 0, .56), C, B)
    # sepatu, celana, perut
    for s in (-1, 1):
        if ASLI:                                                   # kaki beruas supaya bisa duduk
            zp, zl = .235 + KAKI, .235
            pg = empty(X + f"Paha{s}", (s * .080, 0, zp), C, B)
            lt = empty(X + f"Lutut{s}", (s * .080, 0, zl), C, pg)
            cyl(X + "Paha", (s * .080, 0, (zp + zl) / 2), .070, zp - zl, CELANA, C, (0, 0, 0), pg, 32)
            sph(X + "LututBola", (s * .080, 0, zl), (.069, .069, .069), CELANA, C, lt)
            cyl(X + "Betis", (s * .080, 0, zl / 2 + .02), .064, zl - .04, CELANA, C, (0, 0, 0), lt, 32)
            sph(X + "Sepatu", (s * .085, -.035, .036), (.070, .110, .042), HITAM, C, lt)
            drv(pg, "rotation_euler", root, "-1.5708*duduk", 0)
            drv(lt, "rotation_euler", root, "1.5708*duduk", 0)
            continue
        sph(X + "Sepatu", (s * .085, -.035, .036), (.070, .110, .042), HITAM, C, B)
        cyl(X + "Kaki", (s * .080, 0, .13), .068, .18, CELANA, C, (0, 0, 0), B, 32)
    sph(X + "Pinggul", (0, 0, .235), (.165, .130, .075), CELANA, C, B)
    sph(X + "Perut", (0, -.012, .385), (.185, .165, .185), KHAKI, C, B, 48)
    tor(X + "Sabuk", (0, -.006, .262), .146, .017, HITAM, C, (0, 0, 0), B)
    box(X + "Gesper", (0, -.166, .262), (.05, .016, .040), EMAS, C, B, .006)
    for i, z in enumerate((.33, .39, .45)):
        sph(X + f"Kancing{i}", (0, -.012 - .165 * math.sqrt(max(0, 1 - ((z - .385) / .185) ** 2)) - .001, z), (.010, .006, .010), EMAS, C, B, 16)
    for s in (-1, 1):
        box(X + "Saku", (s * .085, -.150, .425), (.075, .014, .055), KHAKI, C, B, .008, (R(-14), 0, R(s * 28)))
        o = box(X + "Pundak", (s * .125, -.005, .528), (.085, .075, .012), clayb(f"KS_Aksen_{P}", ak, .6), C, B, .006, (0, R(s * 24), 0))
        o = box(X + "Kerah", (s * .045, -.105, .545), (.085, .020, .045), KHAKI, C, B, .009, (R(-30), R(s * 24), R(s * 18)))
    box(X + "NamaDada", (.085, -.161, .458), (.062, .008, .017), HITAM, C, B, .003, (R(-20), 0, R(28)))
    # kepala
    sph(X + "Muka", (0, 0, .715), (.200, .185, .185), KULIT, C, kepala, 48)
    for s in (-1, 1):
        sph(X + "Telinga", (s * .198, .005, .705), (.028, .036, .048), KULIT, C, kepala)
        sph(X + "Cambang", (s * .178, .012, .765), (.026, .075, .050), UBAN, C, kepala)
        ex = s * .072
        sph(X + "Mata", (ex, -.160, .735), (.047, .032, .049), PUTIH, C, kepala)
        o = sph(X + "Pupil", (ex - s * .008, -.187, .733), (.019, .010, .021), PUPIL, C, kepala)
        for a, q in enumerate((.019, .010, .021)):
            drv(o, "scale", root, f"{q}*(1-0.42*lotot)", a)
        o = sph(X + "Kelopak", (ex, -.158, .735), (.052, .037, .054), KULIT, C, kepala)       # turun menutup mata
        z0 = o.location.z
        drv(o, "location", root, f"{z0:.4f}+0.052*(1-kedip)+0.02*lotot", 2)
        drv(o, "location", root, f"{o.location.y:.4f}+0.022*(1-kedip)+0.02*lotot", 1)
        tor(X + "Kacamata", (ex, -.192, .733), .055, .0065, HITAM, C, (R(90), 0, 0), kepala)
        o = sph(X + "Alis", (ex, -.180, .812), (.052, .020, .016), HITAM, C, kepala)
        o.rotation_euler = (0, R(s * -20), 0)
        z0 = o.location.z
        drv(o, "location", root, f"{z0:.4f}+0.022*lotot-0.012*kedip", 2)
        o = sph(X + "Kumis", (s * .040, -.186, .637), (.054, .026, .024), HITAM, C, kepala)
        o.rotation_euler = (0, R(s * 16), 0)
        drv(o, "location", root, f"{o.location.z:.4f}+0.012*mouth_open", 2)
    cyl(X + "Kacamata_Jembatan", (0, -.196, .738), .006, .036, HITAM, C, (0, R(90), 0), kepala, 12)
    sph(X + "Hidung", (0, -.203, .683), (.034, .034, .030), KULIT, C, kepala)
    m = sph(X + "Mulut", (0, -.168, .598), (.03, .018, .004), MULUT, C, kepala)
    for a, e in enumerate((".030+0.022*mouth_open", ".018+0.004*mouth_open", ".004+0.044*mouth_open")):
        drv(m, "scale", root, "0" + e, a)
    l = sph(X + "Lidah", (0, -.176, .575), (.028, .014, .012), LIDAH, C, kepala)
    show_if(l, root, "mouth_open > 0.45")
    drv(l, "location", root, f"{l.location.z:.4f}+0.012*(1-mouth_open)", 2)
    # kopiah
    kp = empty(X + "Kopiah", (0, .012, .800), C, kepala)
    o = putar(X + "Peci", [(0, .0), (.176, .0), (.186, .006), (.183, .02), (.165, .150), (.155, .160), (.10, .163), (0, .160)], PECI, C, kp, 64, local=True)
    o.scale = (1.03, .97, 1)
    o = tor(X + "PeciPita", (0, .012, .822), .183, .005, clayb(f"KS_Aksen_{P}", ak, .6), C, (0, 0, 0), kp)
    z0 = kp.location.z
    drv(kp, "location", root, f"{z0:.4f}+1.5*kopiah-0.75*kopiah*kopiah", 2)
    drv(kp, "location", root, "0.55*kopiah", 0)
    drv(kp, "rotation_euler", root, "5.2*kopiah", 1)
    sph(X + "RambutAtas", (0, .02, .80), (.165, .155, .105), UBAN, C, kepala)
    # kepala bergerak
    drv(kepala, "rotation_euler", root, "0.6*geleng", 2)
    drv(kepala, "rotation_euler", root, "0.35*angguk+0.22*kedip-0.12*mouth_open", 0)
    drv(kepala, "rotation_euler", root, "0.05*bunyi*sin(frame*0.62)", 1)
    # lengan
    tangan = {}
    for S, s in (("L", 1), ("R", -1)):
        sh = (s * .165, -.005, .492)
        bahu = empty(X + "Bahu" + S, sh, C, B)
        siku = empty(X + "Siku" + S, (sh[0], sh[1], sh[2] - L1), C, bahu)
        sph(X + "BahuBola" + S, sh, (.062, .062, .062), KHAKI, C, bahu)
        cyl(X + "Lengan" + S, (sh[0], sh[1], sh[2] - L1 / 2), .050, L1, KHAKI, C, (0, 0, 0), bahu, 24)
        sph(X + "SikuBola" + S, (sh[0], sh[1], sh[2] - L1), (.050, .050, .050), KHAKI, C, siku)
        cyl(X + "Hasta" + S, (sh[0], sh[1], sh[2] - L1 * 1.40), .043, L2 * .78, KHAKI, C, (0, 0, 0), siku, 24)
        tor(X + "Manset" + S, (sh[0], sh[1], sh[2] - L1 * 1.78), .040, .010, KHAKI, C, (0, 0, 0), siku)
        sph(X + "Tangan" + S, (sh[0], sh[1], sh[2] - L1 - L2 * .97), (.050, .050, .052), KULIT, C, siku)
        w = empty(X + "Pergelangan" + S, (sh[0], sh[1], sh[2] - L1 - L2), C, siku)
        rest = ik(sh, (s * .235, -.150, .305), (s, .5, 0))
        ps = {"lipat": ik(sh, (-s * .055, -.235, .40 + .03 * s), (s, -.2, -.6)), "telinga": ik(sh, (s * .245, -.030, .715), (s, -.3, -.4))}
        if S == "L":
            ps |= {"tunjuk": ik(sh, (.485, -.105, .56), (0, 0, -1)), "hidung": ik(sh, (.030, -.262, .672), (.9, -.2, -.6))}
            if ASLI:
                ps |= {"nasihat": ik(sh, (.275, -.170, .770), (1, .2, -.6)), "jempol": ik(sh, (.200, -.270, .500), (1, .2, -.6)),
                       "pegang": ik(sh, (.075, -.285, .550), (1, 0, -.6)), "robek": ik(sh, (.215, -.245, .580), (1, 0, -.6))}
                jp = sph(X + "Jempol", (sh[0], sh[1] - .035, sh[2] - L1 - L2 + .035), (.019, .040, .019), KULIT, C, w)
                for a, q in enumerate((.019, .046, .019)):
                    drv(jp, "scale", root, f"max(0.0001,{q}*jempol)", a)
            j = sph(X + "Telunjuk", (sh[0], sh[1], sh[2] - L1 - L2 - .055), (.017, .017, .048), KULIT, C, w)
            for a, q in enumerate((.017, .017, .048)):
                drv(j, "scale", root, f"max(0.0001,{q}*tunjuk)" if not ASLI else f"max(0.0001,{q}*max(tunjuk,nasihat))", a)
        else:
            ps |= {"bunyi": ik(sh, (-.335, -.095, .705), (-1, 0, -.5))}
            if ASLI:
                ps |= {"pegang": ik(sh, (-.075, -.285, .550), (-1, 0, -.6)), "robek": ik(sh, (-.215, -.245, .580), (-1, 0, -.6)), "gebrak": ik(sh, (-.150, -.290, .360), (-1, .2, .2))}
        lengan(bahu, root, rest, ps, 0)
        lengan(siku, root, rest, ps, 1)
        tangan[S] = (w, V((sh[0], sh[1], sh[2] - L1 - L2)))
    # bel mini di tangan kanannya: gagang lalu kubah, searah hasta (-Z lokal)
    w, p0 = tangan["R"]
    ay = empty(X + "Ayun", p0, C, w)
    drv(ay, "rotation_euler", root, "0.62*bunyi*sin(frame*0.62)", 0)
    drv(ay, "rotation_euler", root, "0.30*bunyi*sin(frame*0.62+0.7)", 1)
    M = bel_mat(f"KS_Bel_{P}", root)
    cyl(X + "BelGagang", p0 + V((0, 0, -.045)), .020, .13, KAYU, C, (0, 0, 0), ay, 24)
    sph(X + "BelPangkal", p0 + V((0, 0, .025)), (.027, .027, .022), KAYU, C, ay, 24)
    o = putar(X + "BelKubah", [(0, .0), (.034, -.004), (.058, -.022), (.070, -.052), (.080, -.095), (.102, -.128), (.122, -.146), (.124, -.156), (.112, -.156), (.088, -.128), (.066, -.09), (.05, -.04), (0, -.028)], M, C, None, 64)
    o.location = p0 + V((0, 0, -.100))
    pas(o, ay)
    pk = empty(X + "PemukulPoros", p0 + V((0, 0, -.13)), C, ay)
    sph(X + "Pemukul", p0 + V((0, 0, -.250)), (.027, .027, .027), HITAM, C, pk, 24)
    drv(pk, "rotation_euler", root, "0.5*bunyi*(1-batu)*sin(frame*0.62-1.4)", 0)
    # tumbuh membal + goyang saat membunyikan
    for a in range(3):
        drv(B, "scale", root, f"max(0.0001,{SKALA}*tumbuh*(1+0.8*sin(3.14159*tumbuh))*(0.34+0.66*smoothstep(.40,.92,cangkok)))" if a == 2 else f"max(0.0001,{SKALA}*tumbuh*(1+0.25*sin(3.14159*tumbuh))*(0.34+0.66*smoothstep(.40,.92,cangkok)))", a)
    drv(B, "rotation_euler", root, "0.05*bunyi*sin(frame*0.31)", 1)
    BELNYA = [o for o in C.all_objects if o.name.startswith((X + "Bel", X + "Pemukul")) and o.type == "MESH"]
    for o in BELNYA:
        show_if(o, root, "tumbuh > 0.01 and cangkok > 0.05 and bel > 0.5")
    if ASLI:
        MG, KT = clayb("KS_Gorengan", (214, 134, 44), .8, .9, 30), clay("KS_Kertas", (250, 250, 244), .8)
        g = sph(X + "Gorengan", (.155, -.02, .562), (.075, .060, .030), MG, C, B)
        g2 = sph(X + "GorenganB", (.190, -.045, .566), (.040, .034, .026), MG, C, B)
        for o in (g, g2):
            show_if(o, root, "gorengan > 0.5")
        for s, kata in ((-1, "SURAT"), (1, "KELUAR")):              # surat dua belahan, menghadap kamera supaya terbaca
            sp = empty(X + f"Surat{s}", (0, -.335, .580), C, B)
            drv(sp, "location", root, f"{s * .150}*robek", 0)
            drv(sp, "rotation_euler", root, f"{s * .45}*robek", 1)
            o = box(X + f"SuratKertas{s}", (s * .0665, -.335, .580), (.133, .004, .180), KT, C, sp, 0)
            cu = bpy.data.curves.new(X + f"SuratTeks{s}", "FONT")
            cu.body, cu.size, cu.align_x, cu.extrude = kata, .036, "CENTER", .0005
            cu.materials.append(HITAM)
            tx = bpy.data.objects.new(X + f"SuratTeks{s}", cu)
            C.objects.link(tx)
            tx.parent, tx.location, tx.rotation_euler = sp, (s * .0665, -.004, .035), (R(90), 0, 0)
            for i in range(4):
                b = box(X + f"SuratBaris{s}{i}", (s * .0665, -.3385, .585 - .022 * i), (.100, .002, .005), UBAN, C, sp, 0)
                show_if(b, root, "pegang+robek > 0.3")
            show_if(o, root, "pegang+robek > 0.3")
            show_if(tx, root, "pegang+robek > 0.3")
        for o in B.children:                                       # badan naik setinggi kaki tambahan
            if "Paha" not in o.name:
                if o.animation_data and any(f.data_path == "location" and f.array_index == 2 for f in o.animation_data.drivers):
                    raise SystemExit("driver lokasi di anak Badan: " + o.name)
                o.location.z += KAKI
    show_if_all = [o for o in C.all_objects if o.type == "MESH" and not (o.animation_data and any(f.data_path == "hide_render" for f in o.animation_data.drivers))]
    for o in show_if_all:
        show_if(o, root, "tumbuh > 0.01 and cangkok > 0.05")
    drv(B, "location", root, f"-{KAKI * SKALA:.4f}*duduk" if ASLI else f"-0.20+0.20*{NAIK}", 2)      # kopiah keluar duluan, kaki terakhir
    for a in range(3):
        drv(kepala, "scale", root, ("0.76+" if ASLI else "1+") + "0.30*smoothstep(.2,.45,cangkok)*(1-smoothstep(.66,.96,cangkok))", a)      # kepala membesar duluan seperti buah
    if not ASLI:
        bungkus(P, C, root)
    for S in "LR":                                                 # tangan menyusul setelah badan keluar, bel paling akhir
        for a in range(3):
            drv(bpy.data.objects[X + "Bahu" + S], "scale", root, "max(0.0001,smoothstep(.56,.84,cangkok))", a)
    for a in range(3):
        drv(ay, "scale", root, "max(0.0001,smoothstep(.78,.96,cangkok))", a)
    # ikon baterai (dipakai di Abel, tersedia di semua)
    bt = empty(X + "Baterai", (.36, -.03, .93), C, B)
    MB, MR = clay("KS_BateraiRangka", (240, 240, 244), .4, emit=.25), clay("KS_BateraiMerah", (235, 20, 16), .4, emit=.8)
    HB = clay("KS_BateraiIsi", (30, 30, 36), .6)
    G = [box(X + "BatRangka", (.36, -.03, .93), (.27, .040, .145), MB, C, bt, .02), box(X + "BatIsi", (.36, -.045, .93), (.225, .030, .10), HB, C, bt, .012),
         box(X + "BatKutub", (.505, -.03, .93), (.03, .035, .06), MB, C, bt, .008)]
    for o in G:
        show_if(o, root, "baterai > 0.01")
    o = box(X + "BatMerah", (.268, -.056, .93), (.028, .020, .08), MR, C, bt, .006)
    show_if(o, root, "baterai > 0.01 and sin(frame*0.21) > -0.3")
    for a in range(3):
        drv(bt, "scale", root, "max(0.0001,baterai)", a)
    root.location.x = n_ * .45
save("chr_kepsek_asli/CHR_KepsekAsli.blend" if ASLI else "chr_kepsek_mini/CHR_KepsekMini.blend")
