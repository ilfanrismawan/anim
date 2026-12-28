"""Tambahan penyusun adegan untuk S06-S27: siswa, kepsek mini, mulut bicara, cahaya berputar. Dipakai shots_lanjut.py."""
from adegan import *  # noqa
import random
from anim_lib import tempel_tulang  # noqa: F401
from mathutils import Quaternion
HANGAT, PUTIH = (1, .86, .68), (1, .96, .9)
RP = dict(JULE="JULEK", ASEP="ASEP", ABEL="ABEL")


def mini(P, **k):
    """Kontrol kepsek mini: mini("JULE", bunyi=K(...), lotot=.5)."""
    for a, f in k.items():
        prop(f"KEPSEK_{P}_Root", a, f if callable(f) else (lambda t, v=float(f): v))
        O(f"KEPSEK_{P}_Root")[a] = float(f(1) if callable(f) else f)


def minis(*P, lipat=1.):
    KA.load(KA.MINI, *[f"CHR_KepsekMini_{p}" for p in P])
    for p in P:
        KA.pasang(p)
        O(f"KEPSEK_{p}_Root")["lipat"] = lipat
    segar()


def muat_tokoh(*P, bel=()):
    c = [n for p, n in (("JULE", "CHR_jule_kerudung"), ("ASEP", "CHR_asep")) if p in P]
    if c:
        KA.load(KA.TOKOH, *c)
    if "ABEL" in P:
        KA.load(KA.ABEL, "CHR_Abel")
    if bel:
        KA.load(KA.BEL, *bel)
    segar()


def buang_gehu():
    for o in O("GEHU_Root").children_recursive:
        o.hide_render = True


def kosongkan(*baris, kol=(2, 3)):
    for o in list(bpy.data.collections["SET_Furniture"].objects) + list(bpy.data.collections["SET_Decor"].objects):
        if any(f"_r{i}_c{j}" in o.name for i in baris for j in kol):
            o.hide_render = o.hide_viewport = True


def muka(P, mata, mulut):
    """Mata/alis dan mulut diganti terpisah: muka("JULEK", [(1,"neutral")], [(1,"neutral"),(20,"ketawa")])."""
    for ob in bpy.data.objects:
        if ob.get("chr") == P and "expr" in ob:
            k = mulut if any(s in ob.name for s in ("Mouth", "Teeth", "Tongue")) else mata
            f = K(*[(a, float(ob["expr"] != b)) for a, b in k], e="c") if len(k) > 1 else (lambda t, h=float(ob["expr"] != k[0][1]): h)
            f.loncat = True
            AL.lapis(ob, "hide_render", -1, f, mutlak=True)
            ob.hide_viewport = False


def bicara(a, b, buka="ketawa", tutup="neutral", per=(5, 9)):
    """Daftar kunci mulut buka-tutup dari frame a sampai b."""
    r, f, q, k = random.Random(a * 7 + b), a, True, []
    while f < b:
        k.append((f, buka if q else tutup)); q = not q; f += r.randint(*per)
    return k + [(b, tutup)]


