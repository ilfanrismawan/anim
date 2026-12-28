"""Animasi per shot. Semua gerak berupa lapisan OFFSET di atas pose dari shots.py, dijumlahkan, lalu di-bake tiap 2 frame.
t = detik sejak awal shot; w(x) mengubah detik VO menjadi t."""
import json, math, random
from mathutils import Vector as V, Matrix, Euler
from gt_api import *  # noqa
import compose_camera as cc
KATA_ = json.loads((ROOT/"postproduction"/"kata_whisper.json").read_text(encoding="utf-8"))["kata"]
T, Z = {}, {}   # jalur, keadaan shot
pi2 = 2*math.pi; sin = math.sin
def w(x): return x-Z["awal"]
def halus(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def lenting(x): x = min(1, max(0, x)); c = 1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def ramp(*ks, e=halus):
    """ks = (t, nilai) berurutan; nilai angka atau (x, y, z)."""
    ks = [(t, V(v) if isinstance(v, (tuple, V)) else V((v, v, v))) for t, v in ks]
    def f(t):
        if t <= ks[0][0]: return ks[0][1]
        for (a, x), (b, y) in zip(ks, ks[1:]):
            if t < b: return x.lerp(y, e((t-a)/max(1e-6, b-a))) if e is halus else x+(y-x)*e((t-a)/max(1e-6, b-a))
        return ks[-1][1]
    return f
def add(o, path, fn): T.setdefault((o.name if not isinstance(o, str) else o, path), []).append(fn)
def G(P, piv, *ks, e=halus): f = ramp(*ks, e=e); add(f"{P}_{piv}", "rotation_euler", lambda t: f(t)*R(1))
def GF(P, piv, fn): add(f"{P}_{piv}", "rotation_euler", lambda t: V(fn(t))*R(1))
def L(o, *ks, e=halus): add(o, "location", ramp(*ks, e=e))
def LF(o, fn): add(o, "location", lambda t: V(fn(t)))
def SK(o, *ks, e=halus): add(o, "scale", ramp(*ks, e=e))
def SKF(o, fn): add(o, "scale", lambda t: V(fn(t)))
def K(root, k, fn): add(root, f'["{k}"]', fn)
def MK(P, *ks):
    for o in bpy.data.objects:
        if o.get("chr") == P and "expr" in o: o.animation_data_clear()
    for i, (t, e) in enumerate(ks): muka(P, e, f=1 if i == 0 else round(t*60)+1)
def hidup(P, fase=0., napas=1.3, kedip=True):
    if f"{P}_HeadMesh" not in bpy.data.objects or O(f"{P}_HeadMesh").hide_render: return
    GF(P, "Spine", lambda t: (napas*sin(pi2*(t/2.6+fase)), 0, 0)); GF(P, "Head", lambda t: (-.8*napas*sin(pi2*(t/2.6+fase)-.5), 0, .8*sin(pi2*(t/3.7+fase))))
    if not kedip: return
    rnd = random.Random(P+Z["id"]); t0 = rnd.uniform(.35, 1.1); ks = []
    while t0 < Z["n"]/60-.2: ks.append(t0); t0 += rnd.uniform(1.6, 2.6)
    f = lambda t: (0, 0, -.88*max([0]+[1-abs(t-k)/.075 for k in ks if abs(t-k) < .075]))
    for s in "LR":
        for x in ("Eye", "Eye_senyum", "Eye_Marah"):
            if f"{P}_{x}_{s}" in bpy.data.objects: SKF(f"{P}_{x}_{s}", f)
def bicara(P, a, b, kuat=1.):
    ws = [(w(k["mulai"]), w(k["selesai"])) for k in KATA_ if a-.02 <= k["mulai"] < b]
    def buka(t):
        for x, y in ws:
            if x <= t <= y: n = max(1, round((y-x)/.17)); return abs(sin(math.pi*n*(t-x)/max(.05, y-x)))
        return 0.
    for o in bpy.data.objects:
        if o.name.startswith(f"{P}_Mouth"): SKF(o, lambda t, q=.3 if "Kaget" in o.name else 1.5*kuat: (-.12*buka(t), 0, q*buka(t)))
    GF(P, "Head", lambda t: (2.6*kuat*sum(max(0, 1-abs(t-x-.09)/.13) for x, _ in ws), 0, 0))
def getar(o, a, b, kuat, hz=17, path="location"):
    add(o, path, lambda t: V((kuat*sin(pi2*hz*t), kuat*.6*sin(pi2*hz*.83*t+1), kuat*.5*sin(pi2*hz*1.21*t+2)))*(max(0, 1-(t-a)/(b-a)) if a <= t <= b else 0))
def jalan(P, sampai, hz=1.9, amp=24, mulai=0.):
    k = lambda t: 1-halus((t-sampai+.25)/.25) if t > sampai-.25 else 1.
    for s, f in (("L", 0), ("R", math.pi)):
        GF(P, f"Leg_{s}", lambda t, f=f: (amp*sin(pi2*hz/2*t+f)*k(t), 0, 0)); GF(P, f"Knee_{s}", lambda t, f=f: (amp*1.3*max(0, sin(pi2*hz/2*t+f+1.9))*k(t), 0, 0))
    LF(f"{P}_Pelvis", lambda t: (0, 0, .018*abs(sin(pi2*hz/2*t))*k(t))); GF(P, "Spine", lambda t: (0, 0, 4*sin(pi2*hz/2*t)*k(t)))
def ik(P, s, tujuan):
    """Offset bahu & siku supaya pusat tangan sampai ke titik dunia `tujuan`."""
    bpy.context.view_layer.update(); S, E, H = O(f"{P}_Shoulder_{s}"), O(f"{P}_Elbow_{s}"), O(f"{P}_Hand_{s}"); h = E.matrix_world.inverted() @ (sum((H.matrix_world @ V(c) for c in H.bound_box), V())/8)
    A = S.parent.matrix_world @ S.matrix_parent_inverse; B = E.matrix_parent_inverse; m = lambda o, r: Matrix.LocRotScale(o.location, Euler(r), o.scale); bs, be = V(S.rotation_euler), V(E.rotation_euler); q = 1 if s == "L" else -1
    def err(p): return ((A @ m(S, (p[0], bs.y, p[1])) @ B @ m(E, (p[2], be.y, p[3])) @ h)-V(tujuan)).length+.004*((p[0]-bs.x)**2+(p[1]-bs.z)**2+(p[2]-be.x)**2+(p[3]-be.z)**2)**.5
    lo, hi = [R(x) for x in (-170, -75, -145, -80)], [R(x) for x in (60, 75, 0, 80)]; rnd = random.Random(1); best = None
    for c in range(14):
        p = [bs.x, bs.z, be.x, be.z] if c == 0 else [rnd.uniform(a, b) for a, b in zip(lo, hi)]; e = err(p); st = .6
        while st > .004:
            maju = False
            for i in range(4):
                for d in (st, -st):
                    n = list(p); n[i] = min(hi[i], max(lo[i], n[i]+d)); x = err(n)
                    if x < e-1e-6: p, e, maju = n, x, True
            if not maju: st *= .5
        if best is None or e < best[0]: best = (e, p)
    p = best[1]; g = 180/math.pi; return (g*(p[0]-bs.x), 0, g*(p[1]-bs.z)), (g*(p[2]-be.x), 0, g*(p[3]-be.z)), best[0]
def tangan(P, s, *ks, e=halus):
    """ks = (t, titik dunia | None=pose dasar)"""
    a, b = [], []
    for t, q in ks:
        x, y, er = ((0, 0, 0), (0, 0, 0), 0) if q is None else ik(P, s, q); a.append((t, x)); b.append((t, y))
        if er > .10: print(f"  IK {Z['id']} {P}_{s} meleset {er:.2f}")
    G(P, f"Shoulder_{s}", *a, e=e); G(P, f"Elbow_{s}", *b, e=e)
def tempel(anak, induk): bpy.context.view_layer.update(); o, p = O(anak), O(induk); m = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = m
def kamera(maju=None, geser=None, tgt=None, goyang=0.):
    """maju: fraksi jarak ke target (0 = posisi uji). geser/tgt: offset (x,y,z). Target selalu dijaga di titik layar yang sama."""
    Z["kam"] = (maju or ramp((0, 0)), geser or ramp((0, (0, 0, 0))), tgt or ramp((0, (0, 0, 0))), goyang)
def bake(sid, tgt, uv):
    n = Z["n"]; fr = sorted({*range(1, n+1, 2), n})
    for (nm, path), fs in T.items():
        o = O(nm); pr = path.startswith("["); base = None if pr else V(getattr(o, path))
        for f in fr:
            t = (f-1)/60; s = V((0, 0, 0))
            for q in fs: r = q(t); s = s+(V((r, r, r)) if isinstance(r, float) else r)
            if pr: o[path[2:-2]] = s.x
            else: setattr(o, path, V((base.x*(1+s.x), base.y*(1+s.y), base.z*(1+s.z))) if path == "scale" else base+s)
            o.keyframe_insert(path, frame=f)
    if "kam" in Z:
        c = bpy.context.scene.camera; m, g, q, gy = Z["kam"]; b = V(c.location); tgt = V(tgt)
        for f in fr:
            t = (f-1)/60; tt = tgt+q(t); c.location = b+g(t)+(tt-b-g(t))*m(t).x+V((sin(23*t), sin(19*t+1), sin(29*t+2)))*gy; cc.aim_at_screen(c, tt, *uv); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
            if c.data.dof.use_dof: c.data.dof.focus_distance = (tt-c.location).length; c.data.dof.keyframe_insert("focus_distance", frame=f)
def tanah(T0=1.16, awal=0.):
    for i in range(14):
        rnd = random.Random(i); vx, vy, vz = rnd.uniform(.5, 1.3), rnd.uniform(-.2, .3), rnd.uniform(.2, 1.1)
        def f(t, vx=vx, vy=vy, vz=vz):
            u = t-awal
            if u < -.14: return (0, 0, -3)
            u = (u+.14) % T0-.14; return (vx*u, vy*u, max(-1.9, vz*u-3.4*u*u))
        LF(f"SHT_Tanah{i}", f)
def gali(P, T0=1.16):
    c = lambda t: (1-math.cos(pi2*t/T0))/2
    GF(P, "Spine", lambda t: (20*c(t), 0, 12*c(t))); GF(P, "Shoulder_L", lambda t: (26*c(t), 0, 0)); GF(P, "Shoulder_R", lambda t: (24*c(t), 0, 0)); GF(P, "Head", lambda t: (-8*c(t), 0, 0)); LF(f"{P}_Pelvis", lambda t: (0, 0, -.05*c(t)))
def A01(): gali("BAPAK"); tanah(); hidup("ANAKG"); G("ANAKG", "Head", (0, (10, 0, -16)), (1.6, (10, 0, -16)), (2.2, (0, 0, 0))); G("ANAKG", "Shoulder_R", (0, (55, 0, 0)), (2.1, (55, 0, 0)), (2.6, (0, 0, 0)), e=lenting); hidup("BAPAK", .3); kamera(ramp((0, 0), (3.4, .05)))
def A02(): hidup("ANAKG"); bicara("ANAKG", 3.46, 5.6); G("ANAKG", "Head", (0, (0, 0, -8)), (.5, (0, 0, 0)), (1.0, (0, 9, 4)), (2.3, (0, 11, 4))); G("ANAKG", "Shoulder_R", (0, (30, 0, 0)), (.35, (0, 0, 0)), (1.2, (0, 0, 0)), (1.35, (-7, 0, 0)), (1.55, (0, 0, 0)), e=lenting); kamera(ramp((0, 0), (2.4, .10)))
def A03():
    a = w(6.90); MK("BAPAK", (0, "neutral"), (a-.04, "marah")); hidup("BAPAK"); bicara("BAPAK", 6.8, 7.4); G("BAPAK", "Head", (0, (0, 0, -34)), (.35, (0, 0, -34)), (.75, (0, 0, 0)), (a-.05, (-5, 0, 0)), (a+.12, (8, 0, 0)), (1.7, (3, 0, 0))); G("BAPAK", "Spine", (0, (0, 0, 0)), (a-.08, (-5, 0, 0)), (a+.12, (10, 0, 4)), (1.7, (6, 0, 2)))
    G("BAPAK", "Shoulder_L", (0, (0, 0, 0)), (a-.1, (10, 0, 0)), (a+.12, (-34, 0, 0)), (1.7, (-26, 0, 0))); kamera(ramp((0, 0), (a, 0), (a+.12, .07), (1.7, .08)))
def A04(): kamera(ramp((0, 0), (1.9, .06))); L("KARPET_Root", (0, (0, 0, 0)), (w(7.98), (0, 0, 0)), (w(8.08), (0, 0, .022)), (w(8.18), (0, 0, 0)))
def A05():
    f = lambda t: 38*max(0, sin(pi2*2.6*t))*(1-halus((t-1.3)/.2)); GF("BAPAK", "Shoulder_L", lambda t: (0, 0, f(t))); GF("BAPAK", "Shoulder_R", lambda t: (0, 0, -f(t))); hidup("BAPAK"); G("BAPAK", "Head", (0, (24, 0, 0)), (1.2, (24, 0, 0)), (1.7, (0, 0, 0))); G("BAPAK", "Spine", (1.2, (0, 0, 0)), (1.8, (-7, 0, 0))); kamera(ramp((0, .06), (2.6, -.05)))
def A06(): hidup("BAPAK"); a = w(13.54)+.14; G("BAPAK", "Head", (0, (14, 0, 0)), (.7, (14, 0, 0)), (1.2, (0, 0, 0)), (a+.1, (0, 0, 0)), (a+.25, (-7, 0, 0)), (2.3, (-4, 6, 0))); SK("LK_Poster", (a, .30), (a+.18, 0), e=lenting); kamera(ramp((0, 0), (2.4, .05)))
def A07(): hidup("POLISI"); hidup("BAPAK", .4, kedip=False); bicara("POLISI", 14.46, 17.1); G("POLISI", "Head", (0, (0, 0, 8)), (.6, (0, 0, -8)), (1.6, (6, 0, -10)), (2.6, (12, 0, -10))); G("POLISI", "Elbow_R", (0, (30, 0, 0)), (.5, (0, 0, 0)), (1.1, (-14, 0, 0)), (1.5, (0, 0, 0)), (2.1, (-12, 0, 0)), (2.7, (8, 0, 0))); kamera(ramp((0, 0), (2.8, .08)))
def A08(): hidup("LOAK"); G("LOAK", "Head", (0, (0, 0, -10)), (.7, (0, 0, -6)), (1.1, (0, 0, 34)), (1.9, (0, 4, 30))); G("LOAK", "Shoulder_L", (0, (0, 0, 0)), (.7, (0, 0, 0)), (1.15, (-34, 0, 42)), (1.9, (-34, 0, 46)), e=lenting); G("LOAK", "Elbow_L", (.7, (0, 0, 0)), (1.15, (48, 0, 14))); kamera(None, ramp((0, (-.10, 0, 0)), (1.9, (.14, 0, 0))))
def A09(): a = w(19.62); add("LK_DasterKoral", "rotation_euler", lambda t: V((0, .10*sin(pi2*1.5*(t-a))*math.exp(-1.6*(t-a)) if t > a else 0, 0))); hidup("LOAK"); kamera(ramp((0, 0), (1.2, .05)))
def A10():
    hidup("BAPAK", napas=.6); MK("BAPAK", (0, "kaget")); kamera(ramp((0, -.75), (.25, 0), (2.2, .03)), goyang=.0); getar("BAPAK_Root", .2, 1.5, .010); G("BAPAK", "Spine", (0, (10, 0, 0)), (.16, (-4, 0, 0)), (.5, (0, 0, 0))); G("BAPAK", "Head", (0, (12, 0, 0)), (.18, (-6, 0, 0)), (.5, (0, 0, 0)), (1.3, (0, 0, 0)), (1.6, (0, 0, -12)), (1.9, (0, 0, 10)), (2.2, (0, 0, 0)))
    for s in "LR": SK(f"BAPAK_EyeWhite_Kaget_{s}", (0, -.35), (.22, .10), (.6, 0), e=lenting)
    bicara("BAPAK", 20.44, 22.2)
def A11(): hidup("BAPAK", napas=2.2); G("BAPAK", "Head", (0, (-12, 0, 0)), (.6, (0, 0, 0)), (.95, (2, 0, 0)), (1.4, (-4, 0, 34))); G("BAPAK", "Spine", (0, (-4, 0, 0)), (.7, (7, 0, 0))); SKF("MJA_Api", lambda t: (.08*sin(31*t), .08*sin(27*t), .16*sin(23*t)+.08*sin(41*t))); kamera(ramp((0, 0), (1.7, .05)))
def A12(): hidup("PACAR"); hidup("BAPAK", .5, kedip=False); G("PACAR", "Head", (0, (0, 0, 6)), (.5, (0, -8, 0)), (1.1, (5, 9, -4)), (1.9, (0, 7, 0))); G("PACAR", "Spine", (0, (0, 0, -5)), (.8, (0, 0, 5)), (1.8, (0, 0, -4))); G("PACAR", "Elbow_L", (.3, (0, 0, 0)), (.9, (-14, 0, 0)), (1.6, (0, 0, 0))); kamera(ramp((0, 0), (1.9, .06)))
def A13():
    hidup("BAPAK"); hidup("PACAR", .5)
    for s in "LR": G("BAPAK", f"Shoulder_{s}", (0, (12, 0, 0)), (.6, (0, 0, 0)), (1.55, (0, 0, 0)), (1.85, (16, 0, 0)))
    L("BUKET_Root", (0, (-.03, .09, -.04)), (.6, (0, 0, 0)), (1.55, (0, 0, 0)), (1.85, (-.05, .11, -.05))); G("PACAR", "Shoulder_R", (0, (40, 0, 0)), (.7, (40, 0, 0)), (1.2, (0, 0, 0)), (1.7, (0, 0, 0)), (1.95, (-6, 0, 0))); G("PACAR", "Shoulder_L", (0, (40, 0, 0)), (.8, (40, 0, 0)), (1.3, (0, 0, 0))); G("BAPAK", "Head", (0, (0, 0, 0)), (1.6, (0, 0, 0)), (1.95, (3, 0, -26)), (2.5, (3, 0, -26))); kamera(ramp((0, 0), (2.5, .05)))
def A14():
    hidup("BAPAK", kedip=False); G("BAPAK", "Head", (0, (-18, 0, -28)), (.25, (-18, 0, -28)), (.95, (0, 0, 6)))
    for s in "LR": L(f"BAPAK_Eye_senyum_{s}", (0, (0, 0, 0)), (.1, (0, 0, 0)), (.3, (.014, 0, -.014)))
    kamera(ramp((0, 0), (1.2, .06)))
def A15(): hidup("BAPAK"); hidup("PACAR", .4); a = w(30.66); G("BAPAK", "Head", (0, (0, 0, 0)), (a, (0, 0, 0)), (a+.25, (14, 0, 12))); G("PACAR", "Head", (0, (0, 0, 0)), (a, (0, 0, 0)), (a+.25, (10, 0, -12))); G("PACAR", "Shoulder_R", (a, (0, 0, 0)), (a+.22, (-120, 0, -12)), e=lenting); GF("PACAR", "Elbow_R", lambda t: (-30*halus((t-a)/.2), 0, 22*sin(pi2*3*t)*halus((t-a)/.2))); getar("CAM", w(30.36), w(30.85), .012)
def A16():
    MK("BAPAK", (0, "neutral")); hidup("BAPAK", kedip=False); e = O("BAPAK_Head").matrix_world
    for s, x in (("L", .085), ("R", -.085)): q = e @ V((x, -.27, .235)); tangan("BAPAK", s, (0, q), (1.55, q), (1.95, e @ V((x*2.6, -.30, .02))))
    GF("BAPAK", "Head", lambda t: (6*max(0, sin(pi2*1.7*t))*(t < 1.5), 0, 0)); G("BAPAK", "Head", (1.5, (0, 0, 0)), (2.0, (0, 0, 24))); kamera(ramp((0, 0), (2.2, .06)))
def A17(): f = lambda t: .5+.42*sin(pi2*t/.69); K("RUMAH_Root", "malam", lambda t: float(f(t))); kamera(ramp((0, .06), (2.1, 0)), None, ramp((0, (0, 0, .16)), (2.0, (0, 0, 0))))
def A18():
    a = w(37.56); add("LEMARI_Root", "rotation_euler", lambda t: V((0, .010*sin(pi2*9*t), 0)) if .95 < t < 1.2 or 1.55 < t < 1.75 else V((0, 0, 0))); hidup("PACAR"); G("PACAR", "Head", (a, (12, 0, 0)), (a+.35, (-4, 8, 0)), e=lenting); G("PACAR", "Shoulder_R", (a+.2, (0, 0, 0)), (a+.45, (-104, 0, -14))); GF("PACAR", "Elbow_R", lambda t: (-38*halus((t-a-.2)/.25), 0, 24*sin(pi2*3*t)*halus((t-a-.25)/.2))); kamera(ramp((0, -.13), (a, 0)))
def A19(): jalan("BAPAK", .95, amp=14); L("BAPAK_Root", (0, (-.55, .04, 0)), (.9, (0, 0, 0)), e=lambda x: min(1, max(0, x))); add("BAPAK_Root", "rotation_euler", ramp((0, (0, 0, R(52))), (.75, (0, 0, R(52))), (1.15, (0, 0, 0)))); hidup("BAPAK"); G("BAPAK", "Spine", (.9, (0, 0, 0)), (1.4, (12, 0, 0))); G("BAPAK", "Head", (0, (-10, 0, 0)), (1.3, (4, 0, 14)), (2.0, (4, 6, 22))); kamera(ramp((0, 0), (2.1, .04)))
def A20(): hidup("BAPAK"); bicara("BAPAK", 40.72, 42.6); G("BAPAK", "Head", (0, (0, 0, -6)), (.5, (0, 0, 0)), (1.1, (0, -8, 0)), (2.0, (-4, -10, 0))); G("BAPAK", "Spine", (0, (0, 0, 0)), (1.2, (5, 0, 0))); kamera(ramp((0, 0), (2.1, .08)))
def A21(): hidup("DOKTER"); hidup("BAPAK", .4, kedip=False); bicara("DOKTER", 43.86, 45.0); G("DOKTER", "Head", (0, (20, 0, 0)), (.75, (20, 0, 0)), (1.05, (0, 0, -8)), (1.6, (0, 0, -8)), (1.85, (6, 0, -14)), (2.2, (8, 0, -4))); kamera(ramp((0, 0), (2.2, .07)))
def A22(): hidup("BAPAK"); hidup("DOKTER", .4); bicara("DOKTER", 45.06, 46.3); a = w(46.10); G("BAPAK", "Spine", (0, (0, 0, 0)), (a-.15, (12, 0, 0)), (a+.12, (-10, 0, 0)), (1.8, (-7, 0, 0))); G("DOKTER", "Head", (0, (0, 0, 0)), (a, (6, 0, 0)), (a+.5, (22, 0, 0))); G("BAPAK", "Shoulder_L", (a-.05, (0, 0, 0)), (a+.2, (-30, 0, 34))); G("BAPAK", "Elbow_L", (a-.05, (0, 0, 0)), (a+.2, (-90, 0, 0))); arwah_gerak(w(46.40)); import arwah; arwah.tampil_mulai(SH.KEL[0], round(w(45.92)*60)+1); arwah.tampil_mulai(SH.KEL[1], round(w(46.40)*60)+1); kamera(None, None, ramp((a, (0, 0, 0)), (1.84, (0, 0, .10))))
def arwah_gerak(a):
    """a = detik arwah mulai keluar dari badan (negatif = sudah melayang). Keluar 0,5 dtk, lalu naik pelan dan melambai."""
    e = lambda t: halus((t-a)/.55); naik = lambda t: max(0, t-a-.4)*.050
    for P, dz, f, k in (("ARWAHIBU", -.95, 0, .035), ("ARWAHBAYI", -.85, 1.7, .045)):
        LF(f"{P}_Root", lambda t, dz=dz, f=f, k=k: (k*.8*sin(pi2*.32*t+f), 0, dz*(1-e(t))+naik(t)+k*sin(pi2*.55*t+f))); SKF(f"{P}_Root", lambda t: (-.75*(1-e(t)),)*3); add(f"{P}_Root", "rotation_euler", lambda t, f=f: V((0, .07*sin(pi2*.4*t+f), .10*sin(pi2*.28*t+f))))
    G("ARWAHIBU", "Shoulder_R", (a+.30, (0, 0, 0)), (a+.62, (-118, 0, -16)), e=lenting); GF("ARWAHIBU", "Elbow_R", lambda t: (-34*halus((t-a-.3)/.3), 0, 24*sin(pi2*1.5*t)*halus((t-a-.4)/.3))); G("ARWAHIBU", "Shoulder_L", (a+.2, (0, 0, 0)), (a+.7, (-14, 0, 16)))
    G("ARWAHIBU", "Head", (a+.9, (0, 0, 0)), (a+1.5, (6, 8, -16)), (a+2.3, (6, 8, -16)), (a+2.9, (2, -5, 4)))
def A23(): arwah_gerak(w(46.40)); kamera(ramp((0, 0), (3.4, .05)), None, ramp((0, (0, 0, -.42)), (.5, (0, 0, -.34)), (2.4, (0, 0, .02)), (3.4, (0, 0, .08))))
def A24(): MK("BAPAK", (0, "kaget"), (1.15, "neutral"), (1.55, "senyum")); hidup("BAPAK"); G("BAPAK", "Head", (0, (-16, 0, 0)), (.9, (-18, 0, 0)), (1.35, (0, 0, 0)), (2.4, (3, 0, 0))); kamera(ramp((0, 0), (1.0, .02), (2.45, .16))); b = bpy.context.scene.world.node_tree.nodes["Background"].inputs[1]; [(setattr(b, "default_value", v), b.keyframe_insert("default_value", frame=f)) for f, v in ((1, 1.), (96, 1.), (99, .35), (103, 1.), (108, .5), (113, 1.))]
def pompa():
    o = O("NAPAS_Root"); o.animation_data_clear(); o["reveal"] = 0.
    K("NAPAS_Root", "pompa", lambda t: float(.55+.42*sin(pi2*t/1.35)))
def A25(): pompa(); GF("KAKEK", "Spine", lambda t: (2.2*sin(pi2*t/1.35), 0, 0)); hidup("BAPAK"); a = w(54.64); G("KAKEK", "Shoulder_R", (0, (0, 0, 0)), (.7, (0, 0, 0)), (1.2, (-62, 0, 0)), (2.3, (-58, 0, 0)), (2.7, (-20, 0, 0))); GF("KAKEK", "Elbow_R", lambda t: (0, 0, 9*sin(pi2*5*t)*(1 if .9 < t < 2.4 else 0))); G("BAPAK", "Head", (0, (0, 0, 0)), (a-.2, (0, 0, -12)), (a+.6, (8, 0, -14))); kamera(ramp((0, 0), (2.8, .06)))
def A26(): pompa(); hidup("BAPAK"); G("BAPAK", "Head", (0, (0, 0, -14)), (.25, (0, 0, 12)), (.5, (0, 0, -12)), (.72, (0, 0, 6)), (.95, (8, 0, 2)), (1.25, (10, 0, 2))); kamera(ramp((0, 0), (1.25, .05)))
def A27():
    for o in ("HP_Root", "SHT_Jari0", "SHT_Jari1", "SHT_Jari2", "SHT_Jari3"):
        for a in (.0, .55): getar(o, a, a+.35, .005, 24)
        LF(o, lambda t: (.004*sin(pi2*.6*t), 0, .004*sin(pi2*.45*t)))
    L("SHT_Jari0", (1.0, (0, 0, 0)), (1.12, (-.030, -.012, .02)), (1.25, (0, 0, 0))); kamera(ramp((0, 0), (1.6, .10)))
def A28():
    for r, kv in (("NAPAS_Root", dict(reveal=1, pompa=0)), ("HP_Root", dict(cas=1))): O(r).animation_data_clear(); kontrol(r, **kv)   # reveal lewat potongan: sudah terbuka sejak frame 1
    getar("HP_Root", 0, .25, .004, 20); a = .35; G("KAKEK", "Leg_L", (a, (0, 0, 0)), (a+.22, (0, 0, 9)), e=lenting); G("KAKEK", "Leg_R", (a+.05, (0, 0, 0)), (a+.27, (0, 0, -8)), e=lenting); kamera(ramp((0, 0), (.9, .04)))
def A29():
    hidup("BAPAK", kedip=False); L("TOPLES_Root", (0, (0, .02, .20)), (.42, (0, 0, 0)), (.5, (0, 0, .012)), (.58, (0, 0, 0))); b = O("TOPLES_Root").matrix_world.translation
    for s, x in (("L", .165), ("R", -.165)): q = V((b.x+x, b.y+.01, b.z+.21)); tangan("BAPAK", s, (0, q+V((0, .02, .20))), (.42, q), (.75, q), (1.15, q+V((x*1.2, .12, .10))))
    G("BAPAK", "Shoulder_R", (1.2, (0, 0, 0)), (1.35, (-7, 0, 0)), (1.45, (3, 0, 0)), (1.6, (-7, 0, 0)), (1.7, (3, 0, 0)), (1.85, (0, 0, 0))); kamera(ramp((0, 0), (2.0, .06)))
def A30():
    MK("TAMU", (0, "senyum"), (.55, "neutral"), (1.6, "ketawa")); hidup("TAMU", kedip=False); m = O("TAMU_Head").matrix_world @ V((-.02, -.27, .06)); q = O("TAMU_Head").matrix_world @ V((-.10, -.34, -.22)); mt = SH.angkat("SHT_Cangkir", ("SGH_Cangkir2", "SGH_Bibir2", "SGH_Kuping2", "SGH_Kopi2"), (.02, -.30, .82), m+V((0, -.05, .0)), (0, 0, 0)); SH.hide("SGH_Tatak2")
    tangan("TAMU", "R", (0, q), (.35, q), (.75, m+V((-.05, -.02, -.03))), (1.25, m+V((-.05, -.02, -.03))), (1.65, q)); d = q-m+V((.05, .02, .03)); L("SHT_Cangkir", (0, d), (.35, d), (.75, (0, 0, 0)), (1.25, (0, 0, 0)), (1.65, d)); add("SHT_Cangkir", "rotation_euler", ramp((.65, (0, 0, 0)), (.85, (R(24), 0, 0)), (1.2, (R(24), 0, 0)), (1.5, (0, 0, 0)))); G("TAMU", "Head", (0, (0, 0, -10)), (.7, (0, 0, 0)), (.9, (-10, 0, 0)), (1.3, (-10, 0, 0)), (1.7, (4, 0, 0)), (2.1, (-8, 6, 0)), (3.4, (-4, -6, 0))); GF("TAMU", "Spine", lambda t: (2.6*sin(pi2*4.5*t)*halus((t-1.7)/.2), 0, 0)); bicara("TAMU", 63.3, 64.5, .6); kamera(ramp((0, 0), (3.4, .07)))
def A31():
    for i, P in enumerate(("TAMU", "ANAKG", "BAPAK")): hidup(P, i*.3); G(P, "Spine", (0, (0, 0, -3)), (1.1, (0, 4*(-1)**i, 3)), (2.2, (0, -4*(-1)**i, -3)), (3.3, (0, 3*(-1)**i, 2))); GF(P, "Elbow_R", lambda t, i=i: (9*max(0, sin(pi2*1.4*(t-.15*i))), 0, 0)); G(P, "Head", (0, (0, 0, 0)), (1.0+.2*i, (6, 9*(-1)**i, 0)), (3.2, (4, 6*(-1)**i, 0)))
    kamera(ramp((0, 0), (3.3, .02)))
def A32(): hidup("TAMU"); a = w(69.05); G("TAMU", "Head", (0, (-4, 0, 0)), (a-.05, (12, 0, 0)), (a+.12, (-10, 0, 0)), (1.6, (-4, 0, 0))); G("TAMU", "Spine", (a, (0, 0, 0)), (a+.15, (-8, 0, 0)), (1.6, (-5, 0, 0))); getar("TAMU_Root", a, 1.6, .008); kamera(ramp((0, 0), (w(68.86), 0), (1.6, .07)))
def A33():
    for s, n in (("R", "SHT_Garpu"), ("L", "SHT_Pisau")): tempel(n, f"BAPAK_Elbow_{s}")
    f = lambda t: 13*max(0, sin(pi2*1.6*(t-.25)))*(1 if .25 < t < 1.5 else 0)
    for s in "LR": GF("BAPAK", f"Elbow_{s}", lambda t: (-f(t), 0, 0))
    hidup("BAPAK"); a = w(71.6); G("BAPAK", "Head", (0, (10, 0, 0)), (a-.2, (6, 0, 0)), (a+.15, (-3, 0, 0)), (2.5, (-3, 7, 0))); flame(); kamera(ramp((0, 0), (2.5, .10)))
def flame():
    if "MJA_Api" in bpy.data.objects: SKF("MJA_Api", lambda t: (.08*sin(31*t), .08*sin(27*t), .16*sin(23*t)+.08*sin(41*t)))
def A34(): jalan("BAPAK", 1.35, hz=2.4, amp=14); L("BAPAK_Root", (0, (.40, .25, 0)), (1.3, (0, 0, 0))); hidup("BAPAK"); G("BAPAK", "Head", (0, (0, 0, 26)), (.7, (0, 0, 20)), (1.2, (6, 0, -6)), (2.3, (12, 0, -8))); flame(); kamera(None, ramp((0, (-.22, 0, 0)), (2.4, (.16, 0, .04))))
def A35(): a = w(75.64); hidup("BAPAK", kedip=False); G("BAPAK", "Shoulder_R", (0, (-22, 0, 0)), (.4, (0, 0, 0)), (a, (0, 0, 0)), (a+.10, (-32, 0, 0)), (1.5, (-24, 0, 0))); G("BAPAK", "Elbow_R", (a, (0, 0, 0)), (a+.10, (-46, 0, 0)), (1.5, (-52, 0, 0))); getar("BAPAK_Root", a+.1, 1.5, .007, 13); flame(); kamera(ramp((0, 0), (1.5, .05)))
def A36(): MK("BAPAK", (0, "neutral"), (.8, "senyum")); hidup("BAPAK", kedip=False); G("BAPAK", "Head", (0, (0, 0, 24)), (.2, (0, 0, 24)), (.7, (0, 0, 0))); [L(f"BAPAK_Eye_{s}", (0, (0, 0, 0)), (.12, (0, 0, 0)), (.3, (-.014, 0, 0))) for s in "LR"]; kamera(ramp((0, 0), (1.25, .06)))
def A37(): a = w(78.20); add("MJA_Cincin", "rotation_euler", lambda t: V((.22*sin(pi2*7*(t-a))*math.exp(-5*(t-a)), .18*sin(pi2*6*(t-a))*math.exp(-5*(t-a)), 0)) if t > a else V((0, 0, 0))); getar("MEJA_Root", w(77.86), w(78.18), .003, 12); kamera(ramp((0, 0), (a, .02), (1.6, .09)))
def A38():
    v = V((math.sin(R(48)), -math.cos(R(48)), 0))*.70; mid = Z["n"]/120
    for P, hz, f0 in (("BAPAK", 1.5, 0), ("PSIKO", 1.45, .4)):
        for s in "LR": O(f"{P}_Leg_{s}").rotation_euler = O(f"{P}_Knee_{s}").rotation_euler = (0, 0, 0)
        jalan(P, 99, hz, 18); LF(f"{P}_Root", lambda t: v*(t-mid)); hidup(P, f0)
    LF("LENTERA_Root", lambda t: v*(t-mid)+V((0, 0, .018*abs(sin(pi2*.75*t))))); add("LENTERA_Root", "rotation_euler", lambda t: V((0, .14*sin(pi2*.75*t), 0))); G("PSIKO", "Head", (1.5, (0, 0, 0)), (2.1, (0, 0, -58)), (2.7, (0, 0, -60))); G("BAPAK", "Head", (0, (0, 0, 20)), (.8, (0, 0, -24)), (1.6, (0, 0, 14))); g = lambda t: v*(t-mid); kamera(None, g, g)
def A39(): MK("BAPAK", (0, "neutral"), (.3, "kaget")); hidup("BAPAK"); bicara("BAPAK", 82.4, 83.2); getar("BAPAK_Root", 0, 3, .0016, 7); getar("LENTERA_Root", 0, 3, .0022, 6); G("BAPAK", "Head", (0, (0, 0, -30)), (.35, (0, 0, -24)), (.7, (0, 0, 14)), (1.35, (0, 0, 16))); kamera(ramp((0, 0), (1.35, .06)))
def A40(): hidup("PSIKO", kedip=False); hidup("BAPAK", .4, kedip=False); getar("BAPAK_Root", 0, 5, .0014, 7); bicara("PSIKO", 83.9, 85.3); G("PSIKO", "Head", (0, (0, 0, 18)), (.4, (0, 0, 4)), (.9, (0, 12, 0)), (1.9, (4, 15, 0))); kamera(ramp((0, 0), (2.0, .12)))
def A41():
    a = w(86.24); up_ = bpy.context.view_layer.update; up_(); S0, E0, H0 = [O(f"PSIKO_{x}_R").matrix_world.translation.copy() for x in ("Shoulder", "Elbow", "Hand")]; H0 = SH.pusat("PSIKO_Hand_R"); jangkau = (E0-S0).length+(H0-E0).length
    q = S0+V((-.55, -.55, -.80)).normalized()*jangkau*.97; tangan("PSIKO", "R", (0, None), (a-.32, None), (a+.02, q), e=halus); hidup("PSIKO"); hidup("BAPAK", .4)
    G("PSIKO", "Shoulder_R", (a+.05, (0, 0, 0)), (a+.16, (-7, 0, 0)), (a+.30, (0, 0, 0)), (a+.42, (-5, 0, 0)), (a+.56, (0, 0, 0)))   # dua sentakan kecil: "itu, di situ"
    G("PSIKO", "Spine", (0, (0, 0, 0)), (a-.34, (-4, 0, 6)), (a+.04, (9, 0, -8)), (1.78, (7, 0, -8))); G("PSIKO", "Head", (0, (0, 0, -14)), (a-.30, (0, 0, -14)), (a+.02, (12, 0, -6)), (a+.45, (10, 8, -6)), (1.78, (2, 10, -20))); bicara("PSIKO", 85.32, 87.0)
    G("BAPAK", "Head", (0, (0, 0, 26)), (a-.02, (0, 0, 26)), (a+.20, (20, 0, 0)), (1.78, (22, 0, 0))); G("BAPAK", "Spine", (a+.18, (0, 0, 0)), (a+.34, (-9, 0, 0)), (1.78, (-6, 0, 0))); p0, p1 = POSES["idle"], POSES["kaget"]
    for p in ("Shoulder_L", "Shoulder_R", "Elbow_L", "Elbow_R"): d = V(p1.get(p, (0, 0, 0)))-V(p0.get(p, (0, 0, 0))); G("BAPAK", p, (a+.18, (0, 0, 0)), (a+.36, tuple(d)), e=lenting)
    kamera(ramp((0, .05), (a-.2, .05), (a+.25, 0), (1.78, .02)))
def A42():
    f = lambda t: 34*(.5+.5*sin(pi2*3.4*t-1.2)); GF("PSIKO", "Shoulder_L", lambda t: (0, 0, f(t))); GF("PSIKO", "Shoulder_R", lambda t: (0, 0, -f(t))); hidup("PSIKO"); hidup("BAPAK", .3); G("PSIKO", "Head", (0, (0, 0, 0)), (.6, (0, 10, 0)), (1.2, (0, -8, 0))); MK("BAPAK", (0, "kaget"), (.62, "neutral")); a, b = POSES["tegak_sekop"], POSES["ayun"]
    G("BAPAK", "Head", (0, (0, 0, 22)), (.3, (0, 0, 22)), (.6, (10, 0, 0)), (.85, (0, 0, 0)))
    for p in ("Spine", "Head", "Shoulder_L", "Shoulder_R", "Elbow_L", "Elbow_R", "Leg_L", "Leg_R", "Knee_L", "Knee_R"): d = V(b.get(p, (0, 0, 0)))-V(a.get(p, (0, 0, 0))); c = V((22, 0, 0)) if p == "Spine" else V((0, 0, 0)); G("BAPAK", p, (.65, (0, 0, 0)), (.92, tuple(d*.4+c)), (1.24, tuple(d)))
def animasikan(sid, d, tgt, uv, shots):
    global SH
    SH = shots; T.clear(); Z.clear(); Z.update(id=sid, awal=d["awal_shot"], n=d["frames"]); globals()["A"+sid[1:]](); bake(sid, tgt, uv)
