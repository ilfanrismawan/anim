"""Shot tambahan storyboard v3 (A, B1-B3, C, D1, D2). Dijalankan dari shots.py lewat exec, memakai nama yang sama."""
RED = ((.30, .022, .014), (.42, .045, .024))
class Chain:
    """rantai besi tempa: satu mesh mata rantai, disebar menurut panjang busur"""
    def __init__(s, n, pitch=.15, wire=.021):
        s.pitch = pitch; k, m = 40, 10; a = np.linspace(0, 2 * np.pi, k, endpoint=False); L, R = pitch * .5, pitch * .36
        c = np.stack([np.cos(a) * R + np.sign(np.cos(a)) * L * .55 * np.minimum(1, np.abs(np.cos(a)) * 3), np.sin(a) * R, 0 * a], 1); T = np.roll(c, -1, 0) - np.roll(c, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, V(0, 0, 1)); b = np.linspace(0, 2 * np.pi, m, endpoint=False)
        p = (c[:, None] + wire * (np.cos(b)[None, :, None] * U[:, None] + np.sin(b)[None, :, None] * V(0, 0, 1))).reshape(-1, 3); g = np.arange(k * m).reshape(k, m); a1, b1 = np.roll(g, -1, 0), np.roll(g, -1, 1)
        if not bpy.data.materials.get("BesiRantai"): simple_mat("BesiRantai", (.070, .050, .038), (.20, .135, .085), 14, .46, .6, .004, metal=.85)
        o = mk("MataRantai", p, np.stack([g, a1, np.roll(a1, -1, 1), b1], -1).reshape(-1, 4), bpy.data.materials["BesiRantai"]); me = o.data; bpy.data.objects.remove(o); s.o = [inst("MataRantai", me) for _ in range(n)]
        for o in s.o: o.rotation_mode = 'QUATERNION'
    def set(s, P, off=0.0, closed=False):
        P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for i, o in enumerate(s.o):
            q = off + i * s.pitch
            if q > d[-1] - .01: o.hide_render = True; continue
            o.hide_render = False; a = [np.interp(q - s.pitch * .4, d, P[:, k]) for k in range(3)]; b = [np.interp(q + s.pitch * .4, d, P[:, k]) for k in range(3)]; c = [np.interp(q, d, P[:, k]) for k in range(3)]
            v = Vector(b) - Vector(a); o.location = c; o.rotation_quaternion = v.to_track_quat('X', 'Z') @ Quaternion((1, 0, 0), math.pi / 4 + (i % 2) * math.pi / 2)
def world(E, bone, p):
    M = E.M[bone]; q = M[:3, :3] @ np.asarray(p, np.float32) + M[:3, 3]; r = E.root; c, s_ = math.cos(r.rotation_euler.z), math.sin(r.rotation_euler.z); return np.array([r.location.x + c * q[0] - s_ * q[1], r.location.y + s_ * q[0] + c * q[1], r.location.z + q[2]])
class Collar:
    """kalung rantai mengikuti keliling leher"""
    def __init__(s, E, x0=1.42):
        a = np.linspace(0, 2 * np.pi, 49); s.P = []; m = (np.abs(E.p[:, 0] - x0) < .05) & (E.p[:, 2] > 1.7); q = E.p[m]; c = V(x0, 0, 2.52); th = np.arctan2(q[:, 1], q[:, 2] - c[2]); r = np.hypot(q[:, 1], q[:, 2] - c[2])
        for t in a: k = np.abs((th - t + np.pi) % (2 * np.pi) - np.pi) < .12; rr = (r[k].max() if k.any() else .6) + .035; s.P.append(c + V(-.16 * math.cos(t), math.sin(t) * rr, math.cos(t) * rr))
        s.ch = Chain(48, .15, .024)
    def step(s, E): s.ch.set([world(E, 1, p) for p in s.P])
def hang(a, b, sag, n=30):
    k = np.linspace(0, 1, n)[:, None]; return a + (b - a) * k - V(0, 0, 1) * sag * 4 * k * (1 - k)
