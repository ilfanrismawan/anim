"""Animasi berlapis: tiap kanal = nilai diam + jumlah fungsi waktu, lalu dibakar tiap 2 frame.
Urutan pemakaian: susun scene (fungsi Sxx) -> daftarkan lapisan (J/G/prop/orang_/kam) -> bakar(n)."""
import math
import random
import bpy
from mathutils import Quaternion as Q, Vector as V
from bpy_extras import anim_utils
import scene_nisan as SN
from scene_nisan import O, R, T, N, CC, segar, orang

LAP, TULANG, KAMERA, GETAR, LANGKAH = {}, {}, [], [], 2
PAKAI = {"x": 0, "y": 1, "z": 2}


def mulai():
    LAP.clear(); TULANG.clear(); KAMERA.clear(); GETAR.clear(); random.seed(11)


# ---------- fungsi waktu
def halus(x):
    return x * x * (3 - 2 * x)


def K(*k, e="s"):
    """Kunci (frame, nilai). e: s halus, l linear, c loncat, b melewati lalu balik, g jatuh (kuadrat), k keluar cepat."""
    def f(t):
        if t <= k[0][0]:
            return k[0][1]
        for (a, u), (b, v) in zip(k, k[1:]):
            if t < b:
                x = (t - a) / (b - a)
                if e == "c":
                    return u
                x = {"s": halus(x), "l": x, "g": x * x, "k": 1 - (1 - x) ** 3, "b": 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2}[e]
                return u + (v - u) * x
        return k[-1][1]
    f.loncat = e == "c"
    return f


def SIN(amp, per, a=None, b=None, ph=0., tepi=8):
    """Ayunan; hanya aktif di a..b dengan tepi halus."""
    def f(t):
        w = 1.
        if a is not None:
            w *= halus(min(1, max(0, (t - a) / tepi)))
        if b is not None:
            w *= halus(min(1, max(0, (b - t) / tepi)))
        return w * amp * math.sin(2 * math.pi * (t / per + ph))
    return f


def HIT(amp, *fs, naik=5, turun=14):
    """Hentakan: naik cepat sampai puncak tepat di frame fs, lalu kembali."""
    def f(t):
        y = 0
        for q in fs:
            if q - naik <= t <= q:
                y += halus((t - q + naik) / naik)
            elif q < t < q + turun:
                y += 1 - halus((t - q) / turun)
        return amp * y
    return f


def GTR(amp, f0, per=7, redam=14):
    """Getar teredam mulai f0."""
    return lambda t: 0 if t < f0 else amp * math.exp(-(t - f0) / redam) * math.sin(2 * math.pi * (t - f0) / per + 1.2)


def RIAK(amp, s=0.):
    """Goyang tangan acak halus."""
    return lambda t: amp * (math.sin(t * .071 + s) + .6 * math.sin(t * .137 + s * 2.3) + .35 * math.sin(t * .29 + s * 4.1)) / 1.6


# ---------- pendaftaran lapisan
def lapis(idb, path, idx, *fs, mutlak=False):
    d = LAP.setdefault((idb, path, idx), [mutlak, []])
    d[0] = d[0] or mutlak
    d[1] += fs


def daftar(x):
    return x if isinstance(x, (list, tuple)) else [x]


def G(ob, **k):
    """G("nama", lx=, ly=, lz= (m), rx=, ry=, rz= (derajat), s=, sx=... (pengali mutlak dari skala diam))."""
    o = O(ob) if isinstance(ob, str) else ob
    for a, fs in k.items():
        for f in daftar(fs):
            if a == "s":
                for i in range(3):
                    G(o, **{"s" + "xyz"[i]: f})
            elif a[0] == "l":
                lapis(o, "location", PAKAI[a[1]], f)
            elif a[0] == "r":
                lapis(o, "rotation_euler", PAKAI[a[1]], lambda t, f=f: R(f(t)))
            else:
                i = PAKAI[a[1]]; b = o.scale[i]
                g = lambda t, f=f, b=b: max(1e-4, b * f(t))
                g.loncat = getattr(f, "loncat", False)
                lapis(o, "scale", i, g, mutlak=True)


