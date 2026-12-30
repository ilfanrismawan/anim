"""Tiga teman KKN berjaket almamater biru, diturunkan dari badan Deyan (dirampingkan) -> assets/chr_teman/CHR_TemanKKN.blend. File Deyan tidak diubah.
CHR_Teman1 rambut mangkok, CHR_Teman2 kerudung, CHR_Teman3 rambut pendek + kacamata. TMNi_Root: blink, smile, mouth_open, brow_up, look_x, look_y.
Aksi TMNi_POSE_Netral, _Panik (lari di tempat, 60 frame, bisa diulang), _Mangkok (dua tangan memegang mangkok di dada),
_Telunjuk (telunjuk kanan terangkat, tangan kiri menyodorkan mangkok; pakai `telunjuk` 1), _Tabur (ambil garam, ayun, lempar di frame 31; 60 frame, bisa diulang)."""
import sys, random, bmesh
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_siluman import *  # noqa
T_mod = T; start(); O = bpy.data.objects; random.seed(3)
BUANG = ("Hair", "Sulur", "Bando", "IrisanBonteng", "DaguGanda", "KausBintil", "HP", "Dompet")
lerp = lambda a, b, t: a + (b - a) * t  # noqa: E731
hal = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))  # noqa: E731
BARU = {"thigh": ((.098, 0, .69), (.104, -.005, .40)), "shin": ((.104, -.005, .40), (.108, .01, .085)), "foot": ((.108, .01, .085), (.112, -.13, .025)),
        "upperarm": ((.172, 0, 1.235), (.245, .012, 1.025)), "forearm": ((.245, .012, 1.025), (.275, -.02, .81)), "hand": ((.275, -.02, .81), (.283, -.035, .70))}
TEBAL = dict(thigh=.60, shin=.64, foot=.88, upperarm=.62, forearm=.70, hand=.92)


def badan(p):
    a, n = hal(.78, .90, p.z), hal(1.295, 1.345, p.z); sx, sy = lerp(lerp(.56, .53, a), .86, n), lerp(lerp(.56, .44, a), .86, n); return V((p.x * sx, p.y * sy, p.z))
def kepala(p): s = lerp(.78, .92, hal(1.38, 1.58, p.z)); return V((p.x * s, p.y * .95, p.z))  # noqa: E302,E704


def T_join(o, ujung, m, C, n): return T_mod.join([o, T_mod.sph("x", ujung, (.0137, .0137, .0137), m, C, None, 16)], n)  # noqa: E704