class Banner:
    def __init__(s, torn=False, L=4.3):
        s.e = bpy.data.objects.new("Panji", None); S.collection.objects.link(s.e); bevel_box("TiangPanji", (-.03, -.03, 0), (.03, .03, L), wood_mat(), .01, s.e); nx, nz = 60, 46; s.X, s.Z = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz)); g = np.arange(nx * nz).reshape(nz, nx); f = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4); s.L = L
        if torn: n = fbm(np.stack([s.X * 7, s.Z * 7, 0 * s.X + 3], -1), 4).ravel() + .55 * np.clip(s.X.ravel() - .55, 0, 1); f = f[(n[f] < .80).all(1)]
        s.f = mk("KainPanji", np.zeros((nx * nz, 3)), f, cloth_mat("Panji", *RED)); s.f.parent = s.e
    def step(s, t, flat=0.0, sgn=1):
        X, Z = s.X, s.Z; y = X * .20 * np.sin(7 * X - 9 * t + 2 * Z) * (1 - flat); s.f.data.vertices.foreach_set("co", np.stack([sgn * (.03 + 1.7 * X), y, s.L - 1.35 + 1.25 * Z - .22 * X ** 1.5 - .05 * np.sin(9 * X - 8 * t)], -1).astype(np.float32).ravel()); s.f.data.update()
class Man:
    """satu orang berjalan; kind robe/soldier"""
    C = {}
    def __init__(s, kind, mat, sc=1.0, ph=0., walk=.8, lod=.017, arm=False):
        k = (kind, mat.name, walk, arm)
        if k not in Man.C:
            Man.C[k] = []
            for i in range(50 if walk else 1): p, q, pt = human(i / 50, kind, lod, walk, 0, arm); o = mk("Orang", p, q, mat); attr(o, "part", pt); Man.C[k].append(o.data); bpy.data.objects.remove(o)
        s.m = Man.C[k]; s.o = inst("Orang", s.m[0], sc=sc); s.ph = ph
    def at(s, x, y, yaw, d=0., lean=0., z=None): s.o.location = (x, y, gz(x, y) - .02 if z is None else z); s.o.rotation_euler = (0, lean, yaw); s.o.data = s.m[int((s.ph + d / 1.15) * 50) % 50 if len(s.m) > 1 else 0]
def red_mat(): return bpy.data.materials.get("JubahMerah") or human_mat("JubahMerah", *RED)
def plain_kaaba(x, y, face=-math.pi / 2):
    K = kaaba(stone_mat()); K.location = (x, y, gz(x, y) - .15); K.rotation_euler.z = face; hm = house_meshes(stone_mat("BatuRumah", (.15, .115, .085), (.28, .22, .165))); r = random.Random(21)
    for a, b, k in ((26, 17, 0), (34, -21, 1), (14, 27, 2), (20, -30, 3), (44, 30, 1), (48, -6, 2), (40, 8, 0)): inst("Rumah", hm[k], (x + a, y + b, gz(x + a, y + b) - .2), (0, 0, r.uniform(0, 6)))
    return K