def J(bagian, P="JULE", **k):
    """Sendi rig empty, tambahan derajat: J("Head", x=.., z=..). bagian "Root" memakai lx/rz dst."""
    if bagian == "Root":
        return G(f"{P}_Root", **k)
    G(f"{P}_{bagian}", **{"r" + a: f for a, f in k.items()})


def prop(root, key, *fs):
    lapis(O(root), f'["{key}"]', -1, *fs, mutlak=True)


def ex(P, *k):
    """Ganti ekspresi: ex("JULE", (1, "neutral"), (80, "kaget"))."""
    for ob in bpy.data.objects:
        if ob.get("chr") == P and "expr" in ob:
            f = K(*[(a, float(ob["expr"] != b)) for a, b in k], e="c") if len(k) > 1 else (lambda t, h=float(ob["expr"] != k[0][1]): h)
            f.loncat = True
            lapis(ob, "hide_render", -1, f, mutlak=True)
            ob.hide_viewport = False


def mata(P="JULE"):
    return [o for o in bpy.data.objects if o.get("chr") == P and "expr" in o and ("_Eye_" in o.name or "Pupil" in o.name)]


def lirik(*k, P="JULE"):
    """(frame, dx, dz) geser bola mata, satuan mm."""
    for o in mata(P):
        G(o, lx=K(*[(a, x / 1000) for a, x, z in k]), lz=K(*[(a, z / 1000) for a, x, z in k]))


def kedip(*fs, P="JULE", tutup=None):
    """Kedip di frame fs; tutup=(a, b) = mata tertutup dari a sampai b."""
    def f(t):
        y = 1.
        for q in fs:
            y = min(y, max(.08, abs(t - q) / 5))
        if tutup and t < tutup[1]:
            y = .07
        elif tutup and t < tutup[1] + 6:
            y = min(y, .07 + .93 * (t - tutup[1]) / 6)
        return y
    for o in bpy.data.objects:
        if o.get("chr") == P and "expr" in o and ("_Eye_" in o.name or "Pupil" in o.name or "EyeWhite" in o.name):
            G(o, sz=f)


def tidur(bangun, P="JULE"):
    """Mata terpejam (lengkung) sampai frame bangun, lalu mata kaget."""
    for o in bpy.data.objects:
        if o.get("chr") != P or "expr" not in o:
            continue
        arc = "EyeArc" in o.name
        if arc:
            o.scale.z *= -1; o.hide_viewport = False
        if arc or (o["expr"] == "kaget" and any(k in o.name for k in ("EyeWhite", "Pupil", "Lash"))):
            lapis(o, "hide_render", -1, K((1, float(not arc)), (bangun, float(arc)), e="c"), mutlak=True)


def batas(saring):
    """Batas dunia (min, max) semua titik mesh yang tampil dan lolos saringan nama."""
    segar(); dg = bpy.context.evaluated_depsgraph_get(); a, b = [9e9] * 3, [-9e9] * 3
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.hide_render and saring(o.name):
            e = o.evaluated_get(dg); m = e.to_mesh(); w = e.matrix_world
            for v in m.vertices:
                q = w @ v.co
                for i in range(3):
                    a[i], b[i] = min(a[i], q[i]), max(b[i], q[i])
            e.to_mesh_clear()
    return V(a), V(b)


def masuk_kaca(sela=.05):
    """Geser Jule ke belakang supaya tidak menembus kaca depan akuarium."""
    a, b = batas(lambda n: n.startswith(("JULE", "Nisan_Tahap")) and "Lumut_Kaca" not in n)
    d = T("Aku_KacaDepan").y + sela - a.y; ruang = T("Aku_LatarBelakang").y - .02 - b.y
    g = max(0, min(d, ruang)); G("JULE_Root", ly=lambda t: g)
    print(f"KACA geser {g:.3f} butuh {d:.3f} ruang {ruang:.3f}", flush=True)


def tempel(anak, induk):
    a, b = O(anak), O(induk)
    segar(); m = a.matrix_world.copy()
    a.parent, a.matrix_parent_inverse = b, b.matrix_world.inverted()
    segar()
    assert (a.matrix_world.translation - m.translation).length < 1e-3