# ---------- siswa
PS = {
    "duduk": dict(SN.POSE["duduk"], upperarm_L=(.2, -.6, -.8), forearm_L=(-.35, -1, .12), upperarm_R=(-.2, -.6, -.8), forearm_R=(.35, -1, .12)),
    "berdiri": dict(upperarm_L=(.22, -.05, -1), forearm_L=(.08, -.25, -1), upperarm_R=(-.22, -.05, -1), forearm_R=(-.08, -.25, -1)),
    "lariA": dict(spine=(0, -.28, 1), thigh_L=(0, -.85, -.65), shin_L=(0, .15, -1), thigh_R=(0, .55, -.9), shin_R=(0, 1, -.35), upperarm_L=(.3, .7, -.7), forearm_L=(0, -.6, -.7), upperarm_R=(-.3, -.8, -.5), forearm_R=(.1, -.6, .8)),
    "lariB": dict(spine=(0, -.28, 1), thigh_R=(0, -.85, -.65), shin_R=(0, .15, -1), thigh_L=(0, .55, -.9), shin_L=(0, 1, -.35), upperarm_R=(-.3, .7, -.7), forearm_R=(0, -.6, -.7), upperarm_L=(.3, -.8, -.5), forearm_L=(-.1, -.6, .8)),
    "sorak": dict(upperarm_L=(.5, -.1, .9), forearm_L=(.15, -.1, 1), upperarm_R=(-.5, -.1, .9), forearm_R=(-.15, -.1, 1)),
    "tarikA": dict(spine=(0, .30, 1), head=(0, -.15, 1), upperarm_L=(.05, -1, -.15), forearm_L=(-.15, -1, 0), upperarm_R=(-.05, -1, -.15), forearm_R=(.15, -1, 0), thigh_L=(.1, -.45, -1), shin_L=(0, -.1, -1), thigh_R=(-.1, .2, -1), shin_R=(0, .45, -1)),
    "tarikB": dict(spine=(0, -.18, 1), head=(0, -.05, 1), upperarm_L=(.1, -.8, -.55), forearm_L=(-.15, -1, .25), upperarm_R=(-.1, -.8, -.55), forearm_R=(.15, -1, .25), thigh_L=(.1, -.45, -1), shin_L=(0, -.1, -1), thigh_R=(-.1, .2, -1), shin_R=(0, .45, -1)),
    "hirup": dict(spine=(0, .12, 1), neck=(0, .15, 1), head=(0, .35, 1), upperarm_L=(.35, .05, -1), forearm_L=(-.1, -.5, -.9), upperarm_R=(-.35, .05, -1), forearm_R=(.1, -.5, -.9)),
    "angguk": dict(spine=(0, -.10, 1), neck=(0, -.3, 1), head=(0, -.45, 1), upperarm_L=(.25, -.05, -1), forearm_L=(0, -.4, -.9), upperarm_R=(-.25, -.05, -1), forearm_R=(0, -.4, -.9)),
    "kartu": dict(spine=(0, -.05, 1), head=(0, -.1, 1), upperarm_L=(.2, -.9, -.35), forearm_L=(-.25, -.5, .9), upperarm_R=(-.2, -.9, -.35), forearm_R=(.25, -.5, .9)),
    "gencet": dict(spine=(.12, -.1, 1), head=(-.2, -.2, 1), upperarm_L=(.4, -.2, .9), forearm_L=(-.2, -.3, 1), upperarm_R=(-.8, -.4, .3), forearm_R=(-.2, -.6, .8), thigh_L=(.2, -.5, -1), shin_L=(0, .3, -1), thigh_R=(-.2, .2, -1), shin_R=(0, .5, -1)),
}
_Q = {}
GADIS = {0, 2, 4, 6, 8}


def siswa(ids):
    """Muat siswa; id 10-18 = salinan kedua dari 00-08."""
    for grup in ([i for i in ids if i < 10], [i for i in ids if i >= 10]):
        if grup:
            ada = set(bpy.data.objects.keys())
            KA.load(KA.SISWA, *[f"CHR_STU0{i % 10}" for i in grup])
            if grup[0] >= 10:
                for o in [o for o in bpy.data.objects if o.name not in ada and o.name.startswith("STU0")]:
                    o.name = "STU1" + o.name[4:].split(".00")[0]
    segar()


def qp(P, nama):
    if nama not in _Q:
        orang(P, loc=O(f"{P}_Root").location.copy(), rz=0, ganti=PS[nama])
        _Q[nama] = {b.name: b.matrix_basis.to_quaternion() for b in O(f"{P}_Rig").pose.bones}
    return _Q[nama]


def aksi(P, loc, rz, *k, **wajah_):
    """aksi("STU03", (x, y, z), arah, (1, "duduk"), (60, "berdiri"))."""
    h = [(f, qp(P, n)) for f, n in k]
    rig = O(f"{P}_Rig")
    if rig.animation_data:
        rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis = h[0][1][pb.name].to_matrix().to_4x4()
    taruh(f"{P}_Root", loc, (0, 0, rz))
    if int(P[4]) in GADIS and "seated" in O(f"{P}_Root"):
        O(f"{P}_Root")["seated"] = float(k[0][1] == "duduk")
        if len({n == "duduk" for _, n in k}) > 1:
            prop(f"{P}_Root", "seated", K(*[(f, float(n == "duduk")) for f, n in k], e="c"))
    for a, b in wajah_.items():
        O(f"{P}_Root")[a] = float(b)
    O(f"{P}_Root").update_tag()
    AL.TULANG[P] = [h, {}]
    segar()