def A():
    import elephant
    w.sky((.10, .16, .28), (.34, .30, .28), GOLD, (.9, .42, .16), (1, .62, .30), .8, .4); w.sun((-.22, .86, .40), 4.4, (1, .70, .42)); w.sun((-.8, .3, .6), .7, (.65, .74, 1), 40, "Isi", False); set_haze(GOLD, 34, 420, .94)
    desert(26, avoid=lambda x, y: abs(y - 1) < 8 and x < 78 or math.hypot(x - 42, y - 1) < 14); plain_kaaba(42, 1); E = elephant.Elephant(h=.018); C = Collar(E); T = Chain(110); r = random.Random(4); sp = []
    for i in range(9):
        for y in (-5, -6.8, -8.6, -10.4, 8.2, 10, 11.8): sp.append((1.5 + i * 2.5 + r.uniform(-.4, .4), y + r.uniform(-.3, .3), 0, 0))
    ar = Army(sp, 3); L = Man('robe', red_mat(), 1.08, .2); P = Banner(); B = Man('soldier', human_mat("Pembawa", (.20, .15, .10), (.36, .29, .20)), 1., .6); D = Dust(34, dust_mat("Debu", (.66, .42, .24), .42)); dq = [(r.uniform(-1, 1), r.uniform(-1, 1), r.random(), r.uniform(.7, 1.3)) for _ in range(34)]
    def up(t):
        x = 1.07 * t; E.root.location = (x, 0, gz(x, 0)); E.walk((.70 + t / 1.7) % 1, ear=(.20 + .10 * math.sin(t * 2), .24 + .10 * math.sin(t * 2 + .4))); C.step(E); ar.step(t, 1.07, plain_z)
        n0 = world(E, 1, (1.30, .52, 2.05)); gx = x + .55; pts = [n0 + (V(gx, 1.32, 0) - n0) * k + V(0, .16 * math.sin(math.pi * k), 0) for k in np.linspace(0, 1, 16)]
        for k, p in enumerate(pts): p[2] = n0[2] + (gz(gx, 1.32) + .05 - n0[2]) * (1 - (1 - k / 15) ** 1.7)
        for u in np.arange(.08, 13, .08): X = gx - u; Y = 1.32 + .20 * math.sin(X * 1.7) * min(1, u) + .07 * math.sin(X * 4.1) * min(1, u); pts.append(np.array([X, Y, gz(X, Y) + .035]))
        T.set(pts); L.at(6.6 + x, .55, 0, x); B.at(5.6 + x, 1.9, 0, x); P.e.location = (5.92 + x, 1.63, gz(5.9 + x, 1.6) + .25); P.e.rotation_euler = (0, .06, -2.3); P.step(t)
        a, b = ss(.35, 1.75, t), ss(1.35, 3.5, t); loc = mixv(mixv((x - .15, 4.3, .38), (x - .6, 6.4, 1.2), a), (x - 9.4, 5.3, 3.3), b); tg = mixv(mixv((x + .1, 1.35, .28), (x + 1.6, .3, 2.2), a), (42, 1, 2.4), b)
        cam_at(loc + shake(t, .006), tg, lerp(lerp(.55, .48, a), .25, b), lerp(lerp(.50, .60, a), .60, b), lerp(34, 27.5, b)); dof(lerp((tg - loc).length, 14, b), lerp(3.2, 9, b))
        def fn(i, t):
            q = dq[i]
            if i < 12: k = (t * .8 + q[2]) % 1; return (x - 3 * q[2] - .4 - k, .6 + q[0] * .9, .10 + .5 * k, .5 + 1.4 * k, .5 * math.sin(math.pi * k))
            return (8 + 34 * q[2] + t, q[0] * 15, .7 + q[3], 6 + 5 * q[3], .42)
        D.step(t, fn, cam)
    return up

