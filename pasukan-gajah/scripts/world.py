"""Lingkungan & figuran: langit, lembah, Ka'bah sebelum renovasi Quraisy, rumah, tenda, prajurit, pengungsi, burung, debu."""
from lib import *
import random

# ---------------------------------------------------------------- langit
def sky(zen, mid, hor, sun_dir, sun_col, glow=1.0, cloud=.6, cloud_lit=(.8, .45, .25), cloud_dark=(.2, .16, .18), strength=1.0, seed=0.0):
    W = bpy.data.worlds.new("Langit"); bpy.context.scene.world = W; N = nt(W)
    d = N.n('ShaderNodeTexCoord').outputs['Generated']; X, Y, Z = N.n('ShaderNodeSeparateXYZ', {0: d}).outputs
    r = N.n('ShaderNodeValToRGB'); cr = r.color_ramp; N.put(r.inputs[0], N.m('MULTIPLY', Z, 1.0, clamp=True))
    st = [(0, hor), (.10, tuple(lerp(a, b, .45) for a, b in zip(hor, mid))), (.28, mid), (.75, zen)]
    while len(cr.elements) < 4: cr.elements.new(.5)
    for e, (p, c) in zip(cr.elements, st): e.position = p; e.color = (*c, 1)
    s = r.outputs[0]; sd = Vector(sun_dir).normalized()
    dot = N.m('MAXIMUM', N.n('ShaderNodeVectorMath', {0: d, 1: sd}, operation='DOT_PRODUCT').outputs['Value'], 0.0)
    g = N.m('ADD', N.m('MULTIPLY', N.m('POWER', dot, 9.0), .35 * glow), N.m('MULTIPLY', N.m('POWER', dot, 180.0), 1.3 * glow))
    s = N.n('ShaderNodeVectorMath', {0: s, 1: N.n('ShaderNodeVectorMath', {0: sun_col, 'Scale': g}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    h = N.m('ADD', N.m('MAXIMUM', Z, 0.0), .10); t = N.val('drift', seed)
    uv = N.n('ShaderNodeCombineXYZ', {0: N.m('ADD', N.m('DIVIDE', X, h), t), 1: N.m('DIVIDE', Y, h), 2: seed}).outputs[0]
    cn = N.noise(uv, .7, 9, .6, .4); den = N.m('MULTIPLY', N.rng(cn, .50, .74), N.m('MULTIPLY', N.rng(Z, .01, .09), cloud))
    lit = N.mix(N.rng(cn, .55, .80), (*cloud_lit, 1), (*cloud_dark, 1)); lit = N.mix(N.rng(Z, .06, .55, 0, .7), lit, (*cloud_dark, 1))
    s = N.mix(den, s, lit)
    dark = N.val('dark', 0.0); s = N.mix(dark, s, (.030, .027, .030, 1))
    N.n('ShaderNodeOutputWorld', {'Surface': N.n('ShaderNodeBackground', {'Color': s, 'Strength': strength}).outputs[0]}); return W
def sun(direction, energy, col, angle=1.2, name="Matahari", shadow=True):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = energy; l.color = col; l.angle = math.radians(angle); l.use_shadow = shadow
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (-Vector(direction)).to_track_quat('-Z', 'Y').to_euler(); return o

# ---------------------------------------------------------------- tanah
def ground_mat(name="Tanah", a=(.20, .135, .085), b=(.36, .255, .165), rock=(.085, .066, .054)):
    m = bpy.data.materials.new(name); N = nt(m); p = N.pos()
    n1, n2, n3 = N.noise(p, .22, 8, .62), N.noise(p, 2.2, 8, .7), N.noise(p, 22, 5, .7)
    peb = N.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 9.0}); pd = N.rng(peb.outputs['Distance'], .42, .12); pb = N.rng(N.n('ShaderNodeSeparateColor', {0: peb.outputs['Color']}).outputs[0], .62, .72); pm = N.m('MULTIPLY', pd, pb)
    c = N.mix(N.rng(n1, .3, .7), (*a, 1), (*b, 1)); c = N.mix(N.rng(n2, .42, .72, 0, .55), c, (*[x * .55 for x in a], 1)); c = N.mix(N.m('MULTIPLY', pm, .35), c, (*[x * 1.6 for x in rock], 1))
    sl = N.n('ShaderNodeSeparateXYZ', {0: N.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    st = N.noise(N.scale(p, (.55, .55, 1.0)), .5, 9, .72); rc = N.mix(N.rng(st, .3, .7), (*[x * .55 for x in rock], 1), (*[x * 2.0 for x in rock], 1))
    rk = N.rng(N.m('ADD', sl, N.m('MULTIPLY', N.m('SUBTRACT', n2, .5), .25)), .90, .76); c = N.mix(rk, c, rc)
    h = N.m('ADD', N.m('ADD', N.m('MULTIPLY', n2, .5), N.m('MULTIPLY', n3, .10)), N.m('ADD', N.m('MULTIPLY', pm, .28), N.m('MULTIPLY', N.m('MULTIPLY', st, rk), 2.2)))
    d = N.n('ShaderNodeCameraData').outputs['View Distance']
    b_ = N.n('ShaderNodeBump', {'Height': h, 'Strength': N.rng(d, 10, 250, .85, .35), 'Distance': .16}).outputs[0]
    finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .93, 'Specular IOR Level': .2, 'Normal': b_}).outputs[0]); return m
