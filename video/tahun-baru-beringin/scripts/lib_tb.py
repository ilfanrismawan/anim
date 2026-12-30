"""Helper aset tahun-baru-beringin (di dalam Blender 5.2). Turunan lib_nisan: meter, Z atas, depan ke -Y, kontrol di <ASET>_Root."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, r"D:\Anim\video\jule-nyemil-batu-nisan\scripts")
import lib_nisan as LN  # noqa: E402
LN.ROOT = HERE.parent
LN.TEX = HERE.parent / "assets" / "textures"
from lib_nisan import *  # noqa: E402,F401,F403
from lib_nisan import V, R, math, random, bpy, noise, mesh, clay, bsdf, drv, empty, relink_new, srgb, stone  # noqa: E402
ROOT, TEX = LN.ROOT, LN.TEX
sys.path.insert(0, str(HERE))


def catmull(pts, n):
    """Titik + jari-jari (x,y,z,r) dihaluskan jadi n sampel."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    m, out = len(pts) - 1, []
    for i in range(n):
        t = i / (n - 1) * m
        k = min(int(t), m - 1)
        f = t - k
        a, b, c, d = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append([.5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f ** 3) for j in range(4)])
    return out


class Akar:
    """Pengumpul tabung akar: satu mesh berisi banyak tabung. self.sumbu = titik sumbu tiap vertex (untuk bobot tulang)."""
    def __init__(self):
        self.v, self.f, self.sumbu = [], [], []

    def add(self, pts, n=16, seg=7, benjol=.18, seed=None):
        """pts = [(x,y,z,r), ...]"""
        s = random.random() * 50 if seed is None else seed
        c = catmull(pts, n)
        base, up = len(self.v), V((.31, .87, .39)).normalized()
        for i, q in enumerate(c):
            p = V(q[:3])
            t = (V(c[min(i + 1, n - 1)][:3]) - V(c[max(i - 1, 0)][:3])).normalized()
            u = (up - t * up.dot(t)).normalized()
            up, w = u, t.cross(u)
            for j in range(seg):
                a = j * math.tau / seg
                r = max(.0008, q[3]) * (1 + benjol * noise.noise(V((s + math.cos(a), i * .7 + math.sin(a), s))))
                self.v.append(p + (u * math.cos(a) + w * math.sin(a)) * r)
                self.sumbu.append(p)
        for i in range(n - 1):
            for j in range(seg):
                a, b = base + i * seg + j, base + i * seg + (j + 1) % seg
                self.f.append((a, b, b + seg, a + seg))
        self.f.append(tuple(base + j for j in reversed(range(seg))))
        self.f.append(tuple(base + (n - 1) * seg + j for j in range(seg)))
        return self

    def jadi(self, n, m, col, par=None):
        return mesh(n, self.v, self.f, m, col, par)


def kayu(name, a, b, rough=.85, scale=6., bump=.5):
    """Kulit akar: garis serat memanjang + bercak, clay."""
    m = stone(name, a, b, rough, bump, scale)
    return m


def tetes(n, loc, h, w, m, col, par, putar=0., seg=20):
    """Lidah api: tetes dengan ujung meliuk; origin di dasar."""
    vs, fs, N = [], [], 14
    for i in range(N + 1):
        t = i / N
        r = w * (math.sin(math.pi * min(1, t * 1.02) ** .62) * (1 - t) ** .35 + .02 * (1 - t))
        ox, oy = .20 * h * t * t * math.sin(t * 4 + putar), .12 * h * t * t * math.cos(t * 4 + putar)
        for j in range(seg):
            a = j * math.tau / seg
            vs.append((ox + math.cos(a) * r, oy + math.sin(a) * r, h * t))
    for i in range(N):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    fs.append(tuple(reversed(range(seg))))
    o = mesh(n, vs, fs, m, col, par, local=True)
    o.location = loc
    o.visible_shadow = False
    return o


def nyala_mat(n, c, e):
    m = bpy.data.materials.get(n)
    if m:
        return m
    m = clay(n, c, .6, emit=e)
    bsdf(m).inputs["Base Color"].default_value = (0, 0, 0, 1)
    return m


