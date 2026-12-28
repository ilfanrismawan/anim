"""Gajah Afrika dewasa (bahu 3,2 m), menghadap +X. Kulit dipahat SDF, digerakkan skinning numpy."""
from lib import *

TR = [V(2.50, 0, 2.52), V(2.76, 0, 2.10), V(2.88, 0, 1.62), V(2.90, 0, 1.14), V(2.86, 0, .70), V(2.93, 0, .36), V(3.10, 0, .20)]
TRR = [.33, .245, .195, .16, .13, .108, .088]
# kaki: pangkal, siku/lutut, pergelangan, telapak
LEG = {'F': [V(.92, .43, 2.05), V(.84, .46, 1.42), V(.97, .44, .74), V(.99, .44, .16)],
       'H': [V(-1.12, .42, 2.05), V(-.92, .45, 1.30), V(-1.26, .43, .68), V(-1.18, .43, .16)]}
LR = {'F': [.36, .275, .215, .235], 'H': [.46, .30, .195, .225]}
PIV_NECK, PIV_HEAD = V(1.25, 0, 2.55), V(1.95, 0, 2.72)
TAIL = [V(-1.72, 0, 2.62), V(-1.92, 0, 2.05), V(-1.97, 0, 1.25)]

def build_skin(h=0.024):
    f = os.path.join(CACHE, f"ele_{int(h*1000)}.npz")
    if os.path.exists(f):
        z = np.load(f); return z['p'], z['q'], z['w'], z['tr'], z['fold']
    s = SDF((-2.25, -1.05, -.06), (3.40, 1.05, 3.55), h); Yo = s.Y; s.Y = np.abs(Yo)
    s.d = s.ell((-.05, 0, 2.02), (1.42, .74, .86))
    s.add(s.ell((-.20, 0, 1.72), (1.22, .70, .62)), .25)
    s.add(s.cone((-1.25, 0, 2.72), (-.35, 0, 2.70), .33, .24), .32)      # punggung khas gajah Afrika: cekung di tengah
    s.add(s.cone((-.35, 0, 2.70), (.95, 0, 2.86), .24, .30), .32)
    s.add(s.ell((.88, .34, 2.18), (.52, .36, .80)), .16)                 # belikat
    s.add(s.ell((-1.15, .30, 2.18), (.60, .42, .76)), .18)               # panggul
    s.add(s.cone((-1.55, 0, 2.55), (-1.66, 0, 2.05), .24, .16), .2)
    s.add(s.cone((1.05, 0, 2.48), (1.95, 0, 2.66), .62, .44), .2)        # leher
    s.add(s.ell((2.10, 0, 2.76), (.50, .40, .56)), .12)                  # tengkorak
    s.add(s.ell((2.32, 0, 3.00), (.27, .27, .27)), .16)                  # dahi
    s.add(s.ell((2.02, .24, 3.05), (.26, .17, .22)), .14)
    s.add(s.ell((2.12, .27, 2.48), (.27, .17, .28)), .12)                # pipi
    s.add(s.cone((2.12, 0, 2.32), (2.44, 0, 1.98), .23, .10), .10)       # rahang
    s.add(s.cone((2.35, .20, 2.50), (2.62, .235, 2.16), .150, .125), .07)  # pangkal gading
    s.add(s.cone((2.08, .37, 2.93), (2.42, .29, 2.90), .075, .085), .07) # tulang alis
    s.sub(s.ell((2.36, .47, 2.76), (.13, .11, .10)), .07)                # rongga mata
    s.add(s.ell((2.35, .345, 2.76), (.10, .062, .085)), .05)
    s.sub(s.ell((2.18, .50, 2.98), (.16, .10, .13)), .12)                # lekuk pelipis
    for i in range(len(TR) - 1): s.add(s.cone(TR[i], TR[i+1], TRR[i], TRR[i+1]), .05)
    s.sub(s.cone((3.16, .03, .17), (3.24, .03, .13), .022, .026), .012)
    for k in 'FH':
        J, R = LEG[k], LR[k]
        for i in range(3): s.add(s.cone(J[i], J[i+1], R[i], R[i+1]), .10 if i else .16)
        s.add(s.ell(J[2] + V(.03, 0, .02), (R[2] * 1.08, R[2] * 1.05, .17)), .08)
        foot = np.maximum(s.cone(J[3] + V(.01, 0, .06), J[3] + V(.02, 0, -.10), R[3] * 1.0, R[3] * 1.16), -s.Z)
        s.add(foot, .05)
        for t in (-.5, 0, .5):                                           # kuku
            a = J[3] + V(math.cos(t) * R[3] * 1.12, math.sin(t) * R[3] * 1.12, -.10)
            s.add(np.maximum(s.ell(a, (.055, .062, .075)), -s.Z), .012)
    s.add(s.cone(TAIL[0], TAIL[1], .10, .052), .10); s.add(s.cone(TAIL[1], TAIL[2], .052, .032), .03)
    s.d = np.maximum(s.d, -s.Z); s.Y = Yo
    p, q = s.mesh(); n = len(p); e = edges_of(q); p = smooth_vals(p, e, n, 3, .45)
    # koordinat belalai 0..1
    A, tr = np.array(TR), np.zeros(n, np.float32); best = np.full(n, 9., np.float32)
    for i in range(len(TR) - 1):
        ab = A[i+1] - A[i]; t = np.clip(((p - A[i]) @ ab) / (ab @ ab), 0, 1); d = np.linalg.norm(p - A[i] - t[:, None] * ab, axis=1) - TRR[i]
        m = d < best; best[m] = d[m]; tr[m] = (i + t[m]) / 6
    tr[(best > .10) | (p[:, 0] < 2.35)] = 0
    # bobot: 0 badan, 1 leher, 2 kepala, 3-8 belalai, 9.. kaki (FL FR HL HR x atas, bawah, telapak), 21,22 ekor
    W = np.zeros((n, 23), np.float32); segs = {}
    def seg(i, a, b, r, side=0):
        ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); d = np.linalg.norm(p - a - t[:, None] * ab, axis=1) - r
        if side: d = d + np.where(p[:, 1] * side < 0, 3., 0)
        segs[i] = np.minimum(segs.get(i, 9.), d)
    seg(0, V(-1.35, 0, 2.2), V(.85, 0, 2.25), .80); seg(1, V(1.15, 0, 2.5), V(1.65, 0, 2.6), .52); seg(2, V(1.95, 0, 2.7), V(2.35, 0, 2.7), .47)
    for i in range(6): seg(3 + i, A[i], A[i+1], TRR[i])
    b = 9
    for k in 'FH':
        for sd in (1, -1):
            J = [j * V(1, sd, 1) for j in LEG[k]]
            for i in range(3): seg(b, J[i] + (V(0, 0, -.30) if i == 0 else 0), J[i+1], LR[k][i], sd); b += 1
    seg(21, TAIL[0], TAIL[1], .07); seg(22, TAIL[1], TAIL[2], .04)
    D = np.stack([segs[i] for i in range(23)], 1); D[(p[:, 0] < 2.3)][:, 3:9] = 9
    W = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, None) / .045); W /= W.sum(1, keepdims=True)
    W = smooth_vals(W, e, n, 26, .5); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
    # kerutan: lipatan kulit di sendi, leher, belalai
    nr = normals(p, q)
    fold = np.exp(-((p[:, 0] - 1.45) / .35) ** 2) * (p[:, 2] < 2.9) * .8
    for k in 'FH':
        for j in (1, 2): fold += np.exp(-(np.linalg.norm((np.abs(p) * [np.sign(1), 1, 1] if 0 else np.c_[p[:, 0], np.abs(p[:, 1]), p[:, 2]]) - LEG[k][j], axis=1) / .33) ** 2)
    fold = np.clip(fold, 0, 1)
    ring = np.sin(tr * 6 * 46 + 2.0 * fbm(p * 5)); lumps = fbm(p * V(2.2, 2.2, 2.6), 4) - .5
    disp = .035 * lumps + .0075 * np.where(tr > .02, np.minimum(ring, .55), 0) * np.clip(tr * 8, 0, 1)
    wr = 1 - np.abs(2 * fbm(p * V(3.0, 3.0, 11.0), 4) - 1); disp += fold * .020 * (wr - .75)
    wr2 = 1 - np.abs(2 * fbm(p * V(9, 4, 5.0) + 5, 3) - 1); disp += .010 * (wr2 - .75)
    disp *= np.clip((p[:, 2]) / .12, 0, 1); p = p + nr * disp[:, None]
    np.savez_compressed(f, p=p, q=q, w=W, tr=tr, fold=fold); return p, q, W, tr, fold

