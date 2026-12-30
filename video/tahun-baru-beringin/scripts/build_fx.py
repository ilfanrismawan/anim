"""Kembang api langit -> assets/fx/FX_KembangApi.blend. Tiap ledakan: LEDAK<i>_Root dengan fase 0..1 (keyframe linear ±1,6 dtk)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_tb import *  # noqa
start(); random.seed(12)


def arah_bola(n, jit=.06):
    g = math.pi * (3 - math.sqrt(5)); out = []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; q = math.sqrt(1 - z * z); out.append((V((math.cos(g * i) * q, math.sin(g * i) * q, z)) + V((random.gauss(0, jit), random.gauss(0, jit), random.gauss(0, jit)))).normalized())
    return out


def ledak(i, x, z, jenis, rad, warna, n):
    C = newcol(f"FX_Ledak_{jenis}"); r = empty(f"LEDAK{i}_Root", (x, 0, z), C)
    prop(r, "fase", .45, "0 = belum, 0,1 = pecah, 1 = padam"); prop(r, "roket", 0, "ekor roket naik 0..1 (sebelum pecah)")
    mats = [nyala_mat(f"FX_{jenis}{k}", c, 3) for k, c in enumerate(warna)]
    for m in mats: drv(bsdf(m).inputs["Emission Strength"], "default_value", r, "3.4*max(0,1-fase)**.8*(1+.15*sin(frame*.8))")
    for k, m in enumerate(mats):
        vs, fs = [], []; lapis = 1 - .33 * k
        dirs = arah_bola(n) if jenis != "Cincin" else [V((math.cos(a), .35 * math.sin(a), math.sin(a))).normalized() for a in [j * math.tau / n for j in range(n)]]
        for d in dirs:
            a = d.orthogonal().normalized(); c = d.cross(a); L_ = rad * lapis * random.uniform(.88, 1.06); w = rad * .013; b = len(vs)
            for s in range(7):                          # jejak melengkung turun, menebal ke ujung
                t = .30 + .70 * s / 6; jatuh = (.34 if jenis == "Willow" else .10) * rad * t ** 3; p = d * L_ * t - V((0, 0, jatuh))
                ww = w * (.10 + .9 * (s / 6) ** 1.5)
                vs += [p + (a * math.cos(q * 2.094) + c * math.sin(q * 2.094)) * ww for q in range(3)]
                if s: k0 = b + (s - 1) * 3; fs += [(k0 + q, k0 + (q + 1) % 3, k0 + 3 + (q + 1) % 3, k0 + 3 + q) for q in range(3)]
            p = p + d * w; e = len(vs); u = w * 2.3
            vs += [p + V(q) * u for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            fs += [(e, e + 2, e + 4), (e + 2, e + 1, e + 4), (e + 1, e + 3, e + 4), (e + 3, e, e + 4), (e + 2, e, e + 5), (e + 1, e + 2, e + 5), (e + 3, e + 1, e + 5), (e, e + 3, e + 5)]
        o = mesh(f"Ledak{i}_{k}", vs, fs, m, C, r, smooth=False, local=True); o.visible_shadow = False
        for ax in range(3): drv(o, "scale", r, "0.0001 if fase<=0.001 or fase>=.995 else 1-(1-fase)**4", ax)
        drv(o, "location", r, f"-{.30 * rad:.3f}*fase*fase", 2)
    o = sph(f"Ledak{i}_Kilat", (0, 0, 0), (1, 1, 1), nyala_mat(f"FX_Kilat{i}", (255, 246, 220), 6), C, None, 20); o.parent = r; o.visible_shadow = False
    for ax in range(3): drv(o, "scale", r, f".0001+{rad * .16:.3f}*max(0,1-abs(fase-.06)/.06)", ax)
    l = bpy.data.lights.new(f"Ledak{i}_Cahaya", "POINT"); l.shadow_soft_size = 1.5; l.color = tuple(c ** .6 for c in srgb(warna[0])[:3])
    o = bpy.data.objects.new(l.name, l); C.objects.link(o); o.parent = r; o.location = (0, -1, 0); drv(l, "energy", r, f"{rad * 1800:.0f}*max(0,1-fase)*min(1,fase*14)")
    cu = curve(f"Ledak{i}_Ekor", [(.25, 0, -7), (.1, 0, -5), (-.08, 0, -2.5), (0, 0, 0)], .035, nyala_mat("FX_Ekor", (255, 206, 120), 2.6), C, None); cu.parent = r
    for q, s in enumerate((.1, .4, .8, 1.2)): cu.data.splines[0].points[q].radius = s
    drv(cu.data, "bevel_factor_end", r, "roket"); drv(cu.data, "bevel_factor_start", r, "max(0,roket-.35)")
    for p in ("hide_render", "hide_viewport"): drv(cu, p, r, "1 if roket<=0.001 or fase>0.001 else 0")


ledak(1, -4.0, 4, "Bola", 2.6, [(255, 84, 70), (255, 206, 90)], 90)
ledak(2, 2.6, 5.5, "Willow", 3.0, [(255, 196, 84), (255, 236, 170)], 80)
ledak(3, -1.2, 9.5, "Cincin", 2.4, [(90, 210, 255), (230, 120, 255)], 44)
ledak(4, 4.6, 11, "Bola2", 2.2, [(120, 255, 150), (255, 255, 200)], 70)
save("fx/FX_KembangApi.blend")