def tempel_tulang(anak, P, tulang):
    a, rig = O(anak), O(f"{P}_Rig")
    segar(); m = a.matrix_world.copy()
    a.parent, a.parent_type, a.parent_bone = rig, "BONE", tulang
    pb = rig.pose.bones[tulang]
    a.matrix_parent_inverse = (rig.matrix_world @ pb.matrix @ __import__("mathutils").Matrix.Translation((0, pb.length, 0))).inverted()
    a.matrix_basis = m
    segar()


def remah(p, f, n=9, v=(0, -.5, .35), sebar=.45, r=(.004, .011), mat=None, g=2.2, umur=55):
    """Remah batu beterbangan dari titik p mulai frame f."""
    mat = mat or O("Nisan_Tahap0").data.materials[0]
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(*r), location=p)
        o = bpy.context.object; o.name = f"Remah_{f}_{i}"; o.data.materials.append(mat)
        w = V(v) + V([random.uniform(-sebar, sebar) for _ in range(3)])
        for a, j in PAKAI.items():
            G(o, **{"l" + a: lambda t, j=j, w=w: (lambda s: w[j] * s - (g * s * s / 2 if j == 2 else 0))(max(0, t - f) / 60)})
            G(o, **{"r" + a: lambda t, q=random.uniform(-400, 400): q * max(0, t - f) / 60})
        G(o, s=lambda t: 1. if f <= t < f + umur - 10 else max(0, (f + umur - t) / 10) if f + umur - 10 <= t < f + umur else 0.)


# ---------- rig bertulang
def orang_(P, *kunci, loc, rz):
    """kunci: (frame, (pose, ...), ganti atau None). Dihitung dulu semua, dibakar belakangan."""
    rig, h = O(f"{P}_Rig"), []
    for f, ps, gt in kunci:
        orang(P, *daftar(ps), loc=loc, rz=rz, ganti=gt)
        h.append((f, {b.name: b.matrix_basis.to_quaternion() for b in rig.pose.bones}))
    TULANG[P] = [h, {}]


def tl(P, tulang, sumbu, *fs):
    """Putaran tambahan (derajat) di sumbu lokal tulang."""
    TULANG[P][1].setdefault(tulang, []).extend((sumbu, f) for f in fs)


def hidup(P, kedip_=(70, 190), ph=0.):
    """Napas dan kedip tokoh pendukung."""
    r = O(f"{P}_Root")
    if "breath" in r:
        prop(f"{P}_Root", "breath", lambda t: .5 + .5 * math.sin(t / 150 * 6.283 + ph))
    if "eyes_open" in r:
        prop(f"{P}_Root", "eyes_open", lambda t: min([1.] + [max(0, abs(t - q) / 5) for q in kedip_]))
    elif "blink" in r:
        b = r["blink"]
        prop(f"{P}_Root", "blink", lambda t: max([b] + [1 - abs(t - q) / 5 for q in kedip_]))


# ---------- kamera
def kam(*k, e="s"):
    """(frame, dict(h=, az=, el=, uv=, t=, roll=)); yang tidak disebut ikut kamera gambar uji."""
    d = dict(SN.KAM); s = []
    for f, q in k:
        d = {**d, **q}; s.append((f, d))
    KAMERA[:] = [s, e]


def getar(**k):
    """Tambahan gerak kamera: rx, ry, rz derajat; lx, ly, lz meter."""
    GETAR.extend(k.items())


# ---------- pembakaran
def fcurve(idb, path, idx):
    ad = idb.animation_data
    bag = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return bag.fcurves.find(path, index=max(idx, 0))