def grid(name, x0, x1, y0, y1, nx, ny, zf, mat, warp=1.0):
    u, v = np.linspace(-1, 1, nx), np.linspace(0, 1, ny); cx, hx = (x0 + x1) / 2, (x1 - x0) / 2
    xs = cx + hx * np.sign(u) * np.abs(u) ** warp; ys = y0 + (y1 - y0) * v ** warp
    X, Y = np.meshgrid(xs, ys); Z = zf(X, Y); g = np.arange(nx * ny).reshape(ny, nx)
    return mk(name, np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4), mat)
def plain_z(X, Y): return .10 * (fbm(np.stack([X * .35, Y * .35, 0 * X], -1), 4) - .5) + .9 * (fbm(np.stack([X * .025 + 3, Y * .025, 0 * X], -1), 3) - .5)
def rock_mesh(k, sub=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object; p = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", p); p = p.reshape(-1, 3)
    d = .62 + .75 * ridged(p * .8 + 13 * k, 4) + .10 * fbm(p * 5 + k, 3); p = p * d[:, None] * V(1.2, 1, .75); o.data.vertices.foreach_set("co", p.ravel())
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool)); me = o.data; bpy.data.objects.remove(o); return me
def scatter_rocks(zf, n, area, sizes, mat, seed=1, avoid=None):
    r = random.Random(seed); ms = [rock_mesh(k) for k in range(5)]
    for m in ms: m.materials.append(mat)
    for i in range(n):
        x, y = r.uniform(*area[0]), r.uniform(*area[1])
        if avoid and avoid(x, y): continue
        s = sizes[0] * (sizes[1] / sizes[0]) ** (r.random() ** 2.2); z = float(zf(np.array([[x]]), np.array([[y]]))[0, 0])
        inst("Batu", ms[i % 5], (x, y, z + s * .1), (r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 6.3)), s)
def shrub_mesh(seed=1):
    """semak duri gurun: ranting tipis bercabang"""
    r = np.random.default_rng(seed); P, F = [], []
    def tw(a, d, L, w, dep):
        pts = [a];
        for _ in range(4): d = d + r.normal(0, .22, 3); d /= np.linalg.norm(d); pts.append(pts[-1] + d * L / 4)
        s = np.cross(d, (0.1, .2, 1)); s /= np.linalg.norm(s) + 1e-6; u = np.cross(d, s)
        for i, q in enumerate(pts):
            ww = w * (1 - .16 * i); P.extend([q + s * ww, q - s * ww * .5 + u * ww * .87, q - s * ww * .5 - u * ww * .87])
        b = len(P) - 15
        for i in range(4):
            for k in range(3): F.append([b+3*i+k, b+3*i+(k+1) % 3, b+3*i+3+(k+1) % 3, b+3*i+3+k])
        if dep:
            for _ in range(4): tw(pts[r.integers(1, 5)], d + r.normal(0, .8, 3), L * .62, w * .55, dep - 1)
    for _ in range(11): tw(np.zeros(3), r.normal(0, 1, 3) * (1, 1, .3) + (0, 0, .9), .42, .010, 3)
    o = mk("s", np.array(P), np.array(F)); me = o.data; bpy.data.objects.remove(o); return me

# ---------------------------------------------------------------- lembah Makkah
def valley_z(X, Y):
    """lembah sempit memanjang +Y, diapit bukit batu; Ka'bah di (0,0)"""
    p = np.stack([X * .011, Y * .011, 0 * X], -1); c = 14 * np.sin(Y * .010 + .5); w = np.abs(X - c) / (62 + 16 * np.sin(Y * .021))
    up = np.clip(w - .72, 0, 3); far = np.clip((Y - 170) / 260, 0, 1)
    hill = (up ** 1.15) * (34 + 62 * ridged(p + 4, 6)) + 30 * far * ridged(p * 1.3 + 9, 6) * np.clip(1.3 - .3 * w, 0, 1)
    r = ridged(np.stack([X * .05, Y * .05, 0 * X], -1) + 2, 5) * 7 * np.clip(up * 2.2, 0, 1)
    return hill + r + .25 * (fbm(np.stack([X * .2, Y * .2, 0 * X], -1), 4) - .5) * 2

