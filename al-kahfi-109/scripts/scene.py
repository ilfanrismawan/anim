"""Al-Kahfi 109: laut menjadi tinta. Satu shot 15 dtk, 1080x1920, 60 fps, Eevee.

blender -b --factory-startup -P scene.py -- --out DIR --frames 1,300 [--scale 50] [--samples 16]
blender -b --factory-startup -P scene.py -- --out DIR --start 1 --end 900      (lanjut otomatis, frame jadi dilewati)
"""
import bpy, math, os, sys, time, random
import numpy as np
from mathutils import Vector, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, DUR = 60, 15.0
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None): return A[A.index(k) + 1] if k in A else d

def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

# ------------------------------------------------------------------ dasar
S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S.render.engine = 'BLENDER_EEVEE'
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.render.resolution_percentage = int(arg("--scale", 100))
S.render.fps = FPS; S.frame_start, S.frame_end = 1, int(FPS * DUR)
S.eevee.taa_render_samples = int(arg("--samples", 16))
S.render.image_settings.file_format = 'PNG'
def tryset(o, k, v):
    try: setattr(o, k, v)
    except Exception as e: print("lewati", k, e)
tryset(S.eevee, "use_raytracing", True)
tryset(S.eevee, "ray_tracing_method", 'SCREEN')
tryset(S.eevee, "use_shadows", True)
tryset(S.view_settings, "view_transform", 'AgX')
tryset(S.view_settings, "look", 'AgX - Medium High Contrast')