def langkah(a, b, per=16):
    a, b = int(a), int(b)
    return [(f, "lariA" if i % 2 == 0 else "lariB") for i, f in enumerate(range(a, b + per, per // 2))]


def pindah(P, *k, lompat=0.):
    """Jalur akar siswa: (frame, x, y[, z]) koordinat dunia; ditambah hentakan langkah."""
    o = O(f"{P}_Root").location
    G(f"{P}_Root", lx=K(*[(q[0], q[1] - o.x) for q in k], e="l"), ly=K(*[(q[0], q[2] - o.y) for q in k], e="l"))
    lz = [K(*[(q[0], (q[3] if len(q) > 3 else 0) - o.z) for q in k], e="s")]
    if lompat:
        a, b = k[0][0], k[-1][0]
        lz.append(lambda t: lompat * abs(math.sin((t - a) / 8 * math.pi)) if a < t < b else 0)
    G(f"{P}_Root", lz=lz)


def kursi(n):
    segar()
    p = O(f"SET_Chair_{n}").matrix_world.translation
    return (p.x, p.y, -.06)


def salin(berkas, col, awalan, n):
    """Muat koleksi yang sama n kali; kembalikan nama akarnya (awalan_Root, awalan_Root.001, ...)."""
    h = []
    for _ in range(n):
        ada = set(bpy.data.objects.keys())
        KA.load(berkas, col)
        h.append(next(o.name for o in bpy.data.objects if o.name not in ada and o.name.startswith(awalan + "_Root")))
    return h


def gendong(P, root):
    """Tas di punggung siswa/Abel; panggil saat ia berpose tegak."""
    segar()
    M = O(f"{P}_Rig").matrix_world @ O(f"{P}_Rig").pose.bones["spine"].matrix @ O(f"{P}_Rig").data.bones["spine"].matrix_local.inverted()
    O(root).matrix_world = M @ Matrix.Translation((0, .10, .56 if P != "ABEL" else .75))
    tempel_tulang(root, P, "spine")


def cahaya(t, az=0., kuat=1., redup=1., kunci=HANGAT):
    """Cahaya kelas seperti cahaya_kelas(), tapi lampu bantu ikut arah kamera az dan bisa diredupkan."""
    langit((.62, .72, .85), (.45, .62, .85), .24 * redup)
    O("LGT_Sun").data.energy = 3.6 * redup
    for i in range(4):
        O(f"LGT_Neon.{i}").data.energy = 10 * redup
    O("LGT_WindowFill").data.energy = 34 * redup
    q = Matrix.Rotation(R(az), 3, "Z")
    for p, e, c, s in (((-1.5, -1.5, 1.1), 40, kunci, .7), ((1.6, -1.3, .3), 6, (.78, .88, 1), 1.4), ((.9, 1.5, 1.3), 34, PUTIH, .7)):
        lampu(V(t) + q @ V(p), t, e * kuat, c, s)


# ---------- benda kecil
def bahan(nama, rgb, kasar=.6, sinar=0., alfa=1.):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Alpha"].default_value = (*rgb, 1), kasar, alfa
    if sinar:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*rgb, 1), sinar
    return m


def bola(nama, loc, r, m, sk=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=12)
    o = bpy.context.object
    o.name, o.scale = nama, sk
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def kotak(nama, loc, uk, m, rz=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, R(rz)))
    o = bpy.context.object
    o.name, o.scale = nama, uk
    o.data.materials.append(m)
    b = o.modifiers.new("B", "BEVEL"); b.width, b.segments = .008, 2
    return o


def debu(p, f, n=10, sebar=.5, r=.05, naik=.25, warna=(.86, .84, .74), umur=50):
    """Kepulan debu kartun tipis mulai frame f."""
    m = bahan("Debu", warna, .95)
    for i in range(n):
        a = i / n * 6.283
        w = V((math.cos(a) * sebar * random.uniform(.6, 1.1), math.sin(a) * sebar * .5, naik * random.uniform(.3, 1.2)))
        o = bola(f"Debu_{f}_{i}", p, r * random.uniform(.6, 1.2), m)
        u = lambda t: min(1, max(0, (t - f) / umur))  # noqa: E731
        for j in range(3):
            G(o, **{"l" + "xyz"[j]: lambda t, j=j, w=w: w[j] * (1 - (1 - u(t)) ** 3)})
        G(o, s=lambda t: 0 if t < f else math.sin(min(1, u(t) ** .5) * math.pi) * 1.25)


def tetes(P, titik, n=130):
    """Mata berkaca-kaca + tetes air mata di kepala rig sendi; titik = (x, y, z) dunia per mata."""
    m = bahan("AirMata", (.6, .85, 1), .05)
    for i, p in enumerate(titik):
        o = bola(f"Tetes{i}", p, 1, m, (.011, .008, .016)); tempel(o.name, f"{P}_Head")
        G(o, lz=lambda t, i=i: -.13 * ((t / 60 + i * .5) % 1), s=lambda t, i=i: max(.01, min(1, ((t / 60 + i * .5) % 1) * 6, (1 - (t / 60 + i * .5) % 1) * 8)))


def kampus():
    langit((.75, .82, .9), (.35, .55, .85), .55)
    KA.load(SEKOLAH / "SET_school_campus_mini.blend", "SET_school_campus_mini")
    O("LGT_CamSun").hide_render = True
    for nm in ("SET_Furniture", "SET_Decor", "SET_Lights", "SET_Anchors", "SET_SeatAnchors"):
        if nm in bpy.data.collections:
            bpy.data.collections[nm].hide_render = True
    lampu((0, 0, 5), (2.2, 3.2, 0), 3.4, (1, .95, .86), 3, "SUN")


def letak(nama, x, y, sx=1., sy=1.):
    """Tampilkan dan pindahkan perabot kelas ke titik dunia (x, y); akar kelas terputar 180 derajat."""
    o = O(nama)
    o.hide_render = o.hide_viewport = False
    o.location, o.scale = (-x, .54 - y, o.location.z), (sx, sy, 1)
    segar()
