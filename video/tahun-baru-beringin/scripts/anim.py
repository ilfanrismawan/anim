"""Mesin animasi shot tahun-baru-beringin. Semua waktu = detik VO (global). Gerak dibakar tiap 2 frame, interpolasi linear.
Aktor("JULE"|"ASEP"|"ABEL"|"JURIG"): .main([(t, pose, durasi)]) .jalur([(t,(x,y,z),rz)]) .muka([(t, ekspresi)]) .kunci([(t,{prop:nilai})]) .bicara(a,b) .lari(a,b) .gemetar(a,b,derajat) .tambah(fungsi)"""
import math
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion as Q, Vector as V
sys.path[:0] = [str(Path(__file__).resolve().parent), r"D:\Anim\.agents\skills\educational-3d-director\scripts"]
import tb_api as T
import compose_camera as cc
P0 = Path(__file__).resolve().parents[1]; AMP = np.load(P0 / "timing/amplop60.npy"); O, R, FPS = T.O, math.radians, 60
PETA = {"dada": ("Spine", "spine", "spine2"), "kepala": ("Head", "head", "head"), "bahuL": ("Shoulder_L", "upperarm.L", "upperarm.L"), "bahuR": ("Shoulder_R", "upperarm.R", "upperarm.R"), "sikuL": ("Elbow_L", "forearm.L", "forearm.L"),
        "sikuR": ("Elbow_R", "forearm.R", "forearm.R"), "pahaL": ("Leg_L", "thigh.L", None), "pahaR": ("Leg_R", "thigh.R", None), "lututL": ("Knee_L", "shin.L", None), "lututR": ("Knee_R", "shin.R", None)}
HG, DG, API = (1, .70, .44), (.55, .70, 1), (1, .42, .12)
S = {"t0": 0., "n": 1, "aktor": {}}


def genggam(nama, P, arah, sc=1., dorong=(0, -.03, -.235), t=None, putar=0):
    """Setelah bakar: benda (sumbu Z = panjangnya) dipegang tangan kanan P dan menunjuk ke `arah` dunia pada detik t."""
    bpy.context.scene.frame_set(1 if t is None else fr(t)); T.segar(); h = O[f"{T.PX[P]}_Elbow_R"]; o = O[nama]; o.parent = h; o.matrix_parent_inverse.identity(); o.location = dorong; o.scale = (sc,) * 3
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = h.matrix_world.to_quaternion().inverted() @ V(arah).to_track_quat("Z", "Y") @ Q((0, 0, 1), putar); T.segar(); return o