def skin_mat():
    m = bpy.data.materials.new("KulitGajah"); N = nt(m); v = N.obj(); tr, fo = N.attr("tr"), N.attr("fold")
    w = N.n('ShaderNodeVectorMath', {0: v, 1: N.n('ShaderNodeVectorMath', {0: N.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': 7.0, 'Detail': 4.0}).outputs[1], 'Scale': .09}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    def crack(sc, st, wd):
        d = N.n('ShaderNodeTexVoronoi', {'Vector': N.scale(w, st), 'Scale': float(sc)}, feature='DISTANCE_TO_EDGE').outputs['Distance']; return N.rng(d, 0.0, wd)
    c1, c2, c3 = crack(8, (1, 1, 1.9), .16), crack(24, (1, 1, 1.5), .20), crack(70, (1, 1, 1), .25)
    ring = N.m('MULTIPLY', N.rng(N.m('SINE', N.m('ADD', N.m('MULTIPLY', tr, 560.0), N.m('MULTIPLY', N.noise(v, 9), 5.0))), -1.0, -.3), 1.0)
    trm = N.rng(tr, .02, .12); big0 = N.noise(v, 1.9, 3)
    h = N.m('ADD', N.m('MULTIPLY', N.m('MULTIPLY', c1, .34), N.rng(big0, .35, .65, .25, 1.0)), N.m('ADD', N.m('MULTIPLY', c2, .34), N.m('MULTIPLY', c3, .16)))
    h = N.m('ADD', h, N.m('MULTIPLY', N.m('MULTIPLY', ring, trm), .55))
    big = N.noise(v, 1.3, 6); fine = N.noise(v, 14, 7, .7)
    col = N.mix(N.rng(big, .3, .7), (.060, .052, .046, 1), (.118, .100, .084, 1))
    col = N.mix(N.rng(fine, .45, .75, 0, .5), col, (.17, .135, .10, 1))
    col = N.mix(N.m('MULTIPLY', N.m('SUBTRACT', 1.0, N.m('MULTIPLY', N.m('MAXIMUM', c1, .6), c2)), .42), col, (.022, .018, .016, 1))
    z = N.n('ShaderNodeSeparateXYZ', {0: v}).outputs[2]                 # debu tanah di kaki dan punggung
    dust = N.m('MULTIPLY', N.m('ADD', N.rng(z, 1.25, .0, 0, .85), N.rng(z, 2.5, 3.1, 0, .45)), N.rng(fine, .3, .62))
    col = N.mix(dust, col, (.30, .20, .125, 1))
    b = N.n('ShaderNodeBump', {'Height': h, 'Strength': .85, 'Distance': .022}).outputs[0]
    b = N.n('ShaderNodeBump', {'Height': fine, 'Strength': .30, 'Distance': .006, 'Normal': b}).outputs[0]
    finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': N.rng(fine, .3, .7, .62, .86), 'Specular IOR Level': .35, 'Normal': b}).outputs[0]); return m

def ear_mesh(mat):
    """telinga Afrika lebar; titik asal di pangkal, membentang ke -X, tebal ±Y"""
    out = np.array([(.10, .34), (-.12, .56), (-.48, .66), (-.86, .56), (-1.10, .26), (-1.14, -.14), (-1.00, -.52), (-.76, -.86), (-.50, -1.10), (-.30, -1.02), (-.14, -.72), (-.02, -.38), (.04, -.05)], np.float32)
    k = 240; t = np.linspace(0, len(out), k, endpoint=False); i = t.astype(int); f = (t - i)[:, None]; P = lambda j: out[(i + j) % len(out)]
    rim = .5 * (2 * P(0) + (P(1) - P(-1)) * f + (2 * P(-1) - 5 * P(0) + 4 * P(1) - P(2)) * f ** 2 + (3 * P(0) - P(-1) - 3 * P(1) + P(2)) * f ** 3)
    rim = rim * (1 + .022 * np.sin(np.arange(k) * .37) * np.sin(np.arange(k) * .11 + 1))[:, None]
    c0 = np.array((-.10, .02), np.float32); R = 56; u = np.linspace(.02, 1, R)
    pts = c0 + (rim[None] - c0) * u[:, None, None]; x, z = pts[..., 0], pts[..., 1]; r = -np.minimum(x, 0)
    q3 = np.stack([x * 5, z * 5, 0 * x], -1)
    y = .20 * np.sin(np.clip(r / 1.1, 0, 1) * 2.2) - .10 * r ** 2 + .05 * np.sin(z * 5.5 + x * 3) * u[:, None] ** 2 * r + .035 * (fbm(q3, 4) - .5)
    y += .045 * np.exp(-((z - .50) / .16) ** 2) * u[:, None]             # tepi atas terlipat
    th = .016 * (1 - u[:, None] ** 6) + .003
    A, B = np.stack([x, y + th, z], -1).reshape(-1, 3), np.stack([x, y - th, z], -1).reshape(-1, 3); g = np.arange(R * k).reshape(R, k); n1 = np.roll(g, -1, 1)
    F = np.stack([g[:-1], n1[:-1], n1[1:], g[1:]], -1).reshape(-1, 4); G = F[:, ::-1] + R * k
    E = np.stack([g[-1], n1[-1], n1[-1] + R * k, g[-1] + R * k], -1); p = np.concatenate([A, B]); return p, np.concatenate([F, G, E])

def tusk_mesh():
    a = np.linspace(0, 1, 60); c = np.stack([.02 + 1.02 * a, .235 + .12 * np.sin(a * 2.0), 2.18 - .62 * np.sin(a * 1.55) + .33 * a ** 2.4], 1) + V(2.56, 0, 0)
    T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, V(0, 0, 1)); S /= np.linalg.norm(S, axis=1, keepdims=True); U = np.cross(S, T)
    r = .078 * (1 - a ** 2.6) ** .75 + .003; th = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    p = (c[:, None] + r[:, None, None] * (np.cos(th)[None, :, None] * S[:, None] + np.sin(th)[None, :, None] * U[:, None])).reshape(-1, 3)
    g = np.arange(60 * 28).reshape(60, 28); n1 = np.roll(g, -1, 1); return p, np.stack([g[:-1], n1[:-1], n1[1:], g[1:]], -1).reshape(-1, 4)

class Elephant:
    def __init__(s, col=None, h=0.024, decor=False):
        s.p, s.q, s.w, s.tr, s.fold = build_skin(h); mat = skin_mat()
        s.root = bpy.data.objects.new("Gajah", None); (col or bpy.context.scene.collection).objects.link(s.root)
        s.body = mk("GajahKulit", s.p, s.q, mat, col); attr(s.body, "tr", s.tr); attr(s.body, "fold", s.fold); s.body.parent = s.root
        s.rig = []                                                       # (objek, titik diam, indeks tulang)
        def part(name, p, q, m, bone):
            o = mk(name, p, q, m, col); o.parent = s.root; s.rig.append((o, np.asarray(p, np.float32), bone)); return o
        ivory = simple_mat("Gading", (.50, .40, .27), (.66, .57, .42), 5, .32, .12, .004, stretch=(.6, 4, 4))
        eye = bpy.data.materials.new("Mata"); N = nt(eye); v = N.n('ShaderNodeVectorMath', {0: N.obj(), 1: (2.375, 0, 2.765)}, operation='SUBTRACT').outputs[0]
        ab = N.n('ShaderNodeSeparateXYZ', {0: v}); d = N.m('SQRT', N.m('ADD', N.m('POWER', ab.outputs[0], 2.0), N.m('POWER', ab.outputs[2], 2.0)))
        iris = N.mix(N.rng(d, .008, .024), (.20, .085, .022, 1), (.07, .028, .010, 1)); c = N.mix(N.rng(d, .009, .011), (.001, .001, .001, 1), iris); c = N.mix(N.rng(d, .023, .027), c, (.10, .075, .06, 1))
        finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .06, 'Coat Weight': 1.0, 'Coat Roughness': .02}).outputs[0])
        ep, eq = ear_mesh(mat); tp, tq = tusk_mesh(); s.ears = []
        hair = simple_mat("Bulu", (.012, .010, .009), (.03, .022, .018), 9, .6)
        for sd in (1, -1):
            f = V(1, sd, 1); fl = (lambda q_: q_ if sd > 0 else q_[:, ::-1])
            part("Gading", tp * f, fl(tq), ivory, 2)
            o = mk("Telinga", ep * f, fl(eq), mat, col); attr(o, "tr", np.zeros(len(ep))); attr(o, "fold", np.zeros(len(ep))); o.parent = s.root; s.ears.append((o, ep * f, sd))
            a = np.linspace(0, np.pi, 24); b = np.linspace(0, 2 * np.pi, 40, endpoint=False)
            sph = np.stack([np.sin(a)[:, None] * np.cos(b), np.sin(a)[:, None] * np.sin(b), np.cos(a)[:, None] * np.ones(40)], -1).reshape(-1, 3)
            g = np.arange(24 * 40).reshape(24, 40); n1 = np.roll(g, -1, 1); sq = np.stack([g[:-1], g[1:], n1[1:], n1[:-1]], -1).reshape(-1, 4)
            part("Mata", sph * .054 + V(2.372, .374, 2.765) * f, sq, eye, 2)
            # kelopak: dua pita melengkung di atas & bawah bola mata
            for up in (1, -1):
                u = np.linspace(-1, 1, 40); vv = np.linspace(0, 1, 14); U, VV = np.meshgrid(u, vv, indexing='ij')
                gap = (.026 if up > 0 else .023) * np.sqrt(np.clip(1 - U ** 2, 0, 1)); zz = up * (gap + VV * .046); xx = U * (.056 + .022 * VV)
                rr = np.clip(.0655 ** 2 - (xx * .75) ** 2 - (zz * .72) ** 2, 0, None); yy = np.sqrt(rr) + .006 * np.sin(VV * 9.0) * (1 - VV) - .030 * VV ** 2
                lp = np.stack([2.372 + xx, .372 + yy, 2.765 + zz], -1).reshape(-1, 3); gg = np.arange(560).reshape(40, 14)
                lq = np.stack([gg[:-1, :-1], gg[:-1, 1:], gg[1:, 1:], gg[1:, :-1]], -1).reshape(-1, 4)
                l = part("Kelopak", lp * f, lq if (up * sd > 0) else lq[:, ::-1], mat, 2); attr(l, "tr", np.zeros(560)); attr(l, "fold", np.ones(560))
            r_ = np.random.default_rng(2); lash = []
            for _ in range(46):
                x0 = r_.uniform(-.043, .043); z0 = .021 * math.sqrt(max(0, 1 - (x0 / .05) ** 2)); L = r_.uniform(.022, .038); y0 = .372 + .055 - abs(x0) * .3
                for w_ in range(5):
                    t = w_ / 4; c_ = V(2.372 + x0 * (1 + .25 * t), y0 + L * t * .9, 2.765 + z0 - L * .75 * t ** 1.6); wd = .0007 * (1 - t) + .0002
                    lash += [c_ - V(wd, 0, 0), c_ + V(wd, 0, 0)]
            L_ = np.array(lash).reshape(46, 10, 3); lq = np.array([[k * 10 + 2 * j, k * 10 + 2 * j + 1, k * 10 + 2 * j + 3, k * 10 + 2 * j + 2] for k in range(46) for j in range(4)])
            part("BuluMata", L_.reshape(-1, 3) * f, lq, hair, 2)
        r_ = np.random.default_rng(3); T, F = [], []                     # jumbai ekor
        for k in range(70):
            b = TAIL[2] + V(*r_.normal(0, .015, 3)) + V(0, 0, r_.uniform(0, .25)); dr = V(*(r_.normal(0, .10, 2)), -.42)
            for j in range(4):
                t = j / 3; c = b + dr * t; w_ = .005 * (1 - t) + .001; T += [c - V(w_, w_, 0), c + V(w_, w_, 0)]
            F += [[k * 8 + 2 * j, k * 8 + 2 * j + 1, k * 8 + 2 * j + 3, k * 8 + 2 * j + 2] for j in range(3)]
        part("Jumbai", np.array(T), np.array(F), hair, 22)
        if decor: s.harness(part)
        s.pose()
    def harness(s, part):
        """tali dan kain pelana sederhana (rekonstruksi), menempel pada kulit"""
        rope = simple_mat("Tali", (.13, .085, .045), (.24, .17, .10), 30, .9, .8, .01, stretch=(1, 1, 4)); cloth = simple_mat("KainPelana", (.16, .030, .018), (.24, .055, .030), 6, .95, .5, .012)
        nr = normals(s.p, s.q); m = (np.abs(s.p[:, 0] + .05) < .62) & (s.p[:, 2] > 2.02) & (np.abs(s.p[:, 1]) < .95)
        fq = s.q[m[s.q].all(1)]; idx = np.unique(fq); mp = -np.ones(len(s.p), int); mp[idx] = np.arange(len(idx))
        cp = s.p[idx] + nr[idx] * (.035 + .012 * fbm(s.p[idx] * 6)[:, None]); part("Pelana", cp, mp[fq], cloth, 0)
        for x0, w_ in ((.42, .035), (-.55, .035)):
            m = np.abs(s.p[:, 0] - x0 + .10 * (s.p[:, 2] - 2)) < w_; fq = s.q[m[s.q].all(1)]; idx = np.unique(fq); mp = -np.ones(len(s.p), int); mp[idx] = np.arange(len(idx))
            if len(fq): part("Sabuk", s.p[idx] + nr[idx] * .055, mp[fq], rope, 0)
    def pose(s, body=(0, 0, 0), pitch=0.0, neck=0.0, head=0.0, turn=0.0, trunk=None, feet=None, ear=(0.35, 0.35), tail=0.0, bend=None):
        """body: geser badan; feet: {FL,FR,HL,HR: (x,z) pergelangan, sudut telapak}; trunk: 6 sudut tambahan"""
        M = np.tile(np.eye(4, dtype=np.float32), (23, 1, 1))
        def T(R, piv, to): m = np.eye(4, dtype=np.float32); m[:3, :3] = R; m[:3, 3] = to - R @ piv; return m
        Rb = rotY(pitch); c = V(0, 0, 2.0); B = T(Rb, c, c + V(*body)); M[0] = B
        def ap(m, v): return m[:3, :3] @ v + m[:3, 3]
        ct, st = math.cos(turn), math.sin(turn); Rz = np.array([[ct, -st, 0], [st, ct, 0], [0, 0, 1]], np.float32)
        ch, sh = math.cos(turn * .5), math.sin(turn * .5); Rz2 = np.array([[ch, -sh, 0], [sh, ch, 0], [0, 0, 1]], np.float32)
        M[1] = T(Rb @ Rz2 @ rotY(neck), PIV_NECK, ap(B, PIV_NECK)); Rh = Rb @ Rz @ rotY(neck + head); M[2] = T(Rh, PIV_HEAD, ap(M[1], PIV_HEAD))
        R, par = Rh, M[2]; trunk = trunk or [0] * 6
        for i in range(6): R = R @ rotY(trunk[i]); M[3 + i] = T(R, TR[i], ap(par, TR[i])); par = M[3 + i]
        b = 9
        for k in 'FH':
            for sd, nm in ((1, 'L'), (-1, 'R')):
                J = [j * V(1, sd, 1) for j in LEG[k]]; f = (feet or {}).get(k + nm); hip = ap(B, J[0])
                wr = V(f[0], J[2][1], f[1]) if f else J[2]; fa = f[2] if f else 0.0
                L1, L2 = np.linalg.norm(J[1] - J[0]), np.linalg.norm(J[2] - J[1]); d = wr - hip; D = min(float(np.linalg.norm(d)), (L1 + L2) * .9995); u = d / np.linalg.norm(d)
                wr = hip + u * D; ca = (L1 ** 2 + D ** 2 - L2 ** 2) / (2 * L1 * D); hgt = L1 * math.sqrt(max(0, 1 - ca * ca))
                pol = np.cross(V(0, 1, 0), u) * (1 if k == 'F' else -1); pol /= np.linalg.norm(pol)   # siku ke belakang, lutut ke depan
                kn = hip + u * L1 * ca + pol * hgt
                M[b] = T(aim(J[1] - J[0], kn - hip), J[0], hip); M[b+1] = T(aim(J[2] - J[1], wr - kn), J[1], kn); M[b+2] = T(rotY(fa), J[2], wr); b += 3
        M[21] = T(Rb @ rotY(tail), TAIL[0], ap(B, TAIL[0])); M[22] = T(Rb @ rotY(tail * 1.8), TAIL[1], ap(M[21], TAIL[1]))
        P = np.concatenate([s.p, np.ones((len(s.p), 1), np.float32)], 1); out = np.zeros_like(s.p)
        for i in range(23):
            w = s.w[:, i]; k = np.nonzero(w)[0]
            if len(k): out[k] += w[k, None] * (P[k] @ M[i][:3].T)
        s.body.data.vertices.foreach_set("co", out.ravel()); s.body.data.update()
        for o, p, bn in s.rig: o.data.vertices.foreach_set("co", (p @ M[bn][:3, :3].T + M[bn][:3, 3]).astype(np.float32).ravel()); o.data.update()
        for (o, p, sd), a in zip(s.ears, ear):
            c, s_ = math.cos(a * sd), math.sin(a * sd); Re = np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]], np.float32) @ rotY(-.12)
            r = -np.minimum(p[:, 0], 0); pp = p.copy(); pp[:, 1] += sd * .10 * r ** 2 * math.sin(a * 2.3)
            w = pp @ Re.T + V(1.93, .40 * sd, 2.86); o.data.vertices.foreach_set("co", (w @ M[2][:3, :3].T + M[2][:3, 3]).astype(np.float32).ravel()); o.data.update()
        s.M = M
    def walk(s, ph, stride=.62, amp=1.0, **kw):
        """siklus jalan gajah: urutan HL, FL, HR, FR; ph 0..1"""
        feet = {}
        for nm, off in (('HL', 0.), ('FL', .22), ('HR', .5), ('FR', .72)):
            k = nm[0]; J = LEG[k]; f = (ph + off) % 1.0
            if f < .68: t = f / .68; x = lerp(stride, -stride, t); z = 0; a = .12 * math.sin(math.pi * t) * 0 + (.30 * ss(.80, 1, t))
            else: t = (f - .68) / .32; x = lerp(-stride, stride, t * t * (3 - 2 * t)); z = .30 * math.sin(math.pi * t); a = .30 + .55 * math.sin(math.pi * t) - .42 * t
            feet[nm] = (J[2][0] + x * amp, J[2][2] + z * amp + .04 * max(0, a), a * amp)
        w = 2 * math.pi * ph; bob = -.045 + .022 * math.sin(2 * w)
        kw.setdefault('trunk', [.05 * math.sin(w), .07 * math.sin(w - .6), .09 * math.sin(w - 1.2), .10 * math.sin(w - 1.8), .10 * math.sin(w - 2.4), .1 * math.sin(w - 3)])
        kw.setdefault('ear', (.45 + .22 * math.sin(w * .5), .45 + .22 * math.sin(w * .5 + .4))); kw.setdefault('neck', .035 * math.sin(2 * w + .5)); kw.setdefault('tail', .12 * math.sin(w))
        s.pose(body=(0, .03 * math.sin(w), bob * amp), pitch=.010 * math.sin(2 * w), feet=feet, **kw)
    def kneel(s, k, **kw):
        """k 0..1: kaki depan melipat, pergelangan menyentuh tanah, lalu belakang turun"""
        a, b = ss(0, .72, k), ss(.30, 1, k)
        dz = -.90 * a * .62 - .92 * b * .38; pit = .30 * a * (1 - b * .72)
        ff = (lerp(LEG['F'][2][0], 1.22, a), lerp(LEG['F'][2][2], .24, a), 1.62 * a); hh = (lerp(LEG['H'][2][0], -1.62, b), lerp(LEG['H'][2][2], .30, b), 1.25 * b)
        kw.setdefault('trunk', [-.42 * a, -.10 * a, .30 * a, .62 * a, .70 * a, .55 * a]); kw.setdefault('neck', -.10 * a)
        s.pose(body=(.06 * a, 0, dz), pitch=pit, feet={'FL': ff, 'FR': (ff[0] - .10 * a, ff[1], ff[2]), 'HL': hh, 'HR': (hh[0] + .05 * b, hh[1], hh[2])}, **kw)