# ---------------------------------------------------------------- batu susun
def masonry(L, H, th, seed, course=(.26, .50), gap=.018, door=None, top_jag=.10):
    """dinding batu kasar: tiap batu mesh sendiri. Bidang XZ, x -L/2..L/2; door=(x0,x1,h) dikosongkan"""
    r = np.random.default_rng(seed); P, F, C = [], [], []; z = 0.0; n = 9
    g1 = np.linspace(-1, 1, n)
    while z < H - .08:
        h = min(r.uniform(*course), H - z); x = -L / 2 - r.uniform(0, .25)
        while x < L / 2:
            w = r.uniform(.38, .95) * (h / .36) ** .5; x1 = min(x + w, L / 2); x0 = max(x, -L / 2); x += w
            if x1 - x0 < .10: continue
            if door and z < door[2] and x1 > door[0] and x0 < door[1]:
                if x0 < door[0] - .1: x1 = door[0]
                elif x1 > door[1] + .1: x0 = door[1]
                else: continue
            hz = h - (r.uniform(0, top_jag) if z + h > H - .1 else 0); a, b = (x1 - x0) / 2 - gap / 2, hz / 2 - gap / 2; U, W_ = np.meshgrid(g1, g1); e = .07
            k = 7.0; rr = (np.abs(U) ** k + np.abs(W_) ** k) ** (1 / k); s_ = np.maximum(np.abs(U), np.abs(W_)) / np.maximum(rr, 1e-6)
            px, pz = U * s_ * a, W_ * s_ * b; edge = np.clip((1 - np.maximum(np.abs(U), np.abs(W_))) * 4, 0, 1) ** .5
            q = np.stack([px * 3 + r.uniform(0, 50), pz * 3, 0 * px], -1); y = edge * (e + .07 * fbm(q, 4)) + r.uniform(-.025, .035)
            tilt = r.normal(0, .02); cx, cz = (x0 + x1) / 2, z + hz / 2
            for sgn in (-1, 1):
                b0 = len(P) * n * n; pts = np.stack([cx + px + tilt * pz, sgn * (th / 2 + y), cz + pz - tilt * px], -1).reshape(-1, 3); P.append(pts); C.append(np.full(n * n, r.random()))
                g = np.arange(n * n).reshape(n, n) + b0; f = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4); F.append(f if sgn < 0 else f[:, ::-1])
        z += h
    return np.concatenate(P), np.concatenate(F), np.concatenate(C)
def stone_mat(name="BatuDinding", c1=(.13, .105, .085), c2=(.30, .245, .19)):
    m = bpy.data.materials.new(name); N = nt(m); v = N.obj(); t = N.attr("tone"); a, b = N.noise(v, 4, 8, .65), N.noise(v, 26, 6, .7)
    c = N.mix(t, (*c1, 1), (*c2, 1)); c = N.mix(N.rng(a, .4, .75, 0, .6), c, (*[x * .5 for x in c1], 1)); c = N.mix(N.rng(b, .5, .8, 0, .4), c, (.42, .34, .25, 1))
    finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .9, 'Normal': N.n('ShaderNodeBump', {'Height': N.m('ADD', a, N.m('MULTIPLY', b, .5)), 'Strength': .7, 'Distance': .03}).outputs[0]}).outputs[0]); return m
def box(p0, p1):
    x0, y0, z0 = p0; x1, y1, z1 = p1
    return np.array([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)], np.float32), np.array([(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def bevel_box(name, p0, p1, mat, w=.012, parent=None):
    o = mk(name, *box(p0, p1), mat, smooth=False); b = o.modifiers.new("b", 'BEVEL'); b.width = w; b.segments = 2; o.parent = parent; return o
def cloth_mat(name, c1, c2, stripe=None):
    m = bpy.data.materials.new(name); N = nt(m); v = N.obj(); X, Y, Z = N.n('ShaderNodeSeparateXYZ', {0: v}).outputs; a, b = N.noise(v, 1.6, 7), N.noise(v, 34, 4)
    c = N.mix(N.rng(a, .3, .7), (*c1, 1), (*c2, 1))
    if stripe: c = N.mix(N.m('MULTIPLY', N.rng(N.m('SINE', N.m('MULTIPLY', N.m('ADD', X, Y), 9.0)), .45, .85), .38), c, (*stripe, 1))
    wv = N.m('ADD', N.m('SINE', N.m('MULTIPLY', N.m('ADD', X, Y), 900.0)), N.m('SINE', N.m('MULTIPLY', Z, 900.0)))
    h = N.m('ADD', N.m('MULTIPLY', wv, .05), b); finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .95, 'Sheen Weight': .06, 'Normal': N.n('ShaderNodeBump', {'Height': h, 'Strength': .35, 'Distance': .006}).outputs[0]}).outputs[0]); return m
def wood_mat(name="Kayu", c1=(.055, .030, .016), c2=(.17, .10, .055), axis=(9, 9, .7)):
    return simple_mat(name, c1, c2, 2.6, .8, .7, .012, stretch=axis)