def teman(i, kulit_rgb, rambut_rgb, kaus_rgb, tinggi):
    N = f"TMN{i}_"; C = muat(DEYAN0, "CHR_Deyan_Bonteng")[0]; ob = list(C.all_objects)
    for o in ob:
        n = o.name.split(".0")[0]
        if any(n.startswith("DEYAN_" + b) for b in BUANG): O.remove(o, do_unlink=True); continue
        o.name = n.replace("DEYAN_", N)
    r, rig = O[N + "Root"], O[N + "Rig"]; istirahat(rig); [r.pop(k, None) for k in ("masker", "hp", "dompet")]; ob = [o for o in C.all_objects if o.type == "MESH"]
    for m in {m for o in ob for m in o.data.materials if m}:
        n = m.name.split(".0")[0]; m.name = n.replace("Deyan", f"Teman{i}")
        rgb = dict(MAT_Deyan_Skin=kulit_rgb, MAT_Deyan_Lid=kulit_rgb, MAT_Deyan_Hair=rambut_rgb, MAT_Deyan_KausBontengKain=kaus_rgb, MAT_Deyan_KausGarisKain=kaus_rgb).get(n)
        if rgb:
            b = bsdf(m); s = b.inputs["Base Color"]; [m.node_tree.links.remove(l) for l in list(s.links)]; s.default_value = (*[(c / 255) ** 2.2 for c in rgb], 1)
    # peta tiap tulang: posisi istirahat lama -> baru
    T = {}
    for b in rig.data.bones:
        q = b.name.split(".")[0]
        if q in BARU:
            k = 1 if b.name.endswith("L") else -1; h, t = [V((k * p[0], p[1], p[2])) for p in BARU[q]]; h0, d0 = b.head_local.copy(), b.tail_local - b.head_local; d = t - h; q_ = d0.rotation_difference(d); tb = TEBAL[q]
            def f(p, h=h, h0=h0, d=d, u0=d0.normalized(), l0=d0.length, q_=q_, tb=tb): v = p - h0; a = v.dot(u0); return h + d * (a / l0) + q_ @ (v - u0 * a) * tb  # noqa: E704
        else: f = kepala if q == "head" else (lambda p: V((p.x * .72, p.y * .72, p.z))) if q == "neck" else badan
        T[b.name] = f
    for o in ob:
        n = o.name[5:]; g = {x.index: x.name for x in o.vertex_groups}; W = [[(T[g[e.group]], e.weight) for e in v.groups if e.weight > 0] for v in o.data.vertices]
        if n in ("KartuKKN", "AlmamaterKancing"):               # benda kaku: pindah tanpa gepeng
            if n == "KartuKKN":                                  # hapus tulisan nama "DEYAN" di bawah KKN
                me, z0 = o.data, min(v.co.z for v in o.data.vertices); bm = bmesh.new(); bm.from_mesh(me); H = next(i for i, m in enumerate(me.materials) if "KerahKain" in m.name)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == H and f.calc_center_median().z < z0 + .036], context="FACES"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(me); bm.free()
            P = [v.co.copy() for v in o.data.vertices]
            if n == "KartuKKN": c = sum(P, V()) / len(P); u = badan(c) + V((0, -.022, .02)); Q = [u + (p - c) * .72 for p in P]
            else: Q = [badan(p) + V((0, -.004, 0)) for p in P]
            for v, q in zip(o.data.vertices, Q): v.co = q
            continue
        def peta(p, w): s = sum(x for _, x in w); q = sum((f(p) * x for f, x in w), V()) / s; return V((q.x, q.y + .003, 1.10 + (q.z - 1.08) * .62)) if n == "AlmamaterTeksKKN" else q  # noqa: E704
        kb = o.data.shape_keys.key_blocks if o.data.shape_keys else None
        for D in (kb or [o.data.vertices]):
            for v, w in zip(D.data if kb else D, W): v.co = peta(v.co.copy(), w)
        if kb:
            for v, x in zip(o.data.vertices, kb[0].data): v.co = x.co
    J = {b.name: b.matrix_local.to_3x3() @ V((0, 0, 1)) for b in rig.data.bones}; bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    for b in rig.data.edit_bones:
        q = b.name.split(".")[0]
        if q in BARU: b.use_connect = False; k = 1 if b.name.endswith("L") else -1; b.head, b.tail = [V((k * p[0], p[1], p[2])) for p in BARU[q]]; b.align_roll(J[b.name])
    bpy.ops.object.mode_set(mode="OBJECT"); prop(r, "telunjuk", 0, "jari telunjuk kanan mengacung")
    h, t = [V((-p[0], p[1], p[2])) for p in BARU["hand"]]; kl = next(m for m in O[N + "Hand_R"].data.materials); jr, *_ = tabung(N + "Telunjuk", [([h.lerp(t, u) + V((0, -.012, 0)) for u in (.55, .8, 1., 1.2, 1.4, 1.52)], .0155, .0135)], kl, C, 16)
    jr = T_join(jr, h.lerp(t, 1.52) + V((0, -.012, 0)), kl, C, N + "Telunjuk"); kulit(jr, rig, "hand.R"); show_if(jr, r, "telunjuk>0.5"); r.scale = (tinggi,) * 3; C.name = f"CHR_Teman{i}"; return N, C, r, rig


def el(az, z, k=1.):
    """titik di permukaan kepala ramping (setelah peta), diperbesar k; az 0 = depan."""
    u = (z - 1.545) / .186; q = math.sqrt(max(0, 1 - min(1, u * u))); return V((.176 * k * q * math.sin(az), -.166 * k * q * math.cos(az) + .004, 1.545 + (z - 1.545) * k))