def Bx(part):
    import elephant
    w.sky((.10, .16, .28), (.36, .31, .28), GOLD, (.75, .55, .25), (1, .64, .32), .8, .4); w.sun((-.20, .86, .42), 4.4, (1, .72, .45)); w.sun((-.8, .4, .5), .7, (.65, .74, 1), 40, "Isi", False); set_haze(GOLD, 34, 420, .94)
    desert(24, avoid=lambda x, y: -14 < x < 62 and -5 < y < 9 or math.hypot(x - 33, y) < 14); plain_kaaba(33, 0); E = elephant.Elephant(h=.018); C = Collar(E); T = [Chain(64), Chain(64)]; r = random.Random(4); sp = []
    for i in range(11):
        for j in range(4): x, y = -7 + i * 2.1 + r.uniform(-.5, .5), -7 - j * 1.9 + r.uniform(-.4, .4); sp.append((x, y, gz(x, y), .5))
    Army(sp, 6, True); mt = human_mat("Penarik", (.20, .15, .10), (.36, .29, .20)); M = [Man('soldier', mt, r.uniform(.96, 1.05), r.random()) for _ in range(6)]; M0 = [Man('soldier', mt, 1., 0, 0.) for _ in range(6)]; L = Man('robe', red_mat(), 1.08, 0, 0.); P = Banner(); D = Dust(34, dust_mat("Debu", (.68, .45, .27), .42)); dq = [(r.uniform(-1, 1), r.uniform(-1, 1), r.random(), r.uniform(.7, 1.3)) for _ in range(34)]
    def up(t):
        amp = 1.; k = 0.
        if part == 1: d = .9 * min(t, .7) - .3 * max(0, min(t, .7) - .35); x, yaw, ph = -.6 + d, 0., d / 1.82; amp = 1 - ss(.45, .95, t); k = ss(.85, 2.35, t)
        elif part == 2: s_ = 1.5 * t; yaw = math.pi - .85 * (1 - ss(0, 1.1, t)); x, ph = 4.2 - s_, s_ / 1.82
        else: d = .85 * min(t, .6); yaw = -.62 * (1 - ss(0, .7, t)); x, ph = -.6 + d, d / 1.82 + .3; amp = 1 - ss(.4, .85, t); k = ss(.7, 2.1, t)
        E.root.location = (x, 0, gz(x, 0)); E.root.rotation_euler.z = yaw; tr = [.05 * math.sin(6 * ph - .6 * i) * amp for i in range(6)]
        if k > 0: E.kneel(k, ear=(.42 + .12 * math.sin(t * 2), .44 + .12 * math.sin(t * 2 + .3)), head=.05 * math.sin(t * 2.6) * (1 - k))
        else: E.walk(ph % 1, amp=amp, trunk=tr)
        C.step(E); tug = .5 + .5 * math.sin(t * 7.5)
        for i in range(6):
            sd = 1 if i % 2 == 0 else -1; j = i // 2
            if part == 2: mx, my, yw, ln = x + 4.4 + j * 1.05, sd * (.95 + .05 * j), math.pi, -.30 - .05 * math.sin(t * 6 + i)
            else: mx, my, yw, ln = 6.2 + j * 1.05, sd * (.95 + .05 * j), 0., .42 + .10 * math.sin(t * 7.5 + .5 * i)
            for q in (M[i], M0[i]): q.o.hide_render = q is not (M[i] if part == 2 else M0[i])
            (M[i] if part == 2 else M0[i]).at(mx, my, yw, x * -1 if part == 2 else 0, ln)
        for sd, ch in zip((1, -1), T):
            if part == 2: a = world(E, 1, (1.30, -sd * .56, 2.15)); m1 = world(E, 0, (-1.2, -sd * 1.05, 1.75)); e1 = np.array([x + 7.2, sd * 1.05, gz(x + 7, 0) + 1.10]); pts = np.concatenate([hang(a, m1, .12), hang(m1, e1, .22)[1:]])
            else: a = world(E, 1, (1.50, sd * .42, 2.0)); e1 = np.array([8.9, sd * .80, gz(8.9, 0) + 1.02]); pts = hang(a, e1, lerp(.30, .06 + .05 * tug, ss(.3, 1.0, t)), 40)
            ch.set(pts)
        lx, ly = 10.3, -.5; L.at(lx, ly, 0 if part != 2 else 2.9); P.e.location = (lx - .35, ly + .75, gz(lx, ly) + .05); sw = ss(.1, .7, t) if part != 2 else 0; ln = .05 + .30 * sw; P.e.rotation_euler = (ln * math.sin(1.1), ln * math.cos(1.1), 1.1); P.step(t, sgn=-1)
        loc = Vector((-10.3, 5.6, 1.25)) + Vector((.4, -.22, 0)) * (t / 2.6); cam_at(loc + shake(t * .6, .004), (0, 0, 1.6), .735, .47, 26.5); dof(13, 10)
        def fn(i, t):
            q = dq[i]
            if i < 16:
                b = t - (1.7 if part == 1 else 1.5 if part == 3 else -.6 + q[2] * 2.4)
                if b < 0: return None
                cx = x + (1.3 if i < 8 else -1.4) * (-1 if part == 2 else 1); return (cx + q[0] * (.5 + b), q[1] * (.6 + b), .12 + .35 * q[2] * b ** .5, .7 + 1.2 * b ** .5 * q[3], .6 * math.exp(-b * .8) * min(1, b * 5))
            return (14 + 26 * q[2] + .5 * t, -10 + q[0] * 9, .8 + q[3], 6 + 5 * q[3], .4)
        D.step(t, fn, cam)
    return up