KH, KX, KY = 4.5, 10.2, 11.6                                             # tinggi & denah Ka'bah (m)
def kaaba(mat=None, cloth=True):
    """dinding batu kasar tanpa atap, denah agak trapesium, pintu dua daun setinggi tanah di sisi -Y"""
    root = bpy.data.objects.new("Kabah", None); bpy.context.scene.collection.objects.link(root); mat = mat or stone_mat()
    c = [(-KX/2, -KY/2), (KX/2 + .5, -KY/2 + .2), (KX/2, KY/2), (-KX/2 - .3, KY/2 - .3)]
    for i in range(4):
        a, b = np.array(c[i]), np.array(c[(i + 1) % 4]); L = float(np.linalg.norm(b - a)); an = math.atan2(*(b - a)[::-1])
        p, f, t = masonry(L + .8, KH, .80, 20 + i, door=(2.0, 3.9, 2.45) if i == 0 else None); o = mk("Dinding", p, f, mat); attr(o, "tone", t); mid = (a + b) / 2; o.location = (*mid, 0); o.rotation_euler = (0, 0, an); o.parent = root
        bx = [(-L/2, 2.0), (3.9, L/2)] if i == 0 else [(-L/2, L/2)]
        for x0, x1 in bx: q = mk("Inti", *box((x0, -.38, 0), (x1, .38, KH - .22)), mat, smooth=False); attr(q, "tone", np.zeros(8)); q.location = o.location; q.rotation_euler = o.rotation_euler; q.parent = root
        if i == 0:
            q = mk("IntiAtasPintu", *box((2.0, -.38, 2.6), (3.9, .38, KH - .22)), mat, smooth=False); attr(q, "tone", np.zeros(8)); q.location = o.location; q.rotation_euler = o.rotation_euler; q.parent = root
            wd = wood_mat(); fr = bpy.data.objects.new("Pintu", None); bpy.context.scene.collection.objects.link(fr); fr.location = o.location; fr.rotation_euler = o.rotation_euler; fr.parent = root; root["pintu"] = fr.name
            bevel_box("Belakang", (1.95, -.20, .0), (3.95, -.12, 2.42), wd, .002, fr)
            bevel_box("Ambang", (1.7, -.52, 2.40), (4.2, .42, 2.66), wd, .03, fr)
            for s_, x0 in enumerate((2.0, 2.96)):
                for k in range(4): bevel_box("Papan", (x0 + k * .235, -.30 + .006 * (k % 2), .04), (x0 + k * .235 + .228, -.22, 2.40), wd, .008, fr)
                for z0 in (.45, 1.95): bevel_box("Palang", (x0 + .02, -.345, z0), (x0 + .92, -.29, z0 + .13), wd, .010, fr)
    if cloth:                                                            # kain longgar tergantung dari puncak dinding, tidak menutup penuh
        cm = cloth_mat("KainPenutup", (.17, .125, .080), (.27, .205, .135), (.105, .050, .035))
        for i in range(4):
            a, b = np.array(c[i]), np.array(c[(i + 1) % 4]); L = float(np.linalg.norm(b - a)); an = math.atan2(*(b - a)[::-1]); nx, nz = 220, 70
            rs = np.random.default_rng(i); x = np.linspace(-L/2 - .3, (1.6 if i == 0 else L/2 + .3), nx); low = 1.5 + .35 * np.sin(x * .9 + i) + .25 * (fbm(np.stack([x * 2, 0 * x, 0 * x + i], -1), 3) - .5); v = np.linspace(0, 1, nz)[:, None]
            Z = KH + .02 - v * (KH - low); X = np.broadcast_to(x, Z.shape); fo = np.clip(fbm(np.stack([x * 1.5 + 9 * i, 0 * x, 0 * x], -1), 3) * 1.5 - .25, 0, 1) + .22 * np.sin(x * 6.5 + 4 * np.sin(x * .8 + i)); Yc = -.65 - .16 * fo * (v ** .6) - .06 * (fbm(np.stack([X * 1.5, Z * 1.2, 0 * X], -1), 4) - .5)
            g = np.arange(nx * nz).reshape(nz, nx); o = mk("Kain", np.stack([X, Yc, Z], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4), cm); o.location = (*((a + b) / 2), 0); o.rotation_euler = (0, 0, an); o.parent = root
            q = mk("LipatAtas", *box((x[0], -.62, KH - .02), (x[-1], .30, KH + .05)), cm, smooth=True); q.location = o.location; q.rotation_euler = o.rotation_euler; q.parent = root
    return root
def house_meshes(mat):
    out = []
    for k in range(4):
        r = random.Random(k); L, W_, H = r.uniform(4, 6.5), r.uniform(3.2, 4.6), r.uniform(2.3, 3.0); P, F, T, n = [], [], [], 0
        for i, (dx, dy, an, l) in enumerate(((0, -W_/2, 0, L), (L/2, 0, math.pi/2, W_), (0, W_/2, math.pi, L), (-L/2, 0, -math.pi/2, W_))):
            p, f, t = masonry(l + .4, H, .45, 60 + 7 * k + i, (.2, .36), door=(-.45, .45, 1.8) if i == 0 else None); ca, sa = math.cos(an), math.sin(an)
            q = np.c_[p[:, 0] * ca - p[:, 1] * sa + dx, p[:, 0] * sa + p[:, 1] * ca + dy, p[:, 2]]; P.append(q); F.append(f + n); T.append(t); n += len(q)
        for b in (((-L/2, -W_/2, H - .22), (L/2, W_/2, H - .04)), ((-L/2 + .15, -W_/2 + .15, 0), (L/2 - .15, W_/2 - .15, .02))): p, f = box(*b); P.append(p); F.append(f + n); T.append(np.full(8, .3)); n += 8
        o = mk("Rumah", np.concatenate(P), np.concatenate(F), mat); attr(o, "tone", np.concatenate(T)); out.append(o.data); bpy.data.objects.remove(o)
    return out
def tent_mesh(mat):
    nx, ny = 90, 50; x, y = np.meshgrid(np.linspace(-3, 3, nx), np.linspace(-1.9, 1.9, ny)); p = np.exp(-((np.abs(x) - 1.7) / .55) ** 2) * .35
    ya = np.abs(y) / 1.9; z = (1.55 + .75 * np.exp(-((np.abs(x) - 1.6) / .6) ** 2) - .9 * np.clip(np.abs(x) - 2.1, 0, 1)) * (1 - ya) ** 1.15 + .05 * (fbm(np.stack([x * 2, y * 2, 0 * x], -1), 3) - .5); z = np.maximum(z, .05); g = np.arange(nx * ny).reshape(ny, nx)
    o = mk("Tenda", np.stack([x, y, z], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4), mat); me = o.data; bpy.data.objects.remove(o); return me