def rambut(N, C, rig, m, ujung, n=46, tebal=.021, k=1.07):
    G = []
    for i in range(n):
        az = math.tau * i / n; z1 = ujung(az) + random.uniform(-.006, .006); G.append(([el(az + .10 * math.sin(u * 3), lerp(1.728, z1, u ** 1.25), k) + V((0, .01 * (1 - u), .008 * (1 - u))) for u in [j / 9 for j in range(10)]], tebal * .55, tebal))
    o, *_ = tabung(N + "Rambut", G, m, C, 10); kap = mesh(N + "RambutDasar", *[(lambda A: (A, [(a * 40 + b, a * 40 + (b + 1) % 40, (a + 1) * 40 + (b + 1) % 40, (a + 1) * 40 + b) for a in range(9) for b in range(40)]))([tuple(el(math.tau * b / 40, lerp(1.7305, max(ujung(math.tau * b / 40) + .012, 1.40), a / 9), 1.035)) for a in range(10) for b in range(40)])][0], m, C); [kulit(x, rig, "head") for x in (o, kap)]


def pose_semua(N, rig):
    def tangan(s, k, p, siku, h): dua_ruas(rig, "upperarm." + s, "forearm." + s, (k * p[0], p[1], p[2]), (k * siku[0], siku[1], siku[2])); arah(rig, "hand." + s, (k * h[0], h[1], h[2]))  # noqa: E704
    def netral(t, f):
        putar_dunia(rig, "chest", x=.8 * math.sin(math.tau * f / 60)); [tangan(s, k, (.285, -.03, .80), (1, .6, 0), (.05, -.15, -1)) for s, k in (("L", 1), ("R", -1))]
    def panik(t, f):  # noqa: E306
        a = math.tau * f / 30; putar_dunia(rig, "pelvis", x=7, geser=(0, 0, .018 * math.cos(2 * a) - .022)); putar_dunia(rig, "head", x=-6, z=14 * math.sin(math.tau * f / 60))
        for s, k in (("L", 1), ("R", -1)):
            c = math.sin(a) * k; dua_ruas(rig, "thigh." + s, "shin." + s, (k * .105, -.17 * c, .10 + .15 * max(0, math.cos(a) * k)), (0, -1, .1)); arah(rig, "foot." + s, (0, -1, -.35 - .5 * max(0, -c)))
            tangan(s, k, (.30, -.10 + .03 * c, 1.42 + .05 * math.sin(2 * a + k)), (1, .1, -.3), (-.25, -.15, 1))
    def mangkok(t, f):  # noqa: E306
        [tangan(s, k, (.135, -.255, .995), (1, .35, -.5), (-.45, -.75, .12)) for s, k in (("L", 1), ("R", -1))]
    def sodor(): tangan("L", 1, (.165, -.235, .955), (1, .35, -.6), (-.62, -.78, .06))  # noqa: E306,E704
    def telunjuk(t, f):  # noqa: E306
        a = math.sin(math.tau * f / 60); putar_dunia(rig, "head", x=-3, z=-5, y=4 + 1.5 * a); sodor(); tangan("R", -1, (.275, -.17, 1.29 + .010 * a), (1, .25, -.6), (-.05, -.12, 1))
    def tabur(t, f):  # noqa: E306
        K = ((0, (-.02, -.29, 1.14), (-.45, -.30, -.85), 0), (8, (-.02, -.29, 1.115), (-.45, -.30, -.85), 0), (22, (.33, .02, 1.43), (.25, .35, .9), -16), (30, (.20, -.40, 1.33), (-.05, -.95, .30), 15), (36, (.15, -.42, 1.16), (-.1, -.9, -.4), 17), (60, (-.02, -.29, 1.14), (-.45, -.30, -.85), 0))
        i = max(j for j in range(len(K) - 1) if K[j][0] <= f); A, B = K[i], K[i + 1]; u = hal(A[0], B[0], f); putar_dunia(rig, "chest", z=lerp(A[3], B[3], u) * .6, x=max(0, lerp(A[3], B[3], u)) * .35)
        sodor(); tangan("R", -1, tuple(V(A[1]).lerp(V(B[1]), u)), (1, .3, -.45), tuple(V(A[2]).lerp(V(B[2]), u)))
    for nm, p in (("Netral", netral), ("Panik", panik), ("Mangkok", mangkok), ("Telunjuk", telunjuk), ("Tabur", tabur)): rekam_geser(rig, f"{N}POSE_{nm}", p)
    istirahat(rig); rig.animation_data.action = bpy.data.actions[N + "POSE_Netral"]