def C_():
    w.sky((.10, .13, .22), (.34, .28, .25), (.60, .37, .21), (-.12, 1, .10), (1, .60, .30), 1.0, .6, (.80, .44, .24), (.20, .16, .17)); w.sun((-.34, .86, .30), 4.4, (1, .66, .38), 1.5); w.sun((.4, -.8, .6), .8, (.66, .74, 1), 40, "Isi", False); set_haze((.46, .30, .19), 14, 240, .95)
    desert(20, avoid=lambda x, y: -3.4 < x < 12 and -7 < y < 24); ch = Chain(150); r = random.Random(9); gm = gear_mat(); sp_, sf, st = spear(); me = bpy.data.meshes.new("Tombak"); me.from_pydata(sp_.tolist(), [], [tuple(dict.fromkeys(map(int, f))) for f in sf]); at = me.attributes.new("tone", 'FLOAT', 'POINT'); at.data.foreach_set("value", st.astype(np.float32)); me.materials.append(gm); sh, sfc = shield_mesh(); so = mk("Perisai", sh, sfc, simple_mat("KulitPerisai", (.085, .045, .024), (.19, .11, .06), 7, .75, .6, .01)); so.modifiers.new("t", 'SOLIDIFY').thickness = .012; shm = so.data; so.location = (1.35, .4, gz(1.35, .4) + .06); so.rotation_euler = (0, math.radians(-78), .4)
    for x, y, a in ((-1.5, .3, .5), (1.9, 2.6, -.9), (-2.4, 3.2, 1.9), (2.6, 6, .3), (-2.9, 8, -.6), (3.4, 11, 1.2)): inst("Tombak", me, (x, y, gz(x, y) + .04), (math.radians(88), 0, a))
    for x, y in ((-2.7, 5.4), (2.9, 8.8), (-3.6, 11)): o = inst("Perisai", shm, (x, y, gz(x, y) + .08), (0, math.radians(-80), r.uniform(0, 6))); o.modifiers.new("t", 'SOLIDIFY').thickness = .012
    pts = []
    for u in np.arange(0, 1, .004): x = .42 - 1.0 * u + .34 * math.sin(u * 9); y = -4.35 + 5.6 * u + .22 * math.sin(u * 14); pts.append((x, y, gz(x, y) + .035))
    ch.set(pts); G = Grit(260, stone_mat("Sijjil", (.20, .085, .045), (.34, .17, .09)), (.013, .024), 8); rs = np.random.default_rng(2); gp = np.stack([rs.uniform(-3.5, 3.5, 260), rs.uniform(-4.2, 12, 260), np.zeros(260)], 1); gp[:, 2] = [gz(a, b) + .012 for a, b, _ in gp]; G.set(gp)
    mt = human_mat("Pemikul", (.20, .15, .10), (.36, .29, .20)); M = [Man('soldier', mt, r.uniform(.98, 1.03), r.random()) for _ in range(6)]; lit = bpy.data.objects.new("Tandu", None); S.collection.objects.link(lit); wd = wood_mat()
    for sd in (-1, 1): bevel_box("PikulanTandu", (sd * .42 - .032, -1.75, 0), (sd * .42 + .032, 1.75, .064), wd, .012, lit)
    for y in (-.95, 0, .95): bevel_box("Palang", (-.45, y - .025, -.01), (.45, y + .025, .035), wd, .008, lit)
    nx, ny = 70, 120; X, Y = np.meshgrid(np.linspace(-.80, .80, nx), np.linspace(-1.12, 1.12, ny)); body = .30 * np.sqrt(np.clip(1 - (X / .30) ** 2, 0, 1)) * np.clip(1.05 - np.abs(Y) ** 4, 0, 1) * (.75 + .25 * np.sin(Y * 3 + 1)); over = np.clip(np.abs(X) - .47, 0, 1); Zc = .075 + body - over * 1.55 - .02 * np.sin(Y * 17 + 3 * np.sin(Y * 4)) * (1 + 6 * over); Xc = np.sign(X) * (np.minimum(np.abs(X), .47) + over * .16 + .05 * over * np.sin(Y * 15) * 2); g = np.arange(nx * ny).reshape(ny, nx); mk("KainTandu", np.stack([Xc, Y, Zc], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4), cloth_mat("JubahTandu", *RED)).parent = lit
    P = Banner(True, 3.0); D = Dust(26, dust_mat("Debu", (.60, .40, .25), .42)); dq = [(r.uniform(-1, 1), r.uniform(-1, 1), r.random(), r.uniform(.7, 1.3)) for _ in range(26)]
    def up(t):
        d = .78 * t; h = math.radians(38); ch_, sh_ = math.cos(h), math.sin(h); W2 = lambda f, l: (-.35 + (f + d) * ch_ - l * sh_, 4.6 + (f + d) * sh_ + l * ch_); X0, y = W2(0, 0); z = gz(X0, y); lit.location = (X0, y, z + 1.36 + .02 * math.sin(t * 8.5)); lit.rotation_euler = (.02 * math.sin(t * 4.2), .03 * math.sin(t * 4.2 + 1), h - math.pi / 2)
        for i, (l, f) in enumerate(((-.44, -1.5), (.44, -1.5), (-.44, 1.5), (.44, 1.5))): M[i].at(*W2(f, l), h, d, .10)
        M[4].at(*W2(-3.0, .1), h, d, .24); M[5].at(*W2(3.6, -.3), h, d, .16); hx, hy = W2(-3.1, -.25); P.e.location = (hx, hy, gz(hx, hy) + .95); P.e.rotation_euler = (math.radians(106.5), 0, h - math.pi / 2 + .05); P.step(t * .5, .75)
        e = ss(0, 3, t); loc = Vector((-.15, -5.6 + .35 * e, .42 + .16 * e)); cam_at(loc + shake(t * .5, .003), (.25, 5.6, 1.3), .55, .52, 34); dof(lerp(4.0, 10.5, ss(.5, 1.7, t)), 5)
        D.step(t, lambda i, t: ((dq[i][0] * 9 + t * .6, 9 + 26 * dq[i][2], .7 + dq[i][3], 4 + 5 * dq[i][3], .5) if i < 18 else (X0 + dq[i][0], y - 1.4 + dq[i][1] * 1.6, .15 + .2 * dq[i][2], .9 + .5 * dq[i][3], .4)), cam)
    return up