# ---------------------------------------------------------------- manusia (SDF, 1,72 m, menghadap +X)
def human(ph=0.0, kind="soldier", h=.017, walk=1.0, seed=0, raise_arm=False):
    """badan+kain dari SDF; ph 0..1 fase langkah. Wajah tidak didetailkan."""
    f = os.path.join(CACHE, f"hum_{kind}_{seed}_{int(ph*100)}_{int(walk*10)}_{int(raise_arm)}.npz")
    if os.path.exists(f): z = np.load(f); return z['p'], z['q'], z['part']
    s = SDF((-.75, -.62, -.02), (.85, .62, 2.05 if not raise_arm else 2.3), h); w = 2 * math.pi * ph; c = lambda a, b, r1, r2, sq=1.0: s.cone(a, b, r1, r2, sq); L = []
    def leg(sd, p):
        sw = math.sin(p) * .30 * walk; lift = max(0, math.cos(p)) * .13 * walk; hip = V(0, .095 * sd, .93); an = V(sw, .10 * sd, .085 + lift); kn = (hip + an) / 2 + V(.06 + .10 * max(0, math.cos(p)) * walk, 0, .02)
        d = s.smin(c(hip, kn, .085, .058), c(kn, an, .056, .036), .03); return s.smin(d, c(an + V(-.04, 0, -.045), an + V(.15, .01 * sd, -.055), .036, .030), .03), an
    l1, a1 = leg(1, w); l2, a2 = leg(-1, w + math.pi); skin = np.minimum(l1, l2)
    head = s.smin(s.ell((.02, 0, 1.60), (.095, .075, .118)), c((0, 0, 1.40), (.01, 0, 1.52), .055, .052), .04); head = s.smin(head, s.ell((.105, 0, 1.585), (.022, .016, .026)), .02)
    arms = []
    for sd, p in ((1, w + math.pi), (-1, w))[:1 if seed == 99 else 2]:
        sh = V(0, .19 * sd, 1.36); sw = math.sin(p) * .22 * walk
        if kind == "soldier": el, ha = (V(.05, .30 * sd, 1.12), V(.30, .27 * sd, 1.16)) if sd < 0 else (V(.02, .30 * sd, 1.10), V(.27, .22 * sd, 1.10))
        else: el = sh + V(sw * .6 - .03, .05 * sd, -.27); ha = el + V(.10 + sw * .5, .0, -.24)
        if raise_arm: el = sh + V(.12, .10 * sd, .16); ha = el + V(.02, -.06 * sd, .26)
        arms.append((sh, el, ha))
    sk2 = 9.
    for sh, el, ha in arms: sk2 = np.minimum(sk2, s.smin(c(el, ha, .040, .028), s.ell(ha + V(.03, 0, 0), (.055, .025, .045)), .02))
    skin = np.minimum(np.minimum(skin, head), sk2)
    tor = s.smin(s.ell((0, 0, 1.22), (.135, .195, .24)), s.ell((0, 0, .98), (.135, .175, .17)), .08)
    for sh, el, ha in arms: tor = s.smin(tor, c(sh, el + (ha - el) * .2, .078, .075 if kind != "soldier" else .062), .05)
    k1, k2 = a1 * V(1, 1, 0), a2 * V(1, 1, 0); hem = {'soldier': .52, 'robe': .10, 'woman': .05, 'child': .3}[kind]
    m = lambda a: V(a[0] * (1 - hem) * .85, a[1] * 1.1, hem); fl = .115 if kind == "soldier" else .165
    sk = s.smin(c((0, .05, 1.0), m(k1), .135, fl), c((0, -.05, 1.0), m(k2), .135, fl), .14); sk = np.maximum(sk, hem - s.Z)
    th = np.arctan2(s.Y, s.X); fold = .013 * np.sin(th * 11 + 3 * np.sin(s.Z * 4 + seed) + seed) * np.clip((1.15 - s.Z) * 1.6, 0, 1); gar = s.smin(tor, sk, .07) + fold + .006 * np.sin(s.Z * 32 + 5 * s.Y + 4 * s.X)
    if kind in ("robe", "woman"):                                        # selubung kepala & jubah
        ve = s.ell((-.015, 0, 1.615), (.125, .108, .140)); ve = s.smin(ve, c((-.05, 0, 1.50), (-.08, 0, 1.25), .12, .19), .08); ve = np.maximum(ve, -(s.ell((.12, 0, 1.585), (.085, .060, .092)))); gar = s.smin(gar, ve + .008 * np.sin(th * 9 + s.Z * 14), .04)
    else: gar = np.minimum(gar, np.maximum(s.ell((.0, 0, 1.645), (.115, .094, .105)), 1.625 - s.Z) + .006 * np.sin(s.Z * 95 + 3 * th))    # ikat kepala
    s.d = np.minimum(skin, gar); p, q = s.mesh(); ix = tuple(np.clip(np.round((p - s.lo) / s.h).astype(int), 0, np.array(s.d.shape) - 1).T); part = (gar[ix] < skin[ix]).astype(np.float32)
    np.savez_compressed(f, p=p, q=q, part=part); return p, q, part