CARI = lambda N, n: next(m for m in bpy.data.materials if m.name == f"MAT_Teman{N[3]}_{n}")  # noqa: E731
# 1: rambut mangkok
N, C, r, rig = teman(1, (222, 168, 128), (30, 24, 24), (236, 150, 62), 1.0); rambut(N, C, rig, CARI(N, "Hair"), lambda a: lerp(1.600, 1.465, hal(.55, 1.5, abs((a + math.pi) % math.tau - math.pi)))); pose_semua(N, rig)
# 2: kerudung
N, C, r, rig = teman(2, (236, 188, 150), (44, 30, 26), (250, 236, 214), .94); KN = clayb("ST_Kerudung", (238, 170, 178), .8, .15); SG = 64; vs = []; fs = []; tepi = []
def buka(a): return math.sqrt(max(0, 1 - (a / R(56)) ** 2)) if abs(a) < R(56) else 0  # noqa: E302,E704
A_ = [math.tau * j / SG - math.pi for j in range(SG)]
for j, a in enumerate(A_):                                       # dua kulit: atas (ubun-ubun ke tepi wajah) dan bawah (tepi wajah ke dada)
    b = buka(a); za, zb = 1.548 + .092 * b, 1.548 - .150 * b
    K = [el(a, lerp(1.7309, za, (i / 8) ** 1.3), 1.10) for i in range(9)] + [el(a, lerp(zb, 1.420, i / 5), 1.10 + .02 * i / 5) for i in range(6)]
    K += [V((lerp(.124, .272, u ** .75) * math.sin(a), -lerp(.122, .205, u ** .6) * math.cos(a) * (1 if abs(a) < 1.57 else .85) + .004, 1.40 - .235 * u + .03 * u * abs(math.sin(a)) + .006 * math.sin(a * 9) * u)) for u in [i / 8 for i in range(9)]]; vs += [tuple(p) for p in K]
    if b: tepi.append((a, K[8], K[9]))
n = 24
for j in range(SG):
    for i in range(n - 1):
        q = (j + 1) % SG
        if i == 8 and (buka(A_[j]) or buka(A_[q])): continue
        fs.append((j * n + i, j * n + i + 1, q * n + i + 1, q * n + i))
o = mesh(N + "Kerudung", vs, fs, KN, C); vg = {k: o.vertex_groups.new(name=k) for k in ("head", "chest")}
for v in o.data.vertices: w = hal(1.30, 1.42, v.co.z); vg["head"].add([v.index], w, "REPLACE"); vg["chest"].add([v.index], 1 - w, "REPLACE")
o.modifiers.new("Tebal", "SOLIDIFY").thickness = .010; o.parent = rig; o.modifiers.new("Rig", "ARMATURE").object = rig
L_ = [p for _, p, _ in tepi] + [p for _, _, p in reversed(tepi)]; o, *_ = tabung(N + "KerudungTepi", [(L_ + L_[:2], .011, .011)], KN, C, 10); kulit(o, rig, "head"); pose_semua(N, rig)
# 3: rambut pendek + kacamata
N, C, r, rig = teman(3, (190, 130, 92), (52, 34, 24), (120, 176, 196), 1.05); rambut(N, C, rig, CARI(N, "Hair"), lambda a: (lambda q: lerp(lerp(1.660, 1.585, hal(.7, 1.2, q)), 1.435, hal(1.75, 2.3, q)))(abs((a + math.pi) % math.tau - math.pi)), 60, .013, 1.05); BK = clayb("ST_Bingkai", (32, 30, 36), .35)
G = [T.tor("x", (k * .052, -.166, 1.556), .043, .0055, BK, C, (R(90), 0, 0)) for k in (-1, 1)] + [T.box("x", (0, -.172, 1.562), (.022, .006, .007), BK, C, None, .002)]
G += [T.box("x", (k * .130, -.085, 1.560), (.006, .175, .008), BK, C, None, .002, (0, 0, R(-k * 24))) for k in (-1, 1)]; kulit(T.join(G, N + "Kacamata"), rig, "head"); pose_semua(N, rig)
[bpy.data.actions.remove(a) for a in list(bpy.data.actions) if a.name.startswith("DEYAN")]
print("QA aksi", [a.name for a in bpy.data.actions]); save(ROOT / "assets/chr_teman/CHR_TemanKKN.blend")