def morning(sun_dir, e=5.2): w.sky((.13, .27, .52), (.42, .46, .52), (.86, .62, .42), sun_dir, (1, .74, .46), .8, .35, (1, .74, .5), (.48, .42, .45)); w.sun(sun_dir, e, (1, .80, .58), 1.2); w.sun((.3, -.8, .7), 1.3, (.78, .86, 1), 40, "Biru", False)
def D1():
    f = S03(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type == 'LIGHT']; morning((-1, -.95, .62)); set_haze((.55, .42, .33), 30, 500, .9); ring = bpy.data.objects["Cincin"]
    def up(t):
        k = lerp(4.0, 2.0, ss(-.35, 1.35, t)); f(k); rel = ss(2.3, 3.1, k); q = math.exp(-max(0, t - .85) * 3.5) * math.sin(max(0, t - .85) * 13); ring.rotation_euler = (-.10 * (1 - rel) + .03 * q, 0, .04 * q)
    return up
def D2():
    morning((-.62, -.60, .50), 5.0); set_haze((.62, .47, .36), 45, 620, .90); valley(); r = random.Random(15); it = [dict(k='robe', x=3.15, y=-6.95, vx=0, vy=1e-4, ph=.25, s=1.04)]
    for i in range(34):
        a = r.uniform(-2.9, -.25); d = r.uniform(9.5, 27); x, y = 1.2 + math.cos(a) * d * .8, -3 + math.sin(a) * d; k = r.choice(('robe', 'woman', 'robe', 'woman', 'child'))
        if abs(x - 3.1 - (y + 7) * -.20) < 1.5: continue
        v = .85 if i % 4 else 1e-3; q = Vector((2.4 - x, -7.5 - y, 0)).normalized(); it.append(dict(k=k, x=x, y=y, vx=q.x * v, vy=q.y * v, ph=r.random(), s=(.66 if k == 'child' else r.uniform(.94, 1.05))))
    F = Folk(it, .017)
    def up(t):
        F.step(t, valley_z); e = ss(-.6, 2.9, t); loc = mixv((4.6, -14.5, 2.0), (8.4, -33, 6.6), e); loc.z += gz(loc.x, loc.y, valley_z); cam_at(loc + shake(t * .4, .004), mixv((3.1, -6.4, 1.5), (0.6, -2, 2.6), e), lerp(.56, .50, e), lerp(.52, .56, e), 38)
    return up