def tulis(idb, path, idx, fr, nilai, loncat=False):
    assert idb.keyframe_insert(path, index=idx, frame=1), (idb.name, path)
    fc = fcurve(idb, path, idx)
    if max(nilai) - min(nilai) < 1e-7:
        fc.keyframe_points[0].co = (1, nilai[0]); fc.update(); return
    if loncat:
        q = [(f, v) for i, (f, v) in enumerate(zip(fr, nilai)) if i == 0 or v != nilai[i - 1]]
        fr, nilai = zip(*q)
    kp = fc.keyframe_points
    kp.add(len(fr) - 1)
    kp.foreach_set("co", [x for q in zip(fr, nilai) for x in q])
    for p in kp:
        p.interpolation = "CONSTANT" if loncat else "LINEAR"
    fc.update()


def bakar(n):
    S = bpy.context.scene
    S.frame_start, S.frame_end = 1, n
    fr = sorted(set(range(1, n + 1, LANGKAH)) | {n})
    segar()
    if KAMERA:                                   # hitung kamera sebelum ada kunci lain
        s, e = KAMERA; c = SN.KAM["o"]; hs = []
        for f in fr:
            def nil(key, i=None):
                return K(*[(a, d[key] if i is None else d[key][i]) for a, d in s], e=e)(f)
            az, el, h, t = nil("az"), nil("el"), nil("h"), V([nil("t", i) for i in range(3)])
            d = h * c.data.lens / 36
            c.location = t + d * V((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el))))
            CC.aim_at_screen(c, t, nil("uv", 0), nil("uv", 1), roll_deg=nil("roll"))
            hs.append((c.location.copy(), c.rotation_euler.copy(), d))
        if SN.KAM["tembus"]:
            for i in (0, len(hs) // 2, -1):
                SN.tembusi(hs[i][0], V([K(*[(a, d["t"][j]) for a, d in s], e=e)(fr[i]) for j in range(3)]), hs[i][2])
        for i in range(3):
            tulis(c, "location", i, fr, [q[0][i] for q in hs]); tulis(c, "rotation_euler", i, fr, [q[1][i] for q in hs])
        tulis(c.data, "dof.focus_distance", -1, fr, [q[2] for q in hs])
        for a, f in GETAR:
            path, i = ("location" if a[0] == "l" else "rotation_euler"), PAKAI[a[1]]
            fc = fcurve(c, path, i); v0 = [fc.evaluate(x) for x in fr]
            fc.keyframe_points.clear()
            tulis(c, path, i, fr, [v + (f(x) if a[0] == "l" else R(f(x))) for v, x in zip(v0, fr)])
    elif GETAR:
        c = SN.KAM["o"]
        for a, f in GETAR:
            path, i = ("location" if a[0] == "l" else "rotation_euler"), PAKAI[a[1]]
            b = getattr(c, path)[i]
            tulis(c, path, i, fr, [b + (f(x) if a[0] == "l" else R(f(x))) for x in fr])
    jadwal = []
    for (idb, path, idx), (mutlak, fs) in LAP.items():
        b = 0. if mutlak else float(getattr(idb, path)[idx] if idx >= 0 else getattr(idb, path))
        lc = any(getattr(f, "loncat", False) for f in fs)
        q = range(1, n + 1) if lc else fr
        jadwal.append((idb, path, idx, q, [b + sum(f(t) for f in fs) for t in q], lc))
    for P, (h, tam) in TULANG.items():
        rig = O(f"{P}_Rig")
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            q0, seri = None, []
            for t in fr:
                a = h[0]; b = h[-1]
                for u, v in zip(h, h[1:]):
                    if u[0] <= t <= v[0]:
                        a, b = u, v
                if t <= h[0][0]:
                    b = a
                elif t >= h[-1][0]:
                    a = b
                x = 0 if a[0] == b[0] else halus((t - a[0]) / (b[0] - a[0]))
                q = a[1][pb.name].slerp(b[1][pb.name], x)
                for s, f in tam.get(pb.name, []):
                    q = q @ Q({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[s], R(f(t)))
                if q0 and q.dot(q0) < 0:
                    q = -q
                q0 = q; seri.append(q)
            for i in range(4):
                jadwal.append((rig, f'pose.bones["{pb.name}"].rotation_quaternion', i, fr, [q[i] for q in seri], False))
    for idb, path, idx, q, v, lc in jadwal:
        tulis(idb, path, idx, list(q), v, lc)
    S.frame_set(1)