def human_mat(name, cl1, cl2, skin=(.075, .036, .020)):
    m = bpy.data.materials.new(name); N = nt(m); v = N.obj(); a, b = N.noise(v, 5, 6), N.noise(v, 45, 4); rnd = N.n('ShaderNodeObjectInfo').outputs['Random']
    c = N.mix(rnd, (*cl1, 1), (*cl2, 1)); c = N.mix(N.rng(a, .4, .75, 0, .5), c, (*[x * .5 for x in cl1], 1)); z = N.n('ShaderNodeSeparateXYZ', {0: v}).outputs[2]; c = N.mix(N.m('MULTIPLY', N.rng(z, .55, .05), .6), c, (.30, .21, .13, 1)); c = N.mix(N.rng(N.attr("part"), .4, .6), (*skin, 1), c)
    finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .85, 'Normal': N.n('ShaderNodeBump', {'Height': N.m('ADD', a, N.m('MULTIPLY', b, .4)), 'Strength': .4, 'Distance': .012}).outputs[0]}).outputs[0]); return m
def tube(a, b, ra, rb, n=10):
    a, b = V(*a), V(*b); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, V(.3, 1, .2)); s /= np.linalg.norm(s); u = np.cross(d, s); t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = np.cos(t)[:, None] * s + np.sin(t)[:, None] * u; P = np.concatenate([a + ring * ra, b + ring * rb]); i = np.arange(n); j = (i + 1) % n; return P, np.stack([i, j, j + n, i + n], 1)
def joinp(L):
    P, F, T, n = [], [], [], 0
    for p, f, t in L: P.append(p); F.append(np.asarray(f) + n); T.append(np.full(len(p), t)); n += len(p)
    return np.concatenate(P), np.concatenate(F), np.concatenate(T)
def spear(L=2.5):
    b = np.array([(0,0,L-.02),(.032,0,L+.09),(0,.007,L+.09),(-.032,0,L+.09),(0,-.007,L+.09),(0,0,L+.34)], np.float32)
    return joinp([(*tube((0,0,0),(0,0,L),.015,.012), 0.), (b, [(0,1,2,2),(0,2,3,3),(0,3,4,4),(0,4,1,1),(5,2,1,1),(5,3,2,2),(5,4,3,3),(5,1,4,4)], 1.)])
def fix_quads(p, f):
    """pecah quad merosot (segitiga) menjadi quad sah"""
    return p, f
def shield_mesh(R=.36):
    r = np.linspace(0.001, 1, 22); t = np.linspace(0, 2*np.pi, 56, endpoint=False); Rr, T = np.meshgrid(r, t, indexing='ij'); x = .13 * (1 - Rr ** 2) + .026 * np.exp(-(Rr / .20) ** 4) + .02 * np.exp(-((Rr - .95) / .05) ** 2)
    g = np.arange(22*56).reshape(22, 56); n1 = np.roll(g, -1, 1); F = np.stack([g[:-1], g[1:], n1[1:], n1[:-1]], -1).reshape(-1, 4); return np.stack([x, Rr * np.cos(T) * R, Rr * np.sin(T) * R], -1).reshape(-1, 3), F
def gear_mat():
    m = bpy.data.materials.new("Tombak"); N = nt(m); v = N.obj(); a = N.noise(N.scale(v, (1, 1, .1)), 40, 4); t = N.attr("tone"); c = N.mix(t, N.mix(a, (.07, .04, .02, 1), (.17, .11, .06, 1)), (.30, .29, .28, 1))
    finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Metallic': N.m('MULTIPLY', t, .9), 'Roughness': N.m('SUBTRACT', .8, N.m('MULTIPLY', t, .42))}).outputs[0]); return m