def api(n, loc, h, root, col, expr, w=None, watt=30, par=None, seed=0.):
    """Api clay 3 lapis + lampu. expr = ukuran 0..1 (nama properti root). Kedip memakai `frame`."""
    w = w or h * .30
    par = par or root
    M = (nyala_mat("Api_Luar", (255, 62, 0), 1.0), nyala_mat("Api_Tengah", (255, 140, 0), 1.35), nyala_mat("Api_Inti", (255, 222, 90), 1.7))
    out = []
    for i, (k, dy) in enumerate(((1, 0), (.68, -.32), (.40, -.55))):
        o = tetes(f"{n}_Api{i}", (loc[0], loc[1] + dy * w, loc[2]), h * k, w * k, M[i], col, par, seed + i)
        for ax, amp in ((0, .07), (1, .07), (2, .16)):
            drv(o, "scale", root, f"max(0.0001,({expr})*(1+{amp}*sin(frame*{.29 + .07 * i:.2f}+{seed + i * 2:.2f})))", ax)
        out.append(o)
    if watt:
        l = bpy.data.lights.new(f"{n}_Cahaya", "POINT")
        l.color, l.shadow_soft_size = (1, .52, .20), max(.04, w)
        o = bpy.data.objects.new(f"{n}_Cahaya", l)
        col.objects.link(o)
        o.parent, o.location = par, (loc[0], loc[1] - w * 1.6, loc[2] + h * .7)
        drv(l, "energy", root, f"{watt}*({expr})*(1+.12*sin(frame*.37+{seed:.2f}))")
        out.append(o)
    return out


def daun(n, titik, m, col, par, besar=(.10, .055)):
    """Daun beringin: satu mesh berisi banyak daun lipat. titik = [(posisi, normal)]"""
    vs, fs = [], []
    for p, nn in titik:
        nn = V(nn).normalized()
        t = nn.cross(V((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1)))).normalized()
        s = nn.cross(t)
        k = random.uniform(.7, 1.25)
        a, b = besar[0] * k, besar[1] * k
        i, p = len(vs), V(p)
        vs += [p, p + t * a * .5 + s * b + nn * .02, p + t * a + nn * .01, p + t * a * .5 - s * b + nn * .02, p + t * a * .5]
        fs += [(i, i + 4, i + 1), (i + 4, i + 2, i + 1), (i, i + 3, i + 4), (i + 4, i + 3, i + 2)]
    return mesh(n, vs, fs, m, col, par, smooth=False)


def ke_tulang(o, rig, bone):
    """Tempel objek ke tulang tanpa mengubah posisi dunia."""
    bpy.context.view_layer.update()
    w = o.matrix_world.copy()
    o.parent, o.parent_type, o.parent_bone = rig, "BONE", bone
    bpy.context.view_layer.update()
    o.matrix_world = w


def bobot(o, rig, sumbu, bones, p=5):
    """Bobot otomatis: jarak titik sumbu ke ruas tulang."""
    seg = [(b, rig.data.bones[b].head_local, rig.data.bones[b].tail_local) for b in bones]
    vg = {b: o.vertex_groups.new(name=b) for b in bones}
    for i, q in enumerate(sumbu):
        w = []
        for b, h, t in seg:
            d = t - h
            k = max(0, min(1, (q - h).dot(d) / d.length_squared))
            w.append((1 / max(.015, (q - (h + d * k)).length) ** p, b))
        w = sorted(w, reverse=True)[:3]
        s = sum(x for x, _ in w)
        for x, b in w:
            if x / s > .02:
                vg[b].add([i], x / s, "REPLACE")
    md = o.modifiers.new("Rig", "ARMATURE")
    md.object = rig


def arah(rig, bone, vec, putar=0.):
    """Arahkan tulang ke vec (ruang armature), sumbu lain ikut seminimal mungkin."""
    from mathutils import Matrix
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    pb.rotation_mode = "QUATERNION"
    M = pb.matrix.copy()
    y = M.col[1].to_3d().normalized()
    q = y.rotation_difference(V(vec).normalized())
    rot = q.to_matrix() @ M.to_3x3().normalized()
    if putar:
        rot = Matrix.Rotation(math.radians(putar), 3, V(vec).normalized()) @ rot
    pb.matrix = Matrix.Translation(M.translation) @ rot.to_4x4()
    bpy.context.view_layer.update()


def simpan_aksi(rig, nama):
    a = bpy.data.actions.new(nama)
    a.use_fake_user = True
    rig.animation_data_create().action = a
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.keyframe_insert("rotation_quaternion", frame=1)
        pb.keyframe_insert("location", frame=1)
    return a


def netral(rig):
    if rig.animation_data:
        rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion, pb.location, pb.scale = (1, 0, 0, 0), (0, 0, 0), (1, 1, 1)
    bpy.context.view_layer.update()
