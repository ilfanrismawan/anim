"""Shot Pasukan Gajah. blender -b --factory-startup -P shots.py -- --shot S01 [--frames 1,150] [--scale 40] [--samples 8] --out DIR"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.append(r"D:\Anim\.agents\skills\educational-3d-director\scripts")
from lib import *
import world as w, random, compose_camera as cc
from world import *
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV else d
FPS = 60; DUR = {'S01': 5, 'S02': 6, 'S03': 5, 'S04': 7, 'S05': 5, 'S06A': 3.5, 'S06B': 3.5, 'S07': 5, 'A': 4, 'B1': 2.6, 'B2': 2, 'B3': 2.4, 'C': 3, 'D1': 1.8, 'D2': 2.9}
SH = arg("--shot"); S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.resolution_percentage = int(arg("--scale", 100)); S.render.fps = FPS
S.frame_start, S.frame_end = 1, int(FPS * DUR[SH]); S.eevee.taa_render_samples = int(arg("--samples", 12)); S.render.image_settings.file_format = 'PNG'; S.render.image_settings.compression = 15
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_start = .03; cam.data.clip_end = 4000
def cam_at(loc, tgt, u, v, lens=None, roll=0.0):
    cam.location = loc
    if lens: cam.data.lens = lens
    cc.aim_at_screen(cam, tgt, u, v, scene=S, roll_deg=roll)
def dof(d, f):
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = f; cam.data.dof.focus_distance = d
def mixv(a, b, t): return Vector(a).lerp(Vector(b), t)
def shake(t, a): return Vector((math.sin(t * 5.1) + .5 * math.sin(t * 11.3), math.sin(t * 4.3 + 1) + .5 * math.sin(t * 9.7), math.sin(t * 6.1 + 2) + .5 * math.sin(t * 12.9))) * a

GOLD, DAWN = (.60, .36, .19), (.30, .20, .19)
def desert(shrubs=60, area=((-60, 60), (-60, 60)), avoid=None, half=700):
    g = ground_mat(); grid("Tanah", -half, half, -half, half, 520, 520, plain_z, g, 2.6)
    # deret bukit batu di cakrawala
    def mz(X, Y): p = np.stack([X * .006, Y * .006, 0 * X], -1); R = np.hypot(X, Y); return np.clip((R - 330) / 330, 0, 1) ** 1.3 * (20 + 190 * ridged(p + 6, 6)) - 3
    grid("Bukit", -1100, 1100, -1100, 1100, 330, 330, mz, ground_mat("Bukit", rock=(.10, .078, .062)), 1.0)
    scatter_rocks(plain_z, 260, area, (.05, .8), simple_mat('BatuLepas', (.11, .082, .060), (.25, .185, .13), 1.4, .92, .8, .08), 5, avoid); r = random.Random(8); sm = [shrub_mesh(k) for k in range(3)]; mt = simple_mat("Semak", (.085, .070, .042), (.20, .16, .10), 8, .9)
    for m in sm: m.materials.append(mt)
    for _ in range(shrubs):
        x, y = r.uniform(*area[0]), r.uniform(*area[1])
        if avoid and avoid(x, y): continue
        inst("Semak", sm[r.randrange(3)], (x, y, float(plain_z(np.array([[x]]), np.array([[y]]))[0, 0])), (0, 0, r.uniform(0, 6)), r.uniform(.8, 1.9))
def gz(x, y, f=plain_z): return float(f(np.array([[float(x)]]), np.array([[float(y)]]))[0, 0])

# ================================================================ S01
def S01():
    import elephant
    w.sky((.10, .16, .28), (.34, .30, .28), GOLD, (-.80, -.42, .22), (1, .62, .30), 1.0, .35); w.sun((-.80, -.42, .26), 4.2, (1, .70, .42)); set_haze(GOLD, 14, 260, .96)
    desert(26, avoid=lambda x, y: abs(y) < 5 and x < 22); E = elephant.Elephant(); E2 = [elephant.Elephant(h=.05) for _ in range(3)]; P2 = [(-17, 9.5), (-26, -8), (-40, 5)]
    r = random.Random(2); sp = []
    for i in range(18):
        for j in range(-6, 7):
            x, y = -5.5 - i * 2.4 + r.uniform(-.5, .5), j * 1.75 + r.uniform(-.35, .35)
            if any(abs(x - a) < 3.6 and abs(y - b) < 1.9 for a, b in P2) or (abs(y) < 1.5 and x > -7): continue
            sp.append((x, y, 0, 0))
    ar = Army(sp, 3); dm = dust_mat("Debu", (.66, .42, .24), .50); D = Dust(64, dm); G = Grit(420, ground_mat("Krk"), (.003, .013)); rs = np.random.default_rng(1); n = 420
    an = rs.uniform(0, 6.28, n); sv = rs.uniform(.5, 2.3, n); vz = rs.uniform(.7, 2.9, n); T0 = .72; FP = V(2.62, .44, .03); org = FP + np.stack([np.cos(an) * .24, np.sin(an) * .24, 0 * an], 1)
    dr = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 1), r.uniform(.6, 1.2)) for _ in range(64)]; pan = bevel_box("TiangPanji", (-6.2, 3.0, 0), (-6.13, 3.07, 5.4), wood_mat(), .01)
    def up(t):
        x = 1.07 * (t - T0) + .0; z = gz(x, 0); E.root.location = (x, 0, z); E.walk((.78 + (t - T0) / 1.7) % 1)
        for k, (e, (a, b)) in enumerate(zip(E2, P2)): e.root.location = (a + 1.07 * t, b, gz(a + t, b)); e.walk((t / 1.7 + .31 * k) % 1)
        ar.step(t, 1.07, plain_z); pan.location.x = 1.07 * t; a = max(0, t - T0 - .02); P = org + np.stack([np.cos(an) * sv * a, np.sin(an) * sv * a, vz * a - 4.9 * a * a], 1); P[:, 2] = np.maximum(P[:, 2], gz(2.6, .4) + .012); G.set(P, np.full(n, 1. if a > 0 else 0.))
        e = ss(.95, 4.7, t); f = FP + V(0, 0, .25); hd = V(x + 2.1, 0, 2.5)
        loc = mixv((5.3, 2.7, .34), (13.6, 5.9, 1.15), e); tg = mixv(f, hd, ss(1.0, 3.4, t)); cam_at(loc + shake(t, .006 + .02 * math.exp(-max(0, t - T0) * 5) * (t > T0)), tg, lerp(.60, .56, e), lerp(.55, .60, e), 45); dof((Vector(tg) - loc).length, 3.2)
        def fn(i, t):
            q = dr[i]
            if i < 16:                                                    # semburan dari hentakan
                b = t - T0
                if b < 0: return None
                rr = .25 + 1.5 * (1 - math.exp(-b * 1.6)); return (FP[0] + q[0] * rr, FP[1] + q[1] * rr, .12 + .34 * q[2] * b ** .6, .5 + 1.3 * b ** .6 * q[3], .85 * math.exp(-b * .9) * min(1, b * 12))
            xx = -4 - 44 * q[2] + 1.0 * t; return (xx, q[0] * 13, .9 + 1.5 * q[3], 7 + 6 * q[3], .52)
        D.step(t, fn, cam)
    return up

# ================================================================ S02 / S03 / S07: lembah
def valley(near=(200, 200)):
    g = ground_mat("TanahLembah", (.17, .125, .09), (.32, .24, .17), (.075, .062, .055)); grid("Lembah", -330, 330, -230, 620, 620, 640, valley_z, g, 1.0); st = stone_mat(); K = kaaba(st); hm = house_meshes(stone_mat("BatuRumah", (.15, .115, .085), (.28, .22, .165))); r = random.Random(11); n = 0
    tm = tent_mesh(cloth_mat("KainTenda", (.075, .052, .038), (.17, .125, .09)))
    while n < 46:
        a, d = r.uniform(0, 6.28), r.uniform(24, 74); x, y = math.cos(a) * d * .72, math.sin(a) * d * 1.5; z = gz(x, y, valley_z)
        if z > 7 or (y < 4 and (abs(x + y * .60) < 11 or abs(x + y * .164) < 11)): continue
        if n % 3 == 2: inst("Tenda", tm, (x, y, z), (0, 0, r.uniform(0, 6)), r.uniform(.8, 1.2))
        else: inst("Rumah", hm[n % 4], (x, y, z - .15), (0, 0, math.atan2(-y, -x) + math.pi / 2 + r.uniform(-.4, .4)), r.uniform(.8, 1.05))
        n += 1
    scatter_rocks(valley_z, 420, ((-95, 95), (-120, 140)), (.15, 2.2), simple_mat('BatuLepas', (.085, .068, .055), (.20, .16, .125), 1.4, .92, .8, .10), 6, lambda x, y: math.hypot(x, y) < 15 or math.hypot(x - 9.5, y + 58) < 9 or (y < 4 and (abs(x + y * .164) < 8.5 or abs(x + y * .60) < 9))); return g
class Folk:
    def __init__(s, items, lod=.02):
        s.m = {}; s.it = items; cs = {'robe': ((.26, .21, .15), (.44, .37, .28)), 'woman': (((.050, .036, .040), (.17, .10, .08))), 'child': ((.30, .22, .13), (.38, .30, .2))}
        for kd in sorted({i['k'] for i in items}):
            mt = human_mat("Baju" + kd, *cs[kd], skin=(.16, .085, .050)); s.m[kd] = []
            for k in range(50): p, q, pt = human(k / 50, kd, lod, .8); o = mk("Orang", p, q, mt); attr(o, "part", pt); s.m[kd].append(o.data); bpy.data.objects.remove(o)
        for i in items: i['o'] = inst("Orang", s.m[i['k']][0], sc=i.get('s', 1.))
    def step(s, t, zf):
        for i in s.it:
            x, y = i['x'] + i['vx'] * t, i['y'] + i['vy'] * t; v = math.hypot(i['vx'], i['vy']); o = i['o']; o.location = (x, y, gz(x, y, zf) - .02); o.rotation_euler = (0, .10, math.atan2(i['vy'], i['vx'])); o.data = s.m[i['k']][int((i['ph'] + t * v / 1.05) * 50) % 50]
def S02():
    w.sky((.045, .075, .16), (.17, .17, .25), (.62, .38, .26), (.35, 1, .05), (1, .55, .30), 1.1, .7, (.75, .36, .22), (.11, .10, .15)); w.sun((.28, .86, .46), 5.2, (1, .68, .42), 1.5); w.sun((-.3, -.6, .8), 1.0, (.55, .66, 1), 40, "Biru", False); set_haze((.52, .35, .27), 45, 560, .93)
    valley(); C0 = Vector((37, -63, 0)); C0.z = gz(37, -63, valley_z) + 3.4; r = random.Random(5); it = []
    d = Vector((C0.x - 8, C0.y + 26, 0));
    for i in range(34):                                                   # iringan mendaki menuju kamera
        s_ = i / 34; a = Vector((6, -13, 0)).lerp(Vector((23.0, -37.5, 0)), s_ ** .8); q = Vector((26, -40, 0)).normalized(); side = Vector((q.y, -q.x, 0)) * r.uniform(-2.6, 2.6); k = r.choice(('robe', 'woman', 'robe', 'woman', 'child')); it.append(dict(k=k, x=a.x + side.x, y=a.y + side.y, vx=q.x * .72, vy=q.y * .72, ph=r.random(), s=(.66 if k == 'child' else r.uniform(.94, 1.05))))
    F = Folk(it); D = Dust(18, dust_mat("Kabut", (.40, .30, .27), .24)); dq = []
    while len(dq) < 18:
        q_ = (r.uniform(-45, 45), r.uniform(-30, 120), r.uniform(2, 7), r.uniform(18, 34))
        if math.hypot(q_[0] + 2, q_[1]) > .68 * q_[3] + 10: dq.append(q_)
    def up(t):
        F.step(t, valley_z); e = t / 6; loc = C0 + Vector((-3.0 * e, 3.5 * e, 1.2 * e)); cam_at(loc + shake(t * .4, .012), (0, 0, 2.4), .40, .565, 44); D.step(t, lambda i, t: (dq[i][0] + t * .7, dq[i][1], dq[i][2], dq[i][3], .8), cam)
    return up
def S03():
    w.sky((.05, .08, .16), (.20, .19, .25), (.50, .32, .24), (-1, -.25, .06), (1, .58, .32), .8, .5); w.sun((-1, -.75, .42), 4.6, (1, .66, .42), 2.5); w.sun((.4, -.8, .7), .9, (.80, .82, 1), 40, "Biru", False); set_haze((.33, .235, .225), 30, 500, .9)
    st = stone_mat(); K = kaaba(st, True); grid("Tanah", -60, 60, -60, 60, 200, 200, lambda X, Y: 0 * X + .04 * (fbm(np.stack([X, Y, 0 * X], -1), 3) - .5), ground_mat()); S.collection.objects.update() if 0 else None; bpy.context.view_layer.update()
    fr = bpy.data.objects[K["pintu"]]; M = fr.matrix_world.copy(); wp = lambda x, y, z: M @ Vector((x, y, z)); iron = simple_mat("Besi", (.10, .075, .055), (.22, .16, .11), 9, .48, .5, .004, metal=.85)
    piv = wp(3.12, -.40, 1.56); th = np.linspace(0, 2*np.pi, 64, endpoint=False); ph = np.linspace(0, 2*np.pi, 16, endpoint=False); T_, P_ = np.meshgrid(th, ph, indexing='ij'); R, rr = .064, .0088; g = np.arange(64*16).reshape(64, 16); a1, b1 = np.roll(g, -1, 0), np.roll(g, -1, 1); ab = np.roll(a1, -1, 1)
    ring = mk("Cincin", np.stack([(R + rr*np.cos(P_))*np.sin(T_), rr*np.sin(P_), -R + (R + rr*np.cos(P_))*np.cos(T_)], -1).reshape(-1, 3), np.stack([g, b1, ab, a1], -1).reshape(-1, 4), iron); ring.location = piv
    pl = bevel_box("Pelat", (3.05, -.365, 1.49), (3.19, -.345, 1.66), iron, .006); pl.matrix_world = M; kn = mk("Kait", *tube((0, .06, 0), (0, -.012, 0), .017, .015, 16), iron); kn.location = piv
    r = random.Random(1)
    for x0 in (2.0, 2.96):                                                # paku tempa pada palang pintu
        for z0 in (.515, 2.015):
            for k in range(4): p, f = tube((0, 0, 0), (0, -.016, 0), .021, .010, 12); p = np.concatenate([p, [[0, -.020, 0]]]); o = mk("Paku", p, np.concatenate([f, [[12 + i, 12 + (i+1) % 12, 24, 24] for i in range(0)]]) if 0 else f, iron); o.location = wp(x0 + .12 + k * .235, -.345, z0)
    with bpy.data.libraries.load(r"D:\Anim\Assets\02_human_hand.blend") as (a, b): b.objects = [n for n in a.objects if n.startswith(("HAND_Skin", "HAND_Rig", "NAIL_"))]
    H = {o.name.split('.')[0]: o for o in b.objects if o}
    for o in H.values(): S.collection.objects.link(o); o.hide_render = False
    rig = H['HAND_Rig']; sk = bpy.data.materials.new("KulitTangan"); N = nt(sk); v = N.obj(); a_, b_ = N.noise(v, 1.3, 6), N.noise(v, 14, 6, .7); vo = N.n('ShaderNodeTexVoronoi', {'Vector': v, 'Scale': 26.0}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    c = N.mix(N.rng(a_, .3, .7), (.20, .098, .055, 1), (.30, .160, .098, 1)); c = N.mix(N.rng(b_, .5, .8, 0, .4), c, (.13, .055, .032, 1)); h = N.m('ADD', N.m('MULTIPLY', b_, .5), N.m('MULTIPLY', N.rng(vo, 0, .12), .5))
    finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .58, 'Subsurface Weight': .12, 'Subsurface Scale': .01, 'Normal': N.n('ShaderNodeBump', {'Height': h, 'Strength': .45, 'Distance': .035}).outputs[0]}).outputs[0]); H['HAND_Skin'].data.materials.clear(); H['HAND_Skin'].data.materials.append(sk)
    for pb in rig.pose.bones:
        for q in list(pb.constraints): pb.constraints.remove(q)
        pb.rotation_mode = 'QUATERNION'
    root = bpy.data.objects.new("Tangan", None); S.collection.objects.link(root); sc = .047
    for o in H.values():
        if o.parent is None: o.parent = root
    root.scale = (sc,) * 3
    def curl(k):
        for nm, b0, m0, t0, sp in (('INDEX', 62, 74, 40, 0), ('MIDDLE', 66, 76, 42, 0), ('RING', 68, 78, 42, 0), ('LITTLE', 70, 78, 42, 0)):
            for pt, an in (('Base', b0), ('Middle', m0), ('Tip', t0)): pb = rig.pose.bones[f"{nm}_{pt}"]; Rm = pb.bone.matrix_local.to_quaternion(); pb.rotation_quaternion = Rm.inverted() @ Quaternion((1, 0, 0), -math.radians(an * k)) @ Rm
        for pt, ax, an in (('Base', (.35, .9, 0), 38), ('Middle', (.5, .3, -.6), 26), ('Tip', (.5, .3, -.6), 30)): pb = rig.pose.bones["THUMB_" + pt]; Rm = pb.bone.matrix_local.to_quaternion(); pb.rotation_quaternion = Rm.inverted() @ Quaternion(Vector(ax).normalized(), -math.radians(an * k)) @ Rm
    robe = human_mat("Jubah", (.17, .135, .095), (.20, .16, .115)); p, q, pt = human(0, "robe", .013, 0., 99); body = mk("Sosok", p, q, robe); attr(body, "part", pt); body.scale = (1.06,) * 3
    slm = cloth_mat("Lengan", (.230, .172, .108), (.320, .248, .165)); ns, nr = 220, 110; g = np.arange(ns * nr).reshape(ns, nr); n1 = np.roll(g, -1, 1); sl = mk("LenganJubah", np.zeros((ns * nr, 3)), np.stack([g[:-1], n1[:-1], n1[1:], g[1:]], -1).reshape(-1, 4), slm); fam = mk("Lengan", *tube((0, 0, -1), (0, 0, 0), 1, 1, 24), sk)
    base = piv + Vector((.006, -.006, -2 * R + .0)) ; off = Vector((0.12, -0.42, -1.05)) * sc
    def up(t):
        rel = ss(2.3, 3.1, t); dn = ss(2.7, 4.6, t); tr = .0018 * math.sin(t * 21) * (1 - rel); sw = math.radians(5 * (1 - rel) * math.sin(t * 1.4) + 9 * rel * math.exp(-(t - 2.5) * 1.1) * math.sin((t - 2.5) * 8.5) * (t > 2.5)); ring.rotation_euler = (sw * .5 - .10 * (1 - rel), 0, sw * .3)
        curl(lerp(1.0, .34, rel)); hp = base + off + Vector((tr - .10 * dn, -.030 * rel - .20 * dn, -.03 * rel - .52 * dn)); root.location = hp; root.rotation_euler = (math.radians(lerp(97, 104, rel) - 58 * dn), math.radians(-14 - 10 * dn), 0)
        bpy.context.view_layer.update(); R_ = root.matrix_world.to_3x3().normalized(); wr = root.matrix_world @ Vector((0, -.30, -.03)); ax = R_ @ Vector((0, -1, 0)); sh = Vector((piv.x - .27 - .30 * dn, piv.y - .56 - .25 * dn, 1.43 - .02 * dn)); body.location = (sh.x - .20, sh.y - .02, 0); body.rotation_euler = (0, .05, math.radians(82 - 4 * dn))
        el = wr.lerp(sh, .5) + Vector((.09, -.06, -.26)); pts = []
        for i in range(ns): s_ = i / (ns - 1); a = wr + ax * .035; pts.append(a * (1 - s_) ** 2 + el * 2 * s_ * (1 - s_) + sh * s_ ** 2)
        c = np.array([x[:] for x in pts]); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, V(0, 1, 0)); U /= np.linalg.norm(U, axis=1, keepdims=True); W_ = np.cross(U, T); th = np.linspace(0, 2*np.pi, nr, endpoint=False); s_ = np.linspace(0, 1, ns)[:, None]
        cr = lambda q: (1 - np.abs(np.sin(q))) ** 2.2; rad = .050 + .042 * s_ + .013 * cr(s_ * 17 + .9 * np.sin(th + 1.7) + .5 * np.sin(th * 3 + s_ * 6)) * (.35 + .65 * np.exp(-((s_ - .5) / .22) ** 2)) + .009 * cr(th * 2.5 + s_ * 11 + .8 * np.sin(s_ * 13)) + .004 * cr(s_ * 43 + 2 * np.sin(th * 2 + s_ * 8)); drop = np.array([0, 0, -1.]) * (.045 * np.exp(-s_ * 3.2))[..., None] * np.clip(-(np.cos(th)[:, None] * 0 + 1), -1, 0)[None] * -1
        dr = np.cos(th)[None, :, None] * U[:, None] + np.sin(th)[None, :, None] * W_[:, None]; dw = np.clip(-dr[..., 2], 0, 1) ** 1.5 * (.115 * np.exp(-((s_ - .06) / .20) ** 2) + .035) * (1 + .22 * np.sin(s_ * 31 + 1.5 * np.sin(s_ * 12))); P = c[:, None] + rad[..., None] * dr + drop * .3; P[..., 2] -= dw; sl.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); sl.data.update()
        fp, _ = tube(tuple(wr + ax * .050), tuple(wr - ax * .012), .036, .0295, 24); fam.data.vertices.foreach_set("co", fp.astype(np.float32).ravel()); fam.data.update()
        loc = mixv((piv.x + .62, piv.y - 2.05, 1.74), (piv.x + .42, piv.y - 1.62, 1.66), ss(0, 5, t)); tg = piv + Vector((0, 0, -.10)); cam_at(loc + shake(t * .5, .0022), tg, .62, .62, 52); dof((tg - loc).length - .02, 2.2)
    return up

# ================================================================ S04 / S05 / S06: padang Al-Mughammas
def S04():
    import elephant
    w.sky((.10, .16, .28), (.36, .31, .28), GOLD, (.75, .55, .25), (1, .64, .32), .9, .4); w.sun((.62, .74, .36), 4.2, (1, .72, .45)); w.sun((.2, .9, .5), .5, (.6, .7, 1), 40, "Biru", False); set_haze(GOLD, 14, 280, .95)
    desert(30, avoid=lambda x, y: abs(y) < 6 and -9 < x < 9 or (0 < y < 14 and 0 < x < 12)); E = elephant.Elephant(h=.018); r = random.Random(4); sp = []
    for i in range(13):
        for j in range(-8, 6):
            x, y = -7.5 - i * 2.2 + r.uniform(-.6, .6), j * 1.9 + r.uniform(-.4, .4); sp.append((x, y, gz(x, y), 0))
    ar = Army(sp, 6, True); hp = [(6.1, -1.5), (6.9, -.4), (5.6, 1.9 - 4.6)]; HA = Army([(x, y, gz(x, y), math.pi) for x, y in hp], 2, True, .015)
    for u in HA.u:
        u['t'].hide_render = True
        if u['sh']: u['sh'].hide_render = True
    rope = simple_mat("Tali", (.13, .085, .045), (.26, .18, .11), 30, .9, .8, .01); RP = [mk("Tali", np.zeros((40 * 8, 3)), np.stack([(g_ := np.arange(320).reshape(40, 8))[:-1], np.roll(g_, -1, 1)[:-1], np.roll(g_, -1, 1)[1:], g_[1:]], -1).reshape(-1, 4), rope) for _ in range(3)]
    D = Dust(46, dust_mat("Debu", (.68, .45, .27), .42)); dq = [(r.uniform(-1, 1), r.uniform(-1, 1), r.random(), r.uniform(.7, 1.3)) for _ in range(46)]; z0 = gz(0, 0)
    def up(t):
        k = ss(1.1, 4.0, t); E.root.location = (0, 0, z0); br = math.sin(t * 1.5); E.kneel(k, ear=(.40 + .16 * math.sin(t * 1.7) + .15 * (1 - k), .42 + .16 * math.sin(t * 1.7 + .3)), head=.03 * br + .06 * math.sin(t * 2.6) * (1 - k), tail=.12 * math.sin(t * 1.9))
        for i, u in enumerate(HA.u): lean = .24 + .07 * math.sin(t * 3.1 + i * 1.3); u['e'].rotation_euler = (0, -lean, math.pi + .25 * (-1) ** i);
        nk = E.M[1][:3, :3] @ V(1.5, 0, 2.1) + E.M[1][:3, 3]
        for i, (o, (x, y)) in enumerate(zip(RP, hp)):
            a, b = V(nk[0], nk[1] + (-.35 + .0 * i), nk[2] + z0), V(x - .42, y + .1, z0 + 1.12); s_ = np.linspace(0, 1, 40)[:, None]; c = a + (b - a) * s_ - V(0, 0, 1) * (.18 + .05 * math.sin(t * 5 + i)) * 4 * s_ * (1 - s_); T = (b - a) / np.linalg.norm(b - a); U = np.cross(T, V(0, 0, 1)); W_ = np.cross(U, T); th = np.linspace(0, 6.283, 8, endpoint=False)
            o.data.vertices.foreach_set("co", (c[:, None] + .016 * (np.cos(th)[None, :, None] * U + np.sin(th)[None, :, None] * W_)).astype(np.float32).ravel()); o.data.update()
        eye = E.M[2][:3, :3] @ V(2.372, .40, 2.765) + E.M[2][:3, 3] + V(0, 0, z0); hd = E.M[2][:3, :3] @ V(2.1, .2, 2.6) + E.M[2][:3, 3] + V(0, 0, z0); e = ss(3.3, 6.6, t)
        loc = mixv((9.6, 8.8, 1.0), Vector(eye) + Vector((.62, 1.75, .10)), e); tg = mixv(hd, eye, ss(3.3, 5.2, t)); cam_at(loc + shake(t * .6, .008 * (1 - e) + .0015), tg, lerp(.42, .38, e), lerp(.60, .64, e), lerp(50, 65, e)); dof((tg - loc).length, lerp(4.0, 3.5, e))
        def fn(i, t):
            q = dq[i]
            if i < 18:
                b = t - (2.2 if i < 10 else 3.4)
                if b < 0: return None
                cx = 1.3 if i < 10 else -1.4; rr = .5 + 1.5 * (1 - math.exp(-b)); return (cx + q[0] * rr, .3 + q[1] * rr, .1 + .4 * q[2] * b ** .5, .8 + 1.2 * b ** .5 * q[3], .6 * math.exp(-b * .75) * min(1, b * 5))
            return (-5 - 26 * q[2] + .5 * t, q[0] * 15, 1 + q[3], 7 + 5 * q[3], .5)
        D.step(t, fn, cam)
    return up
def murmur(i, r): return (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 6.28), r.uniform(.6, 1.4))
def S05():
    WS = w.sky((.13, .20, .33), (.38, .35, .33), (.62, .44, .29), (-.5, 1, .20), (1, .70, .42), .6, .55); sn = w.sun((-.75, -.5, .55), 3.6, (1, .78, .55), 2); set_haze((.55, .39, .26), 18, 330, .94)
    desert(24, avoid=lambda x, y: abs(x) < 9 and -12 < y < 40); r = random.Random(12); sp = []
    for i in range(9):
        for j in range(-6, 7):
            x, y = j * 1.55 + r.uniform(-.4, .4), 2.6 + i * 2.1 + r.uniform(-.4, .4); sp.append((x, y, gz(x, y), math.pi / 2 + r.uniform(-.25, .25)))
    ar = Army(sp, 9, True, .017); n = 2300; F = Flock(n, (.42, .80), 5); q = [murmur(i, r) for i in range(n)]; D = Dust(20, dust_mat("Debu", (.58, .42, .29), .38)); dq = [(r.uniform(-20, 20), r.uniform(8, 50), r.uniform(.5, 2), r.uniform(7, 13)) for _ in range(20)]
    def path(i, t):
        a, b, c, p, k = q[i]; lead = (i / n) ** .7; y = 250 * lead + 62 - 33 * t * (.9 + .12 * c) ; ang = .5 * math.sin(t * .8 + b * 2 + p * .1); x = a * (13 + 24 * lead) + 5 * math.sin(t * 1.1 + p + y * .03); z = 17 + 21 * lead + b * (6 + 15 * lead) + 3.5 * math.sin(t * 1.3 + p * 1.3 + x * .06); return x, y, max(z, 5.5), -math.pi / 2 + .3 * math.sin(t + p), .08 * math.sin(t * 2 + p), .5 * math.sin(t * 1.6 + p)
    wt = WS.node_tree.nodes['dark']
    def up(t):
        F.step(t, path); k = ss(1.6, 4.9, t); wt.outputs[0].default_value = .62 * k; sn.data.energy = lerp(3.6, .55, k); set_haze(tuple(lerp(a, b, k) for a, b in zip((.55, .39, .26), (.20, .155, .125))), 18, 330, .94)
        for u in ar.u: u['b'].rotation_euler.y = -.16 * ss(1.0 + u['ph'], 2.0 + u['ph'], t)
        e = ss(0, 4.6, t); cam_at(Vector((.5, -2.4 - .8 * e, 1.25 + .1 * e)) + shake(t * .6, .006), (0, 60, 9 + 7 * e), .5, lerp(.50, .43, e), 24); wt2 = lambda i, t: (dq[i][0], dq[i][1], dq[i][2], dq[i][3], .5 * (1 - .5 * k)); D.step(t, wt2, cam)
    return up
def ruin_sky(): w.sky((.055, .055, .065), (.15, .125, .11), (.27, .19, .13), (-.7, .5, .22), (1, .60, .32), .7, .9, (.40, .26, .17), (.055, .050, .055)); w.sun((-.75, .40, .32), 2.7, (1, .66, .40), 3); w.sun((.3, -.3, 1), .45, (.62, .66, .8), 40, "Isi", False); set_haze((.225, .160, .112), 12, 230, .95)
def S06A():
    ruin_sky(); desert(20); r = random.Random(3); sp = []
    for i in range(20):
        for j in range(-6, 7): sp.append((j * 2.1 + r.uniform(-.6, .6), 10 + i * 2.6 + r.uniform(-.7, .7), 0, -math.pi / 2 + r.uniform(-.5, .5)))
    sp = [(x, y, gz(x, y), a) for x, y, _, a in sp]; ar = Army(sp, 4, True); n = 230; F = Flock(n, (.28, .42), 8); [setattr(o, 'scale', (.36,) * 3) for o in F.o[:5]]; q = [murmur(i, r) for i in range(n)]; ns = 330; G = Grit(ns, stone_mat("Sijjil", (.20, .085, .045), (.34, .17, .09)), (.020, .034), 6); rs = np.random.default_rng(4); t0 = rs.uniform(.5, 3.2, ns); src = rs.integers(0, n, ns); src[:26] = rs.integers(0, 5, 26); vv = rs.normal(0, .5, (ns, 3)); SP = 9.5
    lead = [(-.10, 1.45, .10), (.52, 2.5, .50), (-.72, 2.9, .15), (.80, 4.0, -.35), (-.35, 4.9, .85)]
    def cy(t): return -6 + SP * t
    def cz(t): return lerp(11.5, 8.0, ss(0, 3.5, t))
    def path(i, t):
        a, b, c, p, k = q[i]; wv = .10 * math.sin(t * 3 + p)
        if i < 5: x, y, z = lead[i]; return x + wv, cy(t) + y + .12 * math.sin(t * 2.1 + p), cz(t) + z + .12 * math.sin(t * 2.7 + p), math.pi / 2 + .06 * math.sin(t * 2 + p), .10, .28 * math.sin(t * 1.9 + p)
        return a * 15 + wv * 6, cy(t) + 5 + 26 * abs(c) + 1.2 * math.sin(t + p), cz(t) + 1.6 + b * 4.2 + .5 * math.sin(t * 1.7 + p), math.pi / 2 + .15 * math.sin(t + p), .08, .35 * math.sin(t * 1.5 + p)
    D = Dust(110, dust_mat("Debu", (.50, .33, .205), .62)); hits = []
    for i in range(ns):
        p = np.array(path(int(src[i]), t0[i])[:3]); fall = math.sqrt(max(.1, 2 * (p[2]) / 9.8)); hits.append((t0[i] + fall * .72, p[0] + vv[i, 0], p[1] + SP * .72 * fall * .8))
    hh = sorted(hits)[:110:1]; hh = hh + [(r.uniform(.2, 3.0), r.uniform(-13, 13), r.uniform(12, 55)) for _ in range(110)]; hh = r.sample(hh, 110)
    def up(t):
        F.step(t, path); P = np.zeros((ns, 3)); show = np.zeros(ns)
        for i in range(ns):
            a = t - t0[i]; b0 = np.array(path(int(src[i]), min(t, t0[i]))[:3]) + (0, .02, -.07)
            if a <= 0: P[i] = b0; show[i] = 1. if i < 60 else .8
            else: P[i] = b0 + np.array([vv[i, 0] * a, SP * .8 * a, -1.5 * a - 4.9 * a * a]); show[i] = 1. if P[i][2] > .05 else 0.
        G.set(P, show); e = ss(0, 3.5, t); loc = Vector((0, cy(t) - .15, cz(t) + .62)); cam_at(loc + shake(t, .012), loc + Vector((0, 14, lerp(-5.5, -8.0, e))), .52, .44, 24, 5 * math.sin(t * .9)); dof(3.4, 5.6)
        def fn(i, t): b = t - hh[i][0]; return None if b < 0 else (hh[i][1], hh[i][2], .5 + 1.1 * b, 1.2 + 4.2 * (1 - math.exp(-b * 1.3)), .95 * min(1, b * 7) * math.exp(-b * .32))
        D.step(t, fn, cam)
    return up
def S06B():
    ruin_sky(); desert(16, avoid=lambda x, y: abs(x) < 4 and -8 < y < 8); r = random.Random(7); sp = []
    for i in range(11):
        for j in range(-5, 6):
            x, y = j * 1.8 + r.uniform(-.6, .6), 5.5 + i * 2.1 + r.uniform(-.7, .7); sp.append((x, y, gz(x, y), r.uniform(0, 6.28) if r.random() < .5 else math.pi / 2))
    ar = Army(sp, 5); fall = [(1.0 + r.random() * 1.9, r.choice((-1, 1))) for _ in ar.u]; hd = [r.uniform(.1, 1.0) for _ in ar.u]; g = gear_mat(); poles = []
    for k, (x, y, tt, a) in enumerate(((-.9, 1.5, .55, .5), (1.25, 2.4, 1.0, -2.2), (.35, .6, 1.5, 2.6), (-1.6, 3.2, 1.9, -.6))): o = inst("TombakJatuh", ar.sp, (x, y, gz(x, y) + .02)); poles.append((o, tt, a))
    bw = wood_mat(); pole = bpy.data.objects.new("Panji", None); S.collection.objects.link(pole); pole.location = (.75, 4.2, gz(.75, 4.2)); st = bevel_box("TiangPanji", (-.03, -.03, 0), (.03, .03, 4.1), bw, .01, pole); fx, fz = 60, 46; X, Z = np.meshgrid(np.linspace(0, 1, fx), np.linspace(0, 1, fz)); gg = np.arange(fx * fz).reshape(fz, fx); fl = mk("KainPanji", np.zeros((fx * fz, 3)), np.stack([gg[:-1, :-1], gg[:-1, 1:], gg[1:, 1:], gg[1:, :-1]], -1).reshape(-1, 4), cloth_mat("Panji", (.17, .030, .020), (.26, .060, .034))); fl.parent = pole
    ns = 420; G = Grit(ns, stone_mat("Sijjil", (.20, .085, .045), (.34, .17, .09)), (.013, .024), 8); rs = np.random.default_rng(6); ht = rs.uniform(-.1, 3.4, ns); hx = np.stack([rs.uniform(-4.5, 4.5, ns), rs.uniform(-.6, 13, ns), np.zeros(ns)], 1); hx[:, 2] = plain_z(hx[:, :1], hx[:, 1:2])[:, 0] + .012; vb = np.stack([rs.normal(0, .6, ns), rs.normal(.3, .6, ns), rs.uniform(.6, 1.8, ns)], 1)
    SPR = Grit(900, ground_mat("Tnh"), (.004, .014), 9); k9 = rs.integers(0, 150, 900); sv = np.stack([rs.normal(0, .9, 900), rs.normal(0, .9, 900), rs.uniform(1, 3.4, 900)], 1); order = np.argsort(hx[:, 1]); near = order[:150]
    D = Dust(120, dust_mat("Debu", (.52, .345, .215), .60)); dh = [int(i) for i in rs.choice(ns, 100)]; F = Flock(90, (.25, .4), 3); q = [murmur(i, r) for i in range(90)]
    def path(i, t): a, b, c, p, k = q[i]; return a * 16 + 2 * math.sin(t + p), 26 + 18 * c - 11 * t, 9.5 + 4.5 * b + math.sin(t * 1.4 + p), -math.pi / 2 + .3 * math.sin(t + p), .1, .5 * math.sin(t * 1.7 + p)
    def up(t):
        F.step(t, path); a = t - ht; vin = np.array([0, -4.0, -13.0]); P = np.where(a[:, None] < 0, hx + vin * a[:, None], hx + vb * np.clip(a, 0, None)[:, None] + np.array([0, 0, -4.9]) * np.clip(a, 0, None)[:, None] ** 2); P[:, 2] = np.where(a > 0, np.maximum(P[:, 2], hx[:, 2]), P[:, 2]); st_ = np.clip(a, 0, vb[:, 2] / 4.9); P[:, :2] = np.where(a[:, None] > 0, hx[:, :2] + vb[:, :2] * st_[:, None], P[:, :2]); G.set(P)
        b = t - ht[near][k9]; o_ = hx[near][k9]; bb = np.clip(b, 0, None)[:, None]; Q = o_ + sv * .8 * bb + np.array([0, 0, -4.9]) * bb ** 2; SPR.set(Q, ((b > 0) & (Q[:, 2] > o_[:, 2] - .02)).astype(float))
        for i, u in enumerate(ar.u):                                     # lari kocar-kacir lalu rebah tertutup debu
            tf, sg = fall[i]; tt = min(t, tf); an = u['e'].rotation_euler.z; v = 2.0 * hd[i]; x, y = u['x'] + math.cos(an) * v * tt, u['y'] + math.sin(an) * v * tt; k = ss(tf, tf + .75, t); u['e'].location = (x, y, gz(x, y) + .12 * k); u['e'].rotation_euler.y = .10 + 1.38 * k; u['b'].data = ar.me[int((u['ph'] + tt * 1.9) * ar.PH) % ar.PH]; u['t'].rotation_euler.x = 1.2 * sg * ss(tf - .4, tf + .3, t)
        for o, tt, a_ in poles: k = min(1, max(0, (t - tt) / .85)) ** 2; o.rotation_euler = Vector((0, 0, 0)); o.rotation_mode = 'AXIS_ANGLE'; o.rotation_axis_angle = (.12 + (math.pi / 2 - .13) * k, -math.sin(a_), math.cos(a_), 0)
        k = min(1, max(0, (t - 1.25) / 1.35)) ** 2.2; pole.rotation_euler = (math.radians(4 + 83 * k), math.radians(-10 - 12 * k), 0); wv = X * (.16 + .1 * k); fl.data.vertices.foreach_set("co", np.stack([.03 + 1.5 * X, wv * np.sin(7 * X - 9 * t + 2 * Z), 2.95 + 1.05 * Z - .22 * X ** 1.5 - .05 * np.sin(9 * X - 8 * t)], -1).astype(np.float32).ravel()); fl.data.update()
        e = ss(0, 3.5, t); cam_at(Vector((-.35 + .25 * e, -3.3 + .5 * e, .55 - .12 * e)) + shake(t * 1.3, .012), (.75, 4.2, lerp(2.9, 1.7, e)), .60, .60, 28); dof(6.2, 4)
        def fn(i, t):
            if i >= 100: return ((i - 110) * 3.2, 15 + (i % 5) * 3, 1.6, 9 + 3 * e, .35 + .55 * e)
            j = dh[i]; b = t - ht[j]; return None if b < 0 else (hx[j, 0], hx[j, 1] + .8, .10 + .55 * b, .35 + 2.7 * (1 - math.exp(-b * 1.2)), .90 * min(1, b * 9) * math.exp(-b * .5))
        D.step(t, fn, cam)
    return up
def S07():
    w.sky((.10, .19, .36), (.40, .37, .36), (.72, .47, .29), (.10, 1, .10), (1, .66, .36), .9, .45, (.95, .55, .32), (.30, .24, .26)); w.sun((.22, .88, .52), 5.0, (1, .72, .46), 1.5); w.sun((-.3, -.9, .8), .8, (.62, .72, 1), 40, "Biru", False); set_haze((.60, .41, .28), 45, 560, .92)
    valley(); X0, Y0 = 9.5, -58.0; z0 = gz(X0, Y0, valley_z); sh, sf = shield_mesh(.38); o = mk("Perisai", sh, sf, simple_mat("KulitPerisai", (.030, .013, .007), (.085, .040, .020), 14, .72, .40, .004)); so = o.modifiers.new("t", 'SOLIDIFY'); so.thickness = .012; o.location = (X0, Y0, z0 + .50); o.rotation_euler = (0, math.radians(-83), .3)
    bs = rock_mesh(2); bs.materials.append(ground_mat("Alas")); inst("Alas", bs, (X0, Y0, z0 + .05), (0, 0, 1), .50)
    gm = gear_mat(); sp, sfc, stt = spear(); me = bpy.data.meshes.new("Tombak"); me.from_pydata(sp.tolist(), [], [tuple(dict.fromkeys(map(int, f))) for f in sfc]); at = me.attributes.new("tone", 'FLOAT', 'POINT'); at.data.foreach_set("value", stt.astype(np.float32)); me.materials.append(gm); inst("Tombak", me, (X0 - 1.4, Y0 + 2.2, z0 + .05), (math.radians(84), 0, 1.0)); inst("Tombak", me, (X0 + .7, Y0 + 3.6, z0 - .2), (math.radians(24), .25, .5))
    # daun kering "seperti dimakan": lembar melengkung berlubang, pecah jadi serpih
    nu, nv = 190, 110; U, W_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); hw = .040 * np.sin(np.pi * U ** .72) ** .85 * (1 + .06 * np.sin(U * 60)) ; X = .150 * (U - .5); Y = W_ * hw; q = np.stack([X * 34, Y * 34, 0 * X], -1)
    Z = .014 * W_ ** 2 * (.35 + U) + .016 * np.sin(U * 3.0) + .007 * (fbm(q, 4) - .5) + .0012 * np.abs(np.sin((U * 11 - np.abs(W_) * 1.8) * np.pi)) - .0018 * np.exp(-(W_ / .05) ** 2); pts = np.stack([X, Y, Z], -1).reshape(-1, 3); g = np.arange(nu * nv).reshape(nu, nv); fq = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
    hole = fbm(np.stack([X * 62 + 5, Y * 62, 0 * X], -1), 3).ravel() + .16 * np.exp(-((1 - np.abs(W_.ravel())) / .10)); keep = (hole[fq] < np.quantile(hole, .95)).all(1); print('LUBANG persen', round(100 * (1 - keep.mean()), 1), 'fbm', np.round(np.quantile(hole, [0, .5, .9, .97, 1]), 2), flush=True); fq = fq[keep]; rs = np.random.default_rng(3); nc = 210; seeds = pts[rs.choice(len(pts), nc)]; cen = pts[fq].mean(1); own = np.argmin(((cen[:, None, :2] - seeds[None, :, :2]) ** 2).sum(-1) * (1 + .25 * rs.random((1, nc))), 1)
    P0 = pts[fq].reshape(-1, 3); F0 = np.arange(len(P0)).reshape(-1, 4); cid = np.repeat(own, 4); piece = np.array([P0[cid == c].mean(0) if (cid == c).any() else (0, 0, 0) for c in range(nc)]); lm = bpy.data.materials.new("DaunKering"); N = nt(lm); v = N.obj(); a1 = N.attr("vein"); n1, n2 = N.noise(v, 60, 6), N.noise(v, 420, 5, .7)
    c = N.mix(N.rng(n1, .3, .7), (.20, .095, .030, 1), (.42, .245, .085, 1)); c = N.mix(N.rng(n2, .5, .75, 0, .6), c, (.085, .036, .014, 1)); c = N.mix(a1, c, (.50, .33, .15, 1)); b_ = N.n('ShaderNodeBump', {'Height': N.m('ADD', n2, a1), 'Strength': .5, 'Distance': .0012}).outputs[0]
    finish(N, N.n('ShaderNodeMixShader', {0: .42, 1: N.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .62, 'Normal': b_}).outputs[0], 2: N.n('ShaderNodeBsdfTranslucent', {'Color': c, 'Normal': b_}).outputs[0]}).outputs[0]); leaf = mk("Daun", P0, F0, lm); vn = np.maximum(np.exp(-(W_ / .045) ** 2), .75 * np.clip(1 - np.abs(((U * 11 - np.abs(W_) * 1.8) % 1) - .5) / .06, 0, 1)).ravel(); attr(leaf, "vein", vn[fq].reshape(-1)); LP = Vector((X0 - .02, Y0 - .10, z0 + .682)); leaf.location = LP; leaf.rotation_euler = (math.radians(46), math.radians(-14), math.radians(20)); ax = rs.normal(0, 1, (nc, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); tb = 1.15 + 1.9 * (piece[:, 0] - piece[:, 0].min()) / np.ptp(piece[:, 0]) + rs.uniform(0, .5, nc); sp_ = rs.uniform(.6, 1.4, nc); wn = np.stack([rs.uniform(.10, .26, nc), rs.uniform(-.06, .08, nc), rs.uniform(.02, .12, nc)], 1)
    def up(t):
        a = np.clip(t - tb, 0, None); an = a * 5.5 * sp_; c_, s_ = np.cos(an)[cid][:, None], np.sin(an)[cid][:, None]; k = ax[cid]; r = P0 - piece[cid]; rot = r * c_ + np.cross(k, r) * s_ + k * (k * r).sum(1, keepdims=True) * (1 - c_); tr = wn * (a ** 1.7)[:, None] + np.stack([0 * a, 0 * a, .012 * (np.sin(a * 6 + sp_ * 9) - np.sin(sp_ * 9)) - .035 * a * a], 1); leaf.data.vertices.foreach_set("co", (piece[cid] + rot * np.clip(1 - .06 * a, .5, 1)[cid][:, None] + tr[cid]).astype(np.float32).ravel()); leaf.data.update(); leaf.rotation_euler.x = math.radians(46 + 1.5 * math.sin(t * 7) * (t < 2.5))
        e = ss(1.7, 4.6, t); loc = mixv((X0 + .03, Y0 - .68, z0 + .86), (X0 + .10, Y0 - 1.70, z0 + 1.12), e); f = LP + Vector((0, 0, .01)); tg = f; cam_at(loc + shake(t * .4, .0011), tg, lerp(.50, .62, e), lerp(.58, .40, e), lerp(74, 47, e)); dK = (Vector((0, -6, 2)) - loc).length; fk = ss(2.3, 4.2, t); d0 = (f - loc).length; dof(1 / lerp(1 / d0, 1 / dK, fk), lerp(4.5, 5.6, e))
    return up

t_ = time.time(); from mathutils import Quaternion
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots_v3.py'), encoding='utf8').read(), 'shots_v3.py', 'exec'))
UP = {'S01': S01, 'S02': S02, 'S03': S03, 'S04': S04, 'S05': S05, 'S06A': S06A, 'S06B': S06B, 'S07': S07, 'A': A, 'B1': lambda: Bx(1), 'B2': lambda: Bx(2), 'B3': lambda: Bx(3), 'C': C_, 'D1': D1, 'D2': D2}[SH](); print("SIAP", SH, round(time.time() - t_, 1), flush=True)
def handler(sc, *_): UP((sc.frame_current - 1) / FPS)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler)
out = arg("--out")
if out:
    os.makedirs(out, exist_ok=True); given = arg("--frames"); fr = [int(x) for x in given.split(",")] if given else range(int(arg("--start", 1)), int(arg("--end", S.frame_end)) + 1, int(arg("--step", 1)))
    for f in fr:
        p = os.path.join(out, f"{SH}_{f:04d}.png")
        if not given and os.path.exists(p): continue
        t0 = time.time(); S.frame_set(f); ts = time.time() - t0; tmp = os.path.join(out, f"_tmp_{SH}_{f:04d}.png"); S.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, p); print(f"FRAME {SH} {f} set={ts:.1f} total={time.time()-t0:.1f}", flush=True)