def amp(t): return float(AMP[min(len(AMP) - 1, max(0, int(t * 60)))])
def hal(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def pantul(x): x = min(1, max(0, x)); c = 1.25; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def di(t, a, b, r=.12): return hal((t - a) / r) * hal((b - t) / r)            # 1 di antara a..b dengan tepi halus
def der(t, s=0.): return math.sin(t * 2.3 + s) * .5 + math.sin(t * 5.1 + s * 2.7) * .3 + math.sin(t * 9.7 + s * 1.3) * .2
def campur(a, b, u):
    if u <= 1: return a.slerp(b, u)
    D = a.inverted() @ b; D = D if D.w >= 0 else -D; return b @ Q().slerp(D, u - 1)      # lewat sedikit dari pose, lalu kembali
def fr(t): return int(round((t - S["t0"]) * FPS)) + 1
def wkt(f): return S["t0"] + (f - 1) / FPS
def bingkai(): return sorted({*range(1, S["n"] + 1, 2), S["n"]})


def mulai(t0, t1, *muat, api=1., lampu=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    s = bpy.context.scene; r = s.render; r.engine = "BLENDER_EEVEE"; r.resolution_x, r.resolution_y, r.fps, r.fps_base = 1080, 1920, FPS, 1; e = s.eevee; e.taa_render_samples = 24
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"; S.update(t0=t0, n=int(round(t1 * FPS)) - int(round(t0 * FPS)), aktor={}); s.frame_start, s.frame_end = 1, S["n"]; T.malam(); T.load("set")
    muat = [("akar", "PROP_AkarCengkeram", "PROP_AkarMerayap") if m == "akar" else m for m in muat]
    for m in muat: T.load(*m) if isinstance(m, tuple) else T.load(m)
    T.set("BRG_Root", "api", api); T.set("BRG_Root", "lampu", lampu)


def nilai(root, key, kk):
    """Kunci custom property root: kk = [(t, nilai)]"""
    for t, v in kk: T.set(root, key, v, max(-30, fr(t)))


class Aktor:
    def __init__(s, P):
        s.P, s.ix = P, {"JULE": 0, "ASEP": 0, "ABEL": 1, "JURIG": 2}[P]; s.pre = T.PX.get(P); s.root = O[s.pre + "_Root" if s.pre else P + "_Root"]; s.rig = None if s.pre else O[P + "_Rig"]
        s.K, s.J, s.M, s.X, s.talk, s.run, s.shk = [], [], [], [], [], [], []; S["aktor"][P] = s; s.seed = {"JULE": .4, "ASEP": 2.1, "ABEL": 4.4, "JURIG": 6.3}[P]; s.kd = None
        if s.rig: s.rig.animation_data_create().action = None
        s.bk = [k for k, v in PETA.items() if v[s.ix]]
    def main(s, k): s.K = [(*x, .28)[:3] for x in k]; return s
    def jalur(s, k): s.J = k; return s
    def muka(s, k): s.M = k; return s
    def kunci(s, k):
        for t, d in k:
            for p, v in d.items(): T.set(s.P + "_Root", p, v, max(-30, fr(t)))
        s.kd = True; return s
    def bicara(s, *ab): s.talk += ab; return s
    def lari(s, a, b, f=2.7, w=1.): s.run.append((a, b, f, w)); return s
    def gemetar(s, a, b, d=1.2): s.shk.append((a, b, d)); return s
    def tambah(s, f): s.X.append(f); return s
    # --- pose -> {nama: quaternion}, plus lokasi panggul
    def baca(s, nama):
        if s.pre:
            import build_characters as BC
            p = {**BC.POSES, **T.POSES}[nama]; return {k: Euler(p.get(k, (0, 0, 0))).to_quaternion() for k in s.sendi()}, V((0, 0, p.get("Pelvis_z", .72)))
        a = bpy.data.actions[f"{s.P}_POSE_{nama}"]; s.rig.animation_data.action = a
        if a.slots: s.rig.animation_data.action_slot = a.slots[0]
        bpy.context.scene.frame_set(1); T.segar(); q = {b.name: b.rotation_quaternion.copy() for b in s.rig.pose.bones}; l = {b.name: b.location.copy() for b in s.rig.pose.bones}; s.rig.animation_data.action = None; return q, l
    def sendi(s): return [v[0] for v in PETA.values()]
    def tempat(s, t):
        k = s.J
        if t <= k[0][0]: return V(k[0][1]), k[0][2]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                u = (t - a[0]) / (b[0] - a[0]); u = u if len(b) > 3 else hal(u); return V(a[1]).lerp(V(b[1]), u), a[2] + (b[2] - a[2]) * u
        return V(k[-1][1]), k[-1][2]
    def bakar(s):
        ps = [(t, *s.baca(n), d) for t, n, d in s.K]; pel = O[s.pre + "_Pelvis"] if s.pre else None; ob = {k: (O[f"{s.pre}_{k}"] if s.pre else s.rig.pose.bones[k]) for k in ps[0][1]}
        for o in ob.values(): o.rotation_mode = "QUATERNION"
        rest = {} if s.pre else {b.name: b.matrix_local.to_quaternion() for b in s.rig.data.bones}; prev = {}
        for f in bingkai():
            t = wkt(f); q, l = {k: v.copy() for k, v in ps[0][1].items()}, ps[0][2]
            for p in ps[1:]:
                if t > p[0]:
                    u = pantul((t - p[0]) / p[3]); q = {k: campur(q[k], p[1][k], u) for k in q}
                    v = hal((t - p[0]) / p[3]); l = l.lerp(p[2], v) if s.pre else {k: l[k].lerp(p[2][k], v) for k in l}
            loc, rz = s.tempat(t); W = {k: V((0, 0, 0)) for k in s.bk}; dz = 0.; d = s.seed
            W["dada"] += V((1.1 * math.sin(t * 2.1 + d), .7 * der(t * .5, d), 0)); W["kepala"] += V((1.4 * der(t * .6, d + 1), 1.2 * der(t * .5, d + 2), 2.2 * der(t * .45, d + 3)))
            for b, x in (("bahuL", 1), ("bahuR", -1)): W[b] += V((1.5 * math.sin(t * 2.1 + d + x), 0, 0))
            for a, b in s.talk:
                w = di(t, a - .08, b + .1); e = amp(t); W["kepala"] += V((-5.5 * e + 2, 2.4 * math.sin(t * 6.1 + d), 3 * math.sin(t * 4.3 + d))) * w; W["dada"] += V((-2 * e, 1.2 * math.sin(t * 5 + d), 0)) * w; W["bahuR"] += V((-7 * e, 0, 0)) * w; W["sikuL"] += V((-6 * e, 0, 0)) * w
            for a, b, g in s.shk:
                w = di(t, a, b) * g
                for j, k in enumerate(("dada", "kepala", "bahuL", "bahuR", "sikuL", "sikuR")): W[k] += V((math.sin(t * 71 + j * 2), math.sin(t * 83 + j), math.sin(t * 77 + j * 3))) * w * (.4 if j == 0 else 1)
            for g in s.X:
                for k, v in g(t).items():
                    if k == "z": dz += v
                    elif k == "loc": loc = loc + V(v)
                    elif k == "rz": rz += v
                    else: W[k] += V(v)
            rl = {}; wr = 0.
            for a, b, hz, g in s.run:
                w = di(t, a, b, .16) * g; wr = max(wr, w); ph = t * hz * math.tau + d
                for sd, x in (("L", 0), ("R", math.pi)):
                    c = math.sin(ph + x); rl["paha" + sd] = (-46 * c - 8, 0, 0); rl["lutut" + sd] = (52 + 46 * math.sin(ph + x - 1.9), 0, 0); rl["bahu" + sd] = (46 * c + 6, 0, 0); rl["siku" + sd] = (-86 + 14 * c, 0, 0)
                rl["dada"] = (15, 0, 7 * math.sin(ph)); rl["kepala"] = (-9, 0, -5 * math.sin(ph)); dz += w * (.075 * abs(math.cos(ph)) - .02)
            for k in s.bk:
                n = PETA[k][s.ix]; e = Euler([R(x) for x in W[k]]).to_quaternion(); base = q[n]
                if k in rl:
                    g = Euler([R(x) for x in rl[k]]).to_quaternion(); g = g if s.pre else rest[n].inverted() @ g @ rest[n]; base = base.slerp(g, wr)
                q[n] = e @ base if s.pre else rest[n].inverted() @ e @ rest[n] @ base
            for k, o in ob.items():
                x = q[k]
                if k in prev and prev[k].dot(x) < 0: x = -x
                prev[k] = x.copy(); o.rotation_quaternion = x; o.keyframe_insert("rotation_quaternion", frame=f)
            if s.pre: pel.location.z = l.z; pel.keyframe_insert("location", index=2, frame=f)
            else:
                b = ob["pelvis" if s.P == "ABEL" else "dasar"]; b.location = l[b.name]; b.keyframe_insert("location", frame=f)
            s.root.location, s.root.rotation_euler.z = loc + V((0, 0, dz)), R(rz); s.root.keyframe_insert("location", frame=f); s.root.keyframe_insert("rotation_euler", index=2, frame=f)
            if s.P == "ABEL" and s.talk:
                w = max(di(t, a - .05, b + .06, .06) for a, b in s.talk); T.set("ABEL_Root", "mouth_open", max(s.diam if hasattr(s, "diam") else 0, w * (.12 + .85 * amp(t))), f)
            if s.P == "ABEL" and not getattr(s, "melek", 0): T.set("ABEL_Root", "blink", max(getattr(s, "bl", 0), 1. if (t + 1.1) % 2.9 < .11 else 0), f)
        if s.pre: s.wajah()
        if s.P == "ABEL":
            tangan = any(n != "Lari" for _, n, _ in s.K)
            for o in O:
                if o.name.startswith("ABEL_") and o.parent == O["GEHU_Root"]: o.hide_render = o.hide_viewport = tangan
    def wajah(s):
        M = s.M or [(S["t0"], "neutral")]; ob = [o for o in O if o.get("chr") == s.pre and "expr" in o]; mz = {o["expr"]: o.location.z for o in ob if "Mouth" in o.name and "Puff" not in o.name and "Line" not in o.name}
        for i, (t, x) in enumerate(M):
            for o in ob:
                o.hide_render = o.hide_viewport = o["expr"] != x; o.keyframe_insert("hide_render", frame=1 if i == 0 else fr(t)); o.keyframe_insert("hide_viewport", frame=1 if i == 0 else fr(t))
        pakai = {x for _, x in M}
        for o in ob:
            if o["expr"] not in pakai: continue
            z0, l0 = o.scale.z, o.location.z; mt = any(k in o.name for k in ("Mouth_K", "Mouth_Marah", "Teeth", "Tongue")) and "Kosong" not in o.name; ey = "_Eye_" in o.name or "EyeWhite" in o.name or "Pupil" in o.name
            for f in bingkai():
                t = wkt(f)
                if mt and s.talk:
                    w = max(di(t, a - .05, b + .06, .06) for a, b in s.talk); m = (1 - w) * getattr(s, "diam", .3) + w * (.22 + 1.05 * amp(t)); o.scale.z = z0 * m; o.location.z = mz[o["expr"]] + (l0 - mz[o["expr"]]) * m; o.keyframe_insert("scale", index=2, frame=f); o.keyframe_insert("location", index=2, frame=f)
                elif ey: o.scale.z = z0 * (.08 if (t + s.seed) % 2.6 < .1 else 1); o.keyframe_insert("scale", index=2, frame=f)


def bakar():
    for a in S["aktor"].values(): a.bakar()


def mata(P, t):
    """Titik mata tokoh di dunia pada detik t (setelah bakar)."""
    bpy.context.scene.frame_set(min(S["n"], max(1, fr(t))))
    if P in T.PX: return O[T.PX[P] + "_Head"].matrix_world @ V((0, -.15, .23))
    r = O[P + "_Rig"]; return r.matrix_world @ r.pose.bones["head"].matrix @ r.data.bones["head"].matrix_local.inverted() @ (V((-.015, -.15, 1.53)) if P == "ABEL" else V((0, -.22, 2.80)))


def depan(P, t, jarak, sudut=0., dz=0.):
    """Posisi kamera di depan wajah tokoh; sudut + = ke kiri tokoh (kanan layar), dz terhadap mata."""
    m = mata(P, t); a = S["aktor"][P].tempat(t)[1] + sudut; return m + V((jarak * math.sin(R(a)), -jarak * math.cos(R(a)), dz))


def kamera(kk, goyang=.004, guncang=(), fokus=None, f=4., roll=0.):
    """kk = [(t, lokasi, target, (u, v), lensa)]; dirangkai halus lalu dibakar dengan aim_at_screen."""
    s = bpy.context.scene; c = bpy.data.cameras.new("CAM"); o = O.new("CAM", c); s.collection.objects.link(o); s.camera = o; o.rotation_mode = "QUATERNION"; c.clip_start = .02; c.clip_end = 300
    kk = [(t, V(l), V(g), uv, L) for t, l, g, uv, L in kk]
    for fm in bingkai():
        t = wkt(fm); a = b = kk[0]; u = 0
        for a_, b_ in zip(kk, kk[1:]):
            if t >= a_[0]: a, b, u = a_, b_, hal((t - a_[0]) / max(.01, b_[0] - a_[0]))
        gu = sum(g * math.exp(-(t - x) * 7) for x, g in guncang if t >= x); n = V((der(t * 1.1, 1), der(t, 2), der(t * .9, 3))) * goyang + V((math.sin(t * 61), 0, math.sin(t * 73))) * gu
        o.location = a[1].lerp(b[1], u) + n; c.lens = a[4] + (b[4] - a[4]) * u; cc.aim_at_screen(o, a[2].lerp(b[2], u) + n * .5, a[3][0] + (b[3][0] - a[3][0]) * u, a[3][1] + (b[3][1] - a[3][1]) * u, roll_deg=roll)
        o.keyframe_insert("location", frame=fm); o.keyframe_insert("rotation_quaternion", frame=fm); c.keyframe_insert("lens", frame=fm)
    if fokus: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = (kk[-1][1] - V(fokus)).length
    return o


def cahaya(loc, tgt, e, c, sz=1.2, kedip=0., kk=None):
    l = bpy.data.lights.new("KEY", "AREA"); l.energy, l.color, l.size = e, c, sz; o = O.new("KEY", l); o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); o.visible_glossy = False
    if kedip or kk:
        for f in bingkai():
            t = wkt(f); k = 1.
            if kk:
                k = kk[0][1]
                for a, b in zip(kk, kk[1:]):
                    if t >= a[0]: k = a[1] + (b[1] - a[1]) * hal((t - a[0]) / max(.01, b[0] - a[0]))
            l.energy = e * k * (1 + kedip * der(t * 3, 5)); l.keyframe_insert("energy", frame=f)
    return o


def ledak(i, t, pos, akhir=.85, lama=1.7):
    """Kembang api ke-i meledak di detik t pada posisi pos."""
    T.taruh(f"LEDAK{i}_Root", pos); nilai(f"LEDAK{i}_Root", "fase", [(t - .02, 0), (t, .02), (t + .25, .30), (t + .7, .5), (t + lama, akhir)])


def hemat():
    """Buang beban yang tidak terlihat: lampu mati selama shot tidak ikut dihitung bayangannya."""
    s = bpy.context.scene; L = [o for o in O if o.type == "LIGHT"]; mx = {o.name: 0. for o in L}
    for f in {1, *range(1, S["n"] + 1, 12), S["n"]}:
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in L: mx[o.name] = max(mx[o.name], o.evaluated_get(dg).data.energy)
    for o in L:
        if mx[o.name] < .05: o.hide_render = True
        elif o.data.type == "POINT" and mx[o.name] < 8 or o.name.startswith(("BRG_Obor", "BRG_CahayaHias", "BRG_CahayaBulan", "Ledak")): o.data.use_shadow = False      # tanpa ini memori bayangan penuh dan render 2x lebih lama
    s.eevee.shadow_resolution_scale, s.eevee.shadow_pool_size, s.eevee.taa_render_samples = .5, "1024", 16
    s.frame_set(1)