class NT:
    """pembuat node ringkas"""
    def __init__(s, tree): s.t = tree
    def n(s, typ, inp=None, **kw):
        x = s.t.nodes.new(typ)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (inp or {}).items():
            sock = x.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
            else: sock.default_value = v
        return x
    def m(s, op, a, b=0.0, c=0.0, clamp=False):
        return s.n('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def rng(s, v, a, b, c=0.0, d=1.0):
        return s.n('ShaderNodeMapRange', {'Value': v, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d},
                   interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(s, f, a, b):
        x = s.n('ShaderNodeMix', data_type='RGBA')
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[2]

def new_mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, NT(m.node_tree)

HAZE = (0.215, 0.105, 0.075, 1)
def finish(m, N, shader, near=60, far=620):
    """kabut jarak: warna cakrawala, tanpa volume"""
    d = N.n('ShaderNodeCameraData').outputs['View Distance']
    f = N.rng(d, near, far, 0, 0.97)
    em = N.n('ShaderNodeEmission', {'Color': HAZE, 'Strength': 1.0}).outputs[0]
    mx = N.n('ShaderNodeMixShader', {0: f, 1: shader, 2: em}).outputs[0]
    N.n('ShaderNodeOutputMaterial', {'Surface': mx})

# ------------------------------------------------------------------ langit
W = bpy.data.worlds.new("Langit"); S.world = W
if W.node_tree is None: W.use_nodes = True
W.node_tree.nodes.clear(); N = NT(W.node_tree)
dirv = N.n('ShaderNodeTexCoord').outputs['Generated']
sep = N.n('ShaderNodeSeparateXYZ', {0: dirv}); X, Y, Z = sep.outputs
ramp = N.n('ShaderNodeValToRGB', {0: N.rng(Z, -0.02, 0.95)}); cr = ramp.color_ramp
ramp.inputs[0].default_value = 0
lin = N.m('MULTIPLY', Z, 1.0, clamp=True); W.node_tree.links.new(lin, ramp.inputs[0])
stops = [(0.0, (0.30, 0.135, 0.075)), (0.05, (0.27, 0.115, 0.085)), (0.14, (0.125, 0.075, 0.105)),
         (0.30, (0.036, 0.040, 0.085)), (0.55, (0.010, 0.016, 0.044)), (1.0, (0.003, 0.006, 0.02))]
while len(cr.elements) < len(stops): cr.elements.new(0.5)
for e, (p, c) in zip(cr.elements, stops): e.position = p; e.color = (*c, 1)
sky = ramp.outputs[0]
# pendar matahari yang baru terbenam (kiri cakrawala)
sd = Vector((-0.20, 1, 0.005)).normalized()
dot = N.n('ShaderNodeVectorMath', {0: dirv, 1: sd}, operation='DOT_PRODUCT').outputs['Value']
glow = N.m('POWER', N.m('MAXIMUM', dot, 0.0), 22.0)
glow = N.m('MULTIPLY', glow, N.rng(Z, 0.40, 0.0))
sky = N.n('ShaderNodeVectorMath', {0: sky, 1: N.n('ShaderNodeVectorMath', {0: (0.75, 0.27, 0.075), 'Scale': glow},
          operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
# awan: proyeksi bidang datar agar menipis ke cakrawala
h = N.m('ADD', N.m('MAXIMUM', Z, 0.0), 0.09)
drift = N.n('ShaderNodeValue'); drift.name = 'drift'
uv = N.n('ShaderNodeCombineXYZ', {0: N.m('DIVIDE', X, h), 1: N.m('ADD', N.m('DIVIDE', Y, h), drift.outputs[0]), 2: N.m('MULTIPLY', drift.outputs[0], 0.4)}).outputs[0]
cn = N.n('ShaderNodeTexNoise', {'Vector': uv, 'Scale': 0.62, 'Detail': 9.0, 'Roughness': 0.60, 'Distortion': 0.5}).outputs[0]
dens = N.m('MULTIPLY', N.rng(cn, 0.50, 0.74), N.m('MULTIPLY', N.rng(Z, 0.01, 0.07), N.rng(Z, 0.80, 0.25)))
lit = N.mix(N.rng(Z, 0.05, 0.42), (0.62, 0.225, 0.10, 1), (0.035, 0.032, 0.060, 1))
lit = N.mix(N.rng(cn, 0.60, 0.80), lit, (0.040, 0.028, 0.045, 1))
sky = N.mix(N.m('MULTIPLY', dens, 0.85), sky, lit)
# bintang
stars_v = N.n('ShaderNodeValue'); stars_v.name = 'stars'
tot = None
for sc, r, g in ((95, 0.10, 5.0), (210, 0.13, 1.8)):
    v = N.n('ShaderNodeTexVoronoi', {'Vector': dirv, 'Scale': float(sc)})
    core = N.m('POWER', N.rng(v.outputs['Distance'], r, 0.0), 2.0)
    br = N.m('POWER', N.n('ShaderNodeSeparateColor', {0: v.outputs['Color']}).outputs[0], 5.0)
    s_ = N.m('MULTIPLY', N.m('MULTIPLY', core, br), g * 3)
    tot = s_ if tot is None else N.m('ADD', tot, s_)
band = N.n('ShaderNodeVectorMath', {0: dirv, 1: Vector((0.80, -0.25, 0.42)).normalized()}, operation='DOT_PRODUCT').outputs['Value']
bandm = N.m('EXPONENT', N.m('MULTIPLY', N.m('MULTIPLY', band, band), -26.0))
mw = N.n('ShaderNodeTexNoise', {'Vector': dirv, 'Scale': 5.5, 'Detail': 10.0, 'Roughness': 0.66}).outputs[0]
milky = N.m('MULTIPLY', N.m('MULTIPLY', bandm, N.rng(mw, 0.44, 0.80)), 0.055)
mask = N.m('MULTIPLY', N.m('MULTIPLY', stars_v.outputs[0], N.rng(Z, 0.10, 0.45)), N.m('SUBTRACT', 1.0, N.m('MULTIPLY', dens, 0.9)))
starc = N.n('ShaderNodeVectorMath', {0: (1.0, 0.86, 0.66), 'Scale': N.m('MULTIPLY', N.m('ADD', tot, milky), mask)}, operation='SCALE').outputs[0]
sky = N.n('ShaderNodeVectorMath', {0: sky, 1: starc}, operation='ADD').outputs[0]
N.n('ShaderNodeOutputWorld', {'Surface': N.n('ShaderNodeBackground', {'Color': sky, 'Strength': 1.0}).outputs[0]})

# ------------------------------------------------------------------ grid perspektif
def grid(name, ny, nx, y0, y1, zf=None):
    """baris makin renggang menjauh dari kamera, lebar mengikuti kerucut pandang"""
    ys = y0 * (y1 / y0) ** np.linspace(0, 1, ny)
    u = np.linspace(-1, 1, nx)
    P = np.zeros((ny, nx, 3), np.float32)
    P[..., 0] = u[None] * (ys[:, None] * 0.62 + 4); P[..., 1] = ys[:, None]
    if zf is not None: P[..., 2] = zf(P[..., 0], P[..., 1])
    i = np.arange(ny * nx).reshape(ny, nx)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.reshape(-1, 3).tolist(), [], q.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); me.update()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

# ------------------------------------------------------------------ dasar laut
def terrain(x, y):
    out = np.empty(x.shape, np.float32); fx, fy = x.ravel(), y.ravel(); r = out.ravel()
    for k in range(fx.size):
        p = Vector((fx[k], fy[k], 0))
        a = noise.fractal(p * 0.035 + Vector((3.1, 7.7, 0)), 1.0, 2.0, 5)
        b = noise.ridged_multi_fractal(p * 0.055 + Vector((9, 2, 1)), 0.9, 2.1, 6, 1.0, 2.0)
        c = noise.fractal(p * 0.5, 0.9, 2.1, 4)
        r[k] = -7.6 + 1.9 * a + 1.15 * b + 0.16 * c
    # lembah di tengah menuntun mata ke tulisan
    out = r.reshape(x.shape); out += np.clip(np.abs(x) / (y * 0.3 + 5), 0, 1.6) ** 2 * 1.4 - 0.8
    return np.minimum(out, -2.2 + 0.25 * np.sin(x))
bed = grid("DasarLaut", 420, 300, 5.0, 900.0, terrain)
ZMIN = min(v.co.z for v in bed.data.vertices)
m, N = new_mat("DasarLaut")
geo = N.n('ShaderNodeNewGeometry'); pos = geo.outputs['Position']
n1 = N.n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': 0.5, 'Detail': 9.0, 'Roughness': 0.62}).outputs[0]
n2 = N.n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': 5.0, 'Detail': 7.0, 'Roughness': 0.7}).outputs[0]
warp = N.n('ShaderNodeVectorMath', {0: pos, 1: N.n('ShaderNodeVectorMath', {0: N.n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': 0.9, 'Detail': 4.0}).outputs[1], 'Scale': 0.9}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
ck = N.n('ShaderNodeTexVoronoi', {'Vector': warp, 'Scale': 0.85}, feature='DISTANCE_TO_EDGE').outputs['Distance']
ck2 = N.n('ShaderNodeTexVoronoi', {'Vector': warp, 'Scale': 3.1}, feature='DISTANCE_TO_EDGE').outputs['Distance']
crack = N.m('MULTIPLY', N.rng(ck, 0.0, 0.055), N.rng(ck2, -0.03, 0.05))
col = N.mix(n1, (0.030, 0.024, 0.022, 1), (0.150, 0.112, 0.088, 1))
col = N.mix(N.rng(n2, 0.35, 0.7), col, (0.085, 0.066, 0.055, 1))
col = N.mix(crack, (0.004, 0.004, 0.005, 1), col)
hgt = N.m('ADD', N.m('MULTIPLY', n2, 0.35), N.m('MULTIPLY', crack, 0.5))
bump = N.n('ShaderNodeBump', {'Height': hgt, 'Strength': N.rng(N.n('ShaderNodeCameraData').outputs['View Distance'], 15, 160, 0.75, 0.12), 'Distance': 0.35}).outputs[0]
wet = N.n('ShaderNodeValue'); wet.name = 'wet'
wn = N.m('MULTIPLY', wet.outputs[0], N.rng(N.n('ShaderNodeSeparateXYZ', {0: pos}).outputs[2], -4.0, -8.0, 0.55, 1.0))
col = N.mix(N.m('MULTIPLY', wn, 0.72), col, (0.004, 0.005, 0.009, 1))
bs = N.n('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': N.m('SUBTRACT', 0.92, N.m('MULTIPLY', wn, 0.62)), 'Normal': bump})
finish(m, N, bs.outputs[0]); bed.data.materials.append(m)

# batu di dasar laut
random.seed(9)
bv = np.array([v.co[:] for v in bed.data.vertices])
rocks = []
for k in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1); r = bpy.context.object; r.name = f"Batu{k}"
    for v in r.data.vertices:
        p = v.co + Vector((k * 11, 0, 0))
        d = 1 + 0.42 * noise.fractal(p * 0.9, 1, 2, 3) + 0.10 * noise.fractal(p * 4, 1, 2, 3)
        v.co = Vector((v.co.x * 1.25, v.co.y, v.co.z * 0.68)) * d
    r.data.polygons.foreach_set("use_smooth", np.ones(len(r.data.polygons), bool)); r.data.materials.append(m); rocks.append(r)
for k in range(150):
    i = random.randrange(int(len(bv) * 0.62)); p = bv[i]
    if abs(p[0]) < 1.5 and p[1] < 12: continue
    o = bpy.data.objects.new("Batu", rocks[k % 4].data); S.collection.objects.link(o)
    s = random.uniform(0.12, 0.55) * (1 + p[1] / 45); s = min(s, 2.4)
    o.location = (p[0], p[1], p[2] + s * 0.15); o.scale = (s, s, s); o.rotation_euler = (random.uniform(-.3, .3), random.uniform(-.3, .3), random.uniform(0, 6.3))
for r in rocks: bpy.data.objects.remove(r)

# ------------------------------------------------------------------ laut tinta
sea = grid("LautTinta", 620, 420, 4.0, 900.0)
oc = sea.modifiers.new("Ocean", 'OCEAN')
oc.geometry_mode = 'DISPLACE'; oc.spatial_size = 64; oc.resolution = 14; oc.viewport_resolution = 14
oc.wave_scale = 0.85; oc.choppiness = 1.15; oc.wind_velocity = 8.5; oc.wave_scale_min = 0.05
oc.wave_alignment = 0.35; oc.wave_direction = math.radians(250); oc.random_seed = 4
oc.use_foam = True; oc.foam_layer_name = "foam"; oc.foam_coverage = -0.12
# muka air: rendah/tinggi dipisahkan garis depan ombak yang bergerak
ng = bpy.data.node_groups.new("MukaAir", 'GeometryNodeTree')
ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
G = NT(ng)
def val(name):
    v = G.n('ShaderNodeValue'); v.name = name; return v.outputs[0]
vnear, vfar, vfront, vcrest = val('near'), val('far'), val('front'), val('crest')
gp = G.n('GeometryNodeInputPosition').outputs[0]
gx, gy, gz = G.n('ShaderNodeSeparateXYZ', {0: gp}).outputs
wob = G.n('ShaderNodeTexNoise', {'Vector': G.n('ShaderNodeCombineXYZ', {0: gx}).outputs[0], 'Scale': 0.09, 'Detail': 3.0}).outputs[0]
dy = G.m('SUBTRACT', gy, G.m('ADD', vfront, G.m('MULTIPLY', G.m('SUBTRACT', wob, 0.5), 16.0)))
chop = G.n('ShaderNodeTexNoise', {'Vector': G.n('ShaderNodeCombineXYZ', {0: gx, 1: gy, 2: G.m('MULTIPLY', vfront, 0.12)}).outputs[0], 'Scale': 0.42, 'Detail': 6.0, 'Roughness': 0.6}).outputs[0]
# lidah air tipis di depan, lalu badan ombak landai di belakangnya
f = G.m('ADD', G.m('MULTIPLY', G.rng(dy, -1.0, 7.0), 0.30), G.m('MULTIPLY', G.rng(dy, 2.0, 38.0), 0.70))
edge = G.m('MULTIPLY', G.rng(dy, -1.0, 4.0), G.rng(dy, 46.0, 14.0))
z = G.m('ADD', vnear, G.m('MULTIPLY', G.m('SUBTRACT', vfar, vnear), f))
cd = G.m('DIVIDE', G.m('SUBTRACT', dy, 24.0), 10.0)
crest = G.m('MULTIPLY', G.m('EXPONENT', G.m('MULTIPLY', G.m('MULTIPLY', cd, cd), -1.0)), vcrest)
z = G.m('ADD', G.m('ADD', z, crest), G.m('MULTIPLY', G.m('MULTIPLY', G.m('SUBTRACT', chop, 0.45), 1.3), G.m('MULTIPLY', edge, G.m('MINIMUM', vcrest, 1.0))))
# permukaan yang turun menjadi lebih tenang
amp = val('amp')
newz = G.m('ADD', G.m('MULTIPLY', gz, amp), z)
newp = G.n('ShaderNodeCombineXYZ', {0: gx, 1: gy, 2: newz}).outputs[0]
sp = G.n('GeometryNodeSetPosition', {'Geometry': G.n('NodeGroupInput').outputs[0], 'Position': newp}).outputs[0]
fo = G.m('MULTIPLY', G.m('MULTIPLY', G.m('ADD', G.rng(dy, 9.0, 0.0), G.m('MULTIPLY', edge, G.rng(chop, 0.50, 0.72, 0.0, 0.45))), G.rng(dy, -1.5, 0.5)), G.m('MINIMUM', vcrest, 1.0))
st = G.n('GeometryNodeStoreNamedAttribute', {'Geometry': sp, 'Name': 'surge', 'Value': fo}, data_type='FLOAT', domain='POINT').outputs[0]
G.n('NodeGroupOutput', {0: st})
sea.modifiers.new("MukaAir", 'NODES').node_group = ng

m, N = new_mat("Tinta")
pos = N.n('ShaderNodeNewGeometry').outputs['Position']
rip = N.n('ShaderNodeValue'); rip.name = 'rip'
rp = N.n('ShaderNodeVectorMath', {0: pos, 1: N.n('ShaderNodeCombineXYZ', {0: rip.outputs[0], 1: N.m('MULTIPLY', rip.outputs[0], -0.6), 2: N.m('MULTIPLY', rip.outputs[0], 0.8)}).outputs[0]}, operation='ADD').outputs[0]
r1 = N.n('ShaderNodeTexNoise', {'Vector': rp, 'Scale': 1.7, 'Detail': 5.0, 'Roughness': 0.55, 'Distortion': 0.4}).outputs[0]
dist = N.n('ShaderNodeCameraData').outputs['View Distance']
bump = N.n('ShaderNodeBump', {'Height': r1, 'Strength': N.rng(dist, 5, 130, 0.42, 0.05), 'Distance': 0.16}).outputs[0]
fm = N.n('ShaderNodeSeparateColor', {0: N.n('ShaderNodeAttribute', attribute_name="foam").outputs['Color']}).outputs[0]
sg = N.n('ShaderNodeAttribute', attribute_name="surge").outputs['Fac']
br = N.n('ShaderNodeTexNoise', {'Vector': rp, 'Scale': 5.5, 'Detail': 10.0, 'Roughness': 0.78, 'Distortion': 1.2}).outputs[0]
foam = N.m('MULTIPLY', N.m('MAXIMUM', N.m('MULTIPLY', fm, 0.55), N.m('MULTIPLY', sg, 1.1)), N.rng(br, 0.46, 0.70), clamp=True)
ink = N.n('ShaderNodeBsdfPrincipled', {'Base Color': (0.0022, 0.0028, 0.0060, 1), 'Roughness': N.rng(dist, 10, 250, 0.07, 0.26), 'IOR': 1.38, 'Normal': bump}).outputs[0]
fb = N.n('ShaderNodeBsdfPrincipled', {'Base Color': (0.050, 0.050, 0.064, 1), 'Roughness': 0.6, 'Normal': bump}).outputs[0]
finish(m, N, N.n('ShaderNodeMixShader', {0: foam, 1: ink, 2: fb}).outputs[0], near=90)
sea.data.materials.append(m)

# ------------------------------------------------------------------ tulisan
TY = 30.0                                   # jarak bidang tulisan
LINES = [(-0.9, 2.6), (2.75, 5.4), (5.7, 7.9), (8.2, 10.8)]
BBOX = [(267, 1798), (233, 1829), (211, 1841), (372, 1693)]
PW, PH = 27.0, 27.0 * 440 / 2048
TOPZ, STEP = 25.6, 5.0
TX = -0.55                                  # sedikit ke kiri, menjauhi kolom tombol
texts = []
for i in range(4):
    me = bpy.data.meshes.new(f"Baris{i+1}")
    me.from_pydata([(-PW/2, 0, -PH/2), (PW/2, 0, -PH/2), (PW/2, 0, PH/2), (-PW/2, 0, PH/2)], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new();
    for l, c in zip(uvl.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    o = bpy.data.objects.new(f"Baris{i+1}", me); S.collection.objects.link(o)
    o.location = (TX, TY, TOPZ - STEP * i); o.visible_shadow = False
    m, N = new_mat(f"Emas{i+1}"); m.surface_render_method = 'BLENDED'
    uvn = N.n('ShaderNodeTexCoord').outputs['UV']
    img = bpy.data.images.load(os.path.join(ROOT, "assets", f"line{i+1}.png")); img.colorspace_settings.name = 'Non-Color'
    a = N.n('ShaderNodeTexImage', {'Vector': uvn}, image=img, extension='CLIP').outputs[0]
    head = N.n('ShaderNodeValue'); head.name = 'head'      # posisi u ujung tulisan (kanan ke kiri)
    u = N.n('ShaderNodeSeparateXYZ', {0: uvn}).outputs[0]
    ed = N.m('SUBTRACT', u, head.outputs[0])
    rev = N.rng(ed, -0.004, 0.02)
    hot = N.m('EXPONENT', N.m('MULTIPLY', N.m('MAXIMUM', ed, 0.0), -9.0))
    al = N.m('MULTIPLY', a, rev)
    c = N.mix(hot, (1.0, 0.42, 0.065, 1), (1.0, 0.70, 0.32, 1))
    em = N.n('ShaderNodeEmission', {'Color': c, 'Strength': N.m('ADD', 1.55, N.m('MULTIPLY', hot, 4.0))}).outputs[0]
    N.n('ShaderNodeOutputMaterial', {'Surface': N.n('ShaderNodeMixShader', {0: al, 1: N.n('ShaderNodeBsdfTransparent').outputs[0], 2: em}).outputs[0]})
    me.materials.append(m); texts.append((o, head))

# ------------------------------------------------------------------ aliran tinta + tetes
NP = 90
cu = bpy.data.curves.new("AliranTinta", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = 3
strands = []
for k in range(3):
    s = cu.splines.new('POLY'); s.points.add(NP - 1); strands.append(s)
stream = bpy.data.objects.new("AliranTinta", cu); S.collection.objects.link(stream); stream.visible_shadow = False
m, N = new_mat("AliranTinta")
zz = N.n('ShaderNodeSeparateXYZ', {0: N.n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]
tipz = N.n('ShaderNodeValue'); tipz.name = 'tipz'
heat = N.m('POWER', N.rng(N.m('SUBTRACT', tipz.outputs[0], zz), 9.0, 0.0), 1.6)
bs = N.n('ShaderNodeBsdfPrincipled', {'Base Color': (0.004, 0.005, 0.010, 1), 'Roughness': 0.08, 'IOR': 1.4, 'Emission Color': (1, 0.55, 0.16, 1), 'Emission Strength': N.m('MULTIPLY', heat, 5.0)})
N.n('ShaderNodeOutputMaterial', {'Surface': bs.outputs[0]}); cu.materials.append(m); mstream = m
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1); d0 = bpy.context.object
d0.data.polygons.foreach_set("use_smooth", np.ones(len(d0.data.polygons), bool)); d0.data.materials.append(m)
drops = [d0]
for k in range(69):
    o = bpy.data.objects.new("Tetes", d0.data); S.collection.objects.link(o); drops.append(o)
rd = random.Random(3); DP = [(rd.random(), rd.uniform(0.10, 0.20), rd.uniform(-1, 1), rd.uniform(-1, 1), rd.uniform(0.35, 1.0)) for _ in drops]
for o in drops: o.visible_shadow = False

# ------------------------------------------------------------------ cahaya
def light(name, typ, energy, color, loc, rot=(0, 0, 0), **kw):
    l = bpy.data.lights.new(name, typ); l.energy = energy; l.color = color
    for k, v in kw.items(): tryset(l, k, v)
    o = bpy.data.objects.new(name, l); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
sun = light("SisaSenja", 'SUN', 1.5, (1.0, 0.52, 0.26), (0, 0, 0), angle=math.radians(7), specular_factor=0.10)
sun.rotation_euler = Vector((0.22, -1, -0.15)).to_track_quat('-Z', 'Y').to_euler()
fill = light("LangitDingin", 'SUN', 0.35, (0.45, 0.58, 1.0), (0, 0, 0), angle=math.radians(40), use_shadow=False)
fill.rotation_euler = Vector((-0.3, 0.5, -1)).to_track_quat('-Z', 'Y').to_euler()
tipl = light("CahayaUjung", 'POINT', 3000, (1.0, 0.60, 0.22), (0, TY, 10), shadow_soft_size=0.6, use_shadow=False)
txtl = light("CahayaTulisan", 'AREA', 0, (1.0, 0.58, 0.20), (TX, TY - 0.5, 15), shape='RECTANGLE', size=18, size_y=12, use_shadow=False, specular_factor=0.0)
txtl.rotation_euler = Vector((0, -0.75, -1)).to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------------------------ kamera
cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); S.collection.objects.link(cam); S.camera = cam
cam.data.lens = 24; cam.data.clip_end = 3000; cam.data.clip_start = 0.1

# ------------------------------------------------------------------ waktu -> keadaan
def level(t):
    """(muka air dekat, muka air jauh, garis depan, tinggi puncak, amplitudo)"""
    dry = ZMIN - 2.5
    if t < 7.4:                                      # laut pertama: turun sejak detik 0
        z = lerp(0.0, dry, 0.10 * ss(-0.5, 2.6, t) + 0.90 * ss(1.7, 5.7, t))
        return z, z, -500, 0, lerp(1.0, 0.45, ss(2, 5, t))
    front = lerp(330, -60, ss(6.9, 10.6, t) ** 0.8)  # laut kedua: datang dari cakrawala
    hi = -0.6
    if t > 10.4: hi = lerp(-0.6, dry, ss(10.4, 13.4, t))
    return (dry, hi, front, 1.5 * (1 - ss(9.8, 10.6, t)), lerp(0.95, 0.4, ss(10.6, 13, t)))

def tip(t):
    """ujung tulisan pada saat t: (x, z, menulis 0..1)"""
    for i, (a, b) in enumerate(LINES):
        if t <= b or i == 3:
            u0, u1 = BBOX[i][1] / 2048 + .01, BBOX[i][0] / 2048 - .01
            p = min(1, max(0, (t - a) / (b - a)))
            u = lerp(u0, u1, p); x = TX + (u - 0.5) * PW; z = TOPZ - STEP * i - 0.2
            if t < a and i > 0:                       # pindah ke baris berikut
                pb = LINES[i-1][1]; q = ss(pb, a, t)
                xe = TX + (BBOX[i-1][0] / 2048 - .01 - 0.5) * PW
                x = lerp(xe, x, q); z = lerp(z + STEP, z, q)
            return x, z, 1 - ss(b, b + 0.5, t)

def update(scene, *_):
    t = (scene.frame_current - 1) / FPS
    near, far, front, crest_, amp_ = level(t)
    nd = ng.nodes
    for k, v in zip(('near', 'far', 'front', 'crest', 'amp'), (near, far, front, crest_, amp_)): nd[k].outputs[0].default_value = v
    oc.time = 2.0 + t * 0.95
    bpy.data.materials["Tinta"].node_tree.nodes['rip'].outputs[0].default_value = t * 0.35
    bpy.data.materials["DasarLaut"].node_tree.nodes['wet'].outputs[0].default_value = max(1 - 0.55 * ss(5.0, 8.0, t) * (t < 9), 0.45)
    wn_ = W.node_tree.nodes
    wn_['drift'].outputs[0].default_value = t * 0.018
    wn_['stars'].outputs[0].default_value = 0.25 + 1.9 * ss(9.5, 13.5, t)
    for i, (o, head) in enumerate(texts):
        a, b = LINES[i]; u0, u1 = BBOX[i][1] / 2048 + .01, BBOX[i][0] / 2048 - .01
        p = (t - a) / (b - a)
        head.outputs[0].default_value = lerp(u0, u1, p) if p < 1 else u1 - (p - 1) * 0.35
        o.hide_render = p < 0
    x, z, on = tip(t)
    tipl.location = (x, TY - 0.7, z); tipl.data.energy = 3500 * on
    done = sum(min(1, max(0, (t - a) / (b - a))) for a, b in LINES)
    txtl.data.energy = 1100 * done
    # tinta mengalir selama ada laut di bawah tulisan
    wl = near if front > TY - 15 else far
    sea.hide_render = max(near, far) < ZMIN - 2.0
    flow = max(1 - ss(4.6, 5.4, t), ss(9.0, 9.6, t) * (1 - ss(10.7, 11.3, t)))
    stream.hide_render = flow < 0.01
    mstream.node_tree.nodes['tipz'].outputs[0].default_value = z
    base = max(wl, ZMIN)
    def path(s, k=0):
        w = (1 - s) ** 0.8 * min(1, s * 14 + .25)
        px = x + (TX * 0.4 - x) * (1 - s) ** 1.7 + 0.75 * w * math.sin(s * 7 - t * 2.3 + k * 2.1) + 0.22 * w * math.sin(s * 19 - t * 4.1 + k)
        py = TY - 0.25 - 2.2 * (1 - s) + 0.6 * w * math.cos(s * 8 - t * 2.0 + k * 2.1)
        return px, py, lerp(base - 0.6, z, s)
    for k, sp_ in enumerate(strands):
        for j in range(NP):
            s = j / (NP - 1)
            pulse = 1 + 0.35 * math.sin(s * 26 - t * 9 + k * 2) + 0.2 * math.sin(s * 57 - t * 15 + k)
            rad = (0.21, 0.09, 0.065)[k] * pulse * (0.28 + 0.72 * (1 - s) ** 0.7) + 0.55 * math.exp(-s * 26) * (k == 0)
            sp_.points[j].co = (*path(s, k), 1); sp_.points[j].radius = max(0.004, rad * flow)
    cu.update_tag()
    for o, (ph, spd, ox, oy, sz) in zip(drops, DP):
        s = (ph + t * spd * 1.6) % 1.0
        px, py, pz = path(s)
        sp_ = 0.9 * (1 - s) + 0.12
        o.location = (px + ox * sp_, py + oy * sp_, pz)
        r = 0.10 * sz * (1 - 0.6 * s) * flow * min(1, s * 12); o.scale = (r, r, r * 1.5); o.hide_render = r < 0.004
    # kamera: maju pelan, lalu menengadah ke bintang
    e = ss(10.9, 15.2, t)
    sway = Vector((0.10 * math.sin(t * 0.7), 0, 0.07 * math.sin(t * 0.9 + 1)))
    cam.location = Vector((0, lerp(-3.2, 0.0, t / DUR), 3.4 + 0.3 * e)) + sway
    pitch = lerp(11.5, 26.0, e) + 0.12 * math.sin(t * 0.8)
    cam.rotation_euler = (math.radians(90 + pitch), math.radians(0.15 * math.sin(t * 0.5)), math.radians(0.2 * math.sin(t * 0.6)))

bpy.app.handlers.frame_change_pre.clear()
bpy.app.handlers.frame_change_pre.append(update)
print("ZMIN", ZMIN)

if arg("--blend"):
    S.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=arg("--blend"))
out = arg("--out")
if out:
    os.makedirs(out, exist_ok=True)
    fr = [int(x) for x in arg("--frames").split(",")] if arg("--frames") else range(int(arg("--start", 1)), int(arg("--end", 900)) + 1, int(arg("--step", 1)))
    for f in fr:
        p = os.path.join(out, f"f_{f:04d}.png")
        if not arg("--frames") and os.path.exists(p): continue
        t0 = time.time(); S.frame_set(f)
        S.render.filepath = os.path.join(out, f"_tmp_{f:04d}.png"); bpy.ops.render.render(write_still=True)
        os.replace(S.render.filepath, p); print(f"FRAME {f} {time.time()-t0:.1f}s", flush=True)