class Army:
    """barisan prajurit; tiap fase langkah satu mesh, dipertukarkan per frame"""
    PH = 50
    def __init__(s, spots, seed=1, standing=False, lod=.022):
        mt = human_mat("Prajurit", (.20, .15, .10), (.36, .29, .20)); s.me = []; sp, sf, st = spear(); g = gear_mat(); s.standing = standing
        tri = bpy.data.meshes.new("Tombak"); tri.from_pydata(sp.tolist(), [], [tuple(dict.fromkeys(map(int, f))) for f in sf]); a = tri.attributes.new("tone", 'FLOAT', 'POINT'); a.data.foreach_set("value", st.astype(np.float32)); tri.materials.append(g); s.sp = tri
        shp, shf = shield_mesh(); o = mk("Perisai", shp, shf, simple_mat("KulitPerisai", (.085, .045, .024), (.19, .11, .06), 7, .75, .6, .01)); so = o.modifiers.new("t", 'SOLIDIFY'); so.thickness = .012; s.sh = o.data; bpy.data.objects.remove(o)
        for k in range(s.PH if not standing else 1):
            p, q, pt = human(k / s.PH, "soldier", lod, 0. if standing else 1.); o = mk("Prajurit", p, q, mt); attr(o, "part", pt); s.me.append(o.data); bpy.data.objects.remove(o)
        r = random.Random(seed); s.u = []
        for x, y, z, rz in spots:
            e = bpy.data.objects.new("Regu", None); bpy.context.scene.collection.objects.link(e); k = r.uniform(.94, 1.07); e.scale = (k,) * 3; e.location = (x, y, z); e.rotation_euler = (0, 0, rz + r.uniform(-.08, .08)); b = inst("Prajurit", s.me[0]); b.parent = e
            t = inst("Tombak", s.sp, (.30, -.27, .02), (r.uniform(-.06, .06), r.uniform(-.03, .12), 0)); t.parent = e; sh = None
            if r.random() < .72: sh = inst("Perisai", s.sh, (.30, .27, 1.08), (0, 0, r.uniform(.2, .7))); sh.parent = e
            s.u.append(dict(e=e, b=b, t=t, sh=sh, ph=r.random(), z=z, x=x, y=y, k=k, tr=t.rotation_euler.copy()))
    def step(s, t, speed=1.25, zf=None):
        for u in s.u:
            ph = (u['ph'] + t * speed / 1.25 * .92) % 1;
            if not s.standing: u['b'].data = s.me[int(ph * s.PH) % s.PH]
            a = u['e'].rotation_euler.z; x, y = u['x'] + math.cos(a) * speed * t, u['y'] + math.sin(a) * speed * t; z = float(zf(np.array([[x]]), np.array([[y]]))[0, 0]) if zf else u['z']
            u['e'].location = (x, y, z + .025 * abs(math.sin(2 * math.pi * ph))); u['t'].rotation_euler.y = u['tr'].y + .03 * math.sin(4 * math.pi * ph)

# ---------------------------------------------------------------- burung (seperti layang-layang/bangau kecil)
def bird_mesh(flap, lod=1):
    """sayap runcing, ekor bercabang; menghadap +X, rentang ±1; flap radian"""
    P, F, n = [], [], 0
    t = np.linspace(0, 1, 18); r = .075 * np.sin(np.pi * t ** .62) ** .8 + .004; a = np.linspace(0, 2*np.pi, 14, endpoint=False); x = .36 - .74 * t
    b = np.stack([np.repeat(x, 14), (r[:, None] * np.cos(a)).ravel(), (r[:, None] * np.sin(a) * .92).ravel()], 1); g = np.arange(18*14).reshape(18, 14); g1 = np.roll(g, -1, 1); P.append(b); F.append(np.stack([g[:-1], g[1:], g1[1:], g1[:-1]], -1).reshape(-1, 4)); n += len(b)
    for sd in (1, -1):
        u = np.linspace(0, 1, 26); v = np.linspace(0, 1, 9); U, W_ = np.meshgrid(u, v, indexing='ij'); le = .16 + .10 * np.sin(U * 2.2) - .34 * U ** 2.2; ch = .27 * (1 - U) ** .55 + .035 * (1 - U); fe = .030 * np.abs(np.sin(U * 34)) * W_ ** 6 * (U > .25)
        X = le - ch * W_ - fe; ang = flap * (.55 + .75 * U) - .35 * max(0, -flap) * U; dy = np.cumsum(np.cos(ang[:, :1]), 0) / 26; dz = np.cumsum(np.sin(ang[:, :1]), 0) / 26; Y, Z = np.broadcast_to(dy, U.shape) * sd, np.broadcast_to(dz, U.shape) + .035 * np.sin(np.pi * W_) * (1 - U) + .03
        g = np.arange(26*9).reshape(26, 9); f = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4); P.append(np.stack([X, Y, Z], -1).reshape(-1, 3)); F.append((f if sd < 0 else f[:, ::-1]) + n); n += 234
        q = np.array([(-.30, 0, .01), (-.34, .055 * sd, .01), (-.74, .17 * sd, .0), (-.50, .035 * sd, 0)]); P.append(q); F.append(np.array([[0, 1, 2, 3]]) + n); n += 4
    q = np.array([(.35, .018, .012), (.35, -.018, .012), (.47, -.002, -.012), (.47, .002, -.012)]); P.append(q); F.append(np.array([[0, 1, 2, 3]]) + n); return np.concatenate(P), np.concatenate(F)
def bird_mat():
    m = bpy.data.materials.new("Burung"); N = nt(m); v = N.obj(); X, Y, Z = N.n('ShaderNodeSeparateXYZ', {0: v}).outputs; ay = N.m('ABSOLUTE', Y); fea = N.m('SINE', N.m('MULTIPLY', ay, 105.0)); a = N.noise(N.scale(v, (3, 14, 3)), 4, 5)
    c = N.mix(a, (.016, .014, .016, 1), (.055, .045, .042, 1)); c = N.mix(N.m('MULTIPLY', N.rng(ay, .07, .05), N.rng(Z, .01, -.03)), c, (.32, .25, .19, 1)); c = N.mix(N.m('MULTIPLY', N.m('MULTIPLY', N.rng(fea, .5, 1.0), N.rng(ay, .2, .35)), .6), c, (.005, .005, .006, 1))
    b = N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .55, 'Normal': N.n('ShaderNodeBump', {'Height': N.m('ADD', a, N.m('MULTIPLY', fea, .3)), 'Strength': .5, 'Distance': .01}).outputs[0]}).outputs[0]
    b = N.n('ShaderNodeMixShader', {0: .16, 1: b, 2: N.n('ShaderNodeBsdfTranslucent', {'Color': (.35, .20, .12, 1)}).outputs[0]}).outputs[0]; finish(N, b); return m
class Flock:
    """banyak burung; 48 fase kepak, posisi per frame dari fungsi path(i,t)->(x,y,z,yaw,bank)"""
    def __init__(s, n, size=(.22, .30), seed=4):
        m = bird_mat(); s.me = []; r = random.Random(seed)
        for k in range(48):
            a = 2 * math.pi * k / 48; p, f = bird_mesh(.12 + .62 * math.sin(a)); o = mk("Burung", p, f, m); s.me.append(o.data); bpy.data.objects.remove(o)
        s.o = [inst("Burung", s.me[0], sc=r.uniform(*size)) for _ in range(n)]; s.ph = [r.random() for _ in range(n)]; s.fr = [r.uniform(3.6, 4.8) for _ in range(n)]
    def step(s, t, path):
        for i, o in enumerate(s.o):
            x, y, z, yaw, pitch, bank = path(i, t); o.location = (x, y, z); o.rotation_euler = (bank, pitch, yaw); o.data = s.me[int(((s.ph[i] + t * s.fr[i]) % 1) * 48) % 48]

# ---------------------------------------------------------------- debu: lembar lembut menghadap kamera
def dust_mat(name, col, dens):
    m = bpy.data.materials.new(name); m.surface_render_method = 'BLENDED'; N = nt(m); uv = N.n('ShaderNodeTexCoord').outputs['Generated']; inf = N.n('ShaderNodeObjectInfo'); c = N.n('ShaderNodeVectorMath', {0: uv, 1: (.5, .5, 0)}, operation='SUBTRACT').outputs[0]; x, y, _ = N.n('ShaderNodeSeparateXYZ', {0: c}).outputs
    d = N.m('SQRT', N.m('ADD', N.m('POWER', N.m('ABSOLUTE', x), 2.0), N.m('POWER', N.m('ABSOLUTE', y), 2.0)))
    off = N.n('ShaderNodeCombineXYZ', {0: N.m('MULTIPLY', inf.outputs['Random'], 40.0), 1: 0.0, 2: N.val('churn', 0.)}).outputs[0]; q = N.n('ShaderNodeVectorMath', {0: N.scale(uv, (1, 1, 0)), 1: off}, operation='ADD').outputs[0]
    n = N.noise(q, 2.6, 8, .62, .5); a = N.m('MULTIPLY', N.rng(N.m('ADD', d, N.m('MULTIPLY', N.m('SUBTRACT', .5, n), .55)), .47, .10), N.rng(n, .25, .72)); a = N.m('MULTIPLY', N.m('MULTIPLY', a, dens), N.n('ShaderNodeSeparateColor', {0: inf.outputs['Color']}).outputs[0], clamp=True); a = N.m('MULTIPLY', a, N.rng(N.n('ShaderNodeSeparateXYZ', {0: N.pos()}).outputs[2], 0, .40))   # memudar di tanah, tanpa garis potong
    sh = N.mix(N.rng(n, .3, .75), (*[k * .62 for k in col], 1), (*col, 1)); N.n('ShaderNodeOutputMaterial', {'Surface': N.n('ShaderNodeMixShader', {0: a, 1: N.n('ShaderNodeBsdfTransparent').outputs[0], 2: N.n('ShaderNodeEmission', {'Color': sh, 'Strength': 1.0}).outputs[0]}).outputs[0]}); return m
class Dust:
    def __init__(s, n, mat):
        me = bpy.data.meshes.new("Debu"); me.from_pydata([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mat); s.mat = mat; s.o = [inst("Debu", me) for _ in range(n)]
        for o in s.o: o.visible_shadow = False
    def step(s, t, fn, cam):
        s.mat.node_tree.nodes['churn'].outputs[0].default_value = t * .22; q = cam.rotation_euler
        for i, o in enumerate(s.o):
            r = fn(i, t)
            if r is None or r[4] <= .01: o.hide_render = True; continue
            o.hide_render = False; o.location = r[:3]; o.scale = (r[3] * 1.35, r[3], 1); o.rotation_euler = q; o.color = (r[4], 1, 1, 1)
class Grit:
    """kerikil/tetes tanah terlempar: satu mesh, posisi balistik"""
    def __init__(s, n, mat, size=(.008, .035), seed=3):
        r = np.random.default_rng(seed); s.n = n; base = np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)], np.float32); s.b = base[None] * (r.uniform(size[0], size[1], n) * r.uniform(.4, 1, n))[:, None, None] * r.uniform(.45, 1.5, (n, 6, 1)) + r.uniform(-.35, .35, (n, 6, 3)) * r.uniform(size[0], size[1], (n, 1, 1)); f = [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]; me = bpy.data.meshes.new("Kerikil")
        me.from_pydata([(0, 0, 0)] * (n * 6), [], [tuple(i + 6 * k for i in q) for k in range(n) for q in f]); me.materials.append(mat); s.o = bpy.data.objects.new("Kerikil", me); bpy.context.scene.collection.objects.link(s.o); s.r = r
    def set(s, P, show=None):
        q = s.b * (1 if show is None else show[:, None, None]) + P[:, None]; s.o.data.vertices.foreach_set("co", q.astype(np.float32).ravel()); s.o.data.update()
