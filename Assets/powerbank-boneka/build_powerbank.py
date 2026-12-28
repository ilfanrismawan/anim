"""Power bank boneka 20000 mAh (4 kabel) - Blender 5.2, headless.
blender -b --factory-startup -P build_powerbank.py
Dimodelkan dalam mm lalu diskalakan ke meter. Depan = -Y, atas = +Z, origin = tengah-bawah.
Ukuran adalah estimasi dari foto/video produk, bukan data pabrik.
"""
import bpy, bmesh, math, os
from mathutils import Matrix, Vector
OUT = os.path.dirname(os.path.abspath(__file__))
W, H, T = 68.0, 82.0, 26.0
BACK, FRONT = T/2, -T/2
CABLES = [("Lightning", 11.4), ("TypeC", 1.6), ("Micro", -8.2), ("USB", -18.4)]
HEAD_TOP, HEAD_BOT = 29.0, 20.0
COLORS = {0: ("pink", "F6CDC1"), 1: ("putih", "F2F1EF"), 2: ("hitam", "0B0B0D"), 3: ("ungu", "C9B2EA")}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.render.fps = 60
COL = bpy.data.collections.new("PB_PowerBank"); scene.collection.children.link(COL)

# ---------- root & kontrol ----------
root = bpy.data.objects.new("PB_Root", None); COL.objects.link(root)
root.empty_display_size = .03
def prop(name, val, lo, hi, desc):
    root[name] = val
    root.id_properties_ui(name).update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=desc)
prop("warna", 0, 0, 3, "0 pink, 1 putih, 2 hitam, 3 ungu")
prop("led", 3, 0, 4, "Jumlah LED indikator yang menyala")
prop("senter", 0.0, 0.0, 1.0, "Senter mati-nyala")
for i, (n, _) in enumerate(CABLES):
    prop("kabel_%d" % (i+1), 0.0, 0.0, 1.0, "Kabel %s: 0 tersimpan, 1 ditarik ke atas" % n)

def drive(owner, path, expr, var, index=-1):
    d = (owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)).driver
    d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = "v"
    v.targets[0].id = root; v.targets[0].data_path = '["%s"]' % var
    d.expression = expr

# ---------- material ----------
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)
def mat(name, hexc, rough=.4, metal=0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = lin(hexc); m.diffuse_color = lin(hexc)
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = lin(emit)
    return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def shell_mat(name, rough):
    m = mat(name, COLORS[0][1], rough); nt = m.node_tree; prev = None
    for k in range(1, 4):
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.location = (-900+k*200, 0)
        a = [s for s in mix.inputs if s.name == 'A' and s.type == 'RGBA'][0]
        b = [s for s in mix.inputs if s.name == 'B' and s.type == 'RGBA'][0]
        o = [s for s in mix.outputs if s.type == 'RGBA'][0]
        if prev: nt.links.new(prev, a)
        else: a.default_value = lin(COLORS[0][1])
        b.default_value = lin(COLORS[k][1])
        drive(mix.inputs[0], "default_value", "1 if v >= %d else 0" % k, "warna")
        prev = o
    nt.links.new(prev, bsdf(m).inputs['Base Color'])
    return m
M_SHELL = shell_mat("PB_Shell", .36)
M_CABLE = shell_mat("PB_KabelSilikon", .5)
M_GOLD = mat("PB_Emas", "F3CF9C", .2, 1)
M_CONTACT = mat("PB_KontakEmas", "E8BE4A", .25, 1)
M_METAL = mat("PB_KonektorMetal", "C9CBD0", .22, 1)
M_DARK = mat("PB_PortHitam", "0A0A0C", .45)
M_BEAR = mat("PB_BonekaPutih", "FAF8F4", .42)
M_INK = mat("PB_TintaHitam", "101012", .5)
M_LABEL = mat("PB_TeksLabel", "8E7F94", .6)
M_WHITE = mat("PB_IsolatorPutih", "EDEDED", .5)
M_LENS = mat("PB_LensaSenter", "F4F6FA", .12, 0, "DCE8FF")
drive(bsdf(M_LENS).inputs['Emission Strength'], "default_value", "v*25", "senter")
M_LED = []
for i in range(4):
    m = mat("PB_LED_%d" % (i+1), "D8B4AC", .3, 0, "FFE3E8"); M_LED.append(m)
    drive(bsdf(m).inputs['Emission Strength'], "default_value", "6 if v >= %d else 0" % (i+1), "led")
# kaca bening: tembus pandang + pantulan (stabil di Eevee, tanpa refraksi)
M_GLASS = bpy.data.materials.new("PB_KacaBening"); M_GLASS.use_nodes = True
nt = M_GLASS.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader')
tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); fr = nt.nodes.new('ShaderNodeFresnel')
gl.inputs['Roughness'].default_value = .04; fr.inputs['IOR'].default_value = 1.45
nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1])
nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface'])
M_GLASS.surface_render_method = 'BLENDED'; M_GLASS.diffuse_color = (1, 1, 1, .15)

# ---------- helper mesh ----------
def obj(name, verts, faces, m=None, smooth=35):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob)
    if m: me.materials.append(m)
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    return ob
def only(ob):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
def apply(ob, mod): only(ob); bpy.ops.object.modifier_apply(modifier=mod.name)
def boolean(ob, cut, op='DIFFERENCE', keep=False):
    m = ob.modifiers.new("b", 'BOOLEAN'); m.object = cut; m.operation = op; m.solver = 'EXACT'; m.use_self = True
    apply(ob, m)
    if not keep: bpy.data.objects.remove(cut, do_unlink=True)
def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for x in obs: x.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join()
    obs[0].name = name; obs[0].data.name = name; return obs[0]
def rr(cx, cy, w, h, r, n=8):
    r = min(r, w/2-1e-4, h/2-1e-4); p = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n+1):
            a = math.radians(a0+90*i/n)
            p.append((cx+sx*(w/2-r)+r*math.cos(a), cy+sy*(h/2-r)+r*math.sin(a)))
    return p
def loft(name, rings, m=None, smooth=35, close=False):
    n = len(rings[0]); v = [p for r in rings for p in r]; f = []
    for i in range(len(rings) - (0 if close else 1)):
        j = (i+1) % len(rings)
        f += [(i*n+k, i*n+(k+1) % n, j*n+(k+1) % n, j*n+k) for k in range(n)]
    if not close: f += [tuple(range(n)), tuple(range((len(rings)-1)*n, len(rings)*n))]
    return obj(name, v, f, m, smooth)
def prism(name, pts, y0, y1, m=None, axis='Y'):
    mp = (lambda a, b, d: (a, d, b)) if axis == 'Y' else (lambda a, b, d: (d, a, b))
    return loft(name, [[mp(a, b, y0) for a, b in pts], [mp(a, b, y1) for a, b in pts]], m)
def softbox(name, c, d, bev, m, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*d[0]+c[0], v.co.y*d[1]+c[1], v.co.z*d[2]+c[2]))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, profile=.5, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(50))
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); return ob
def revolve(name, prof, cx, cz, m, n=96, close=False):
    """prof: list (radius, y) mengelilingi sumbu Y"""
    rings = [[(cx+r*math.cos(2*math.pi*k/n), y, cz+r*math.sin(2*math.pi*k/n)) for k in range(n)] for r, y in prof]
    return loft(name, rings, m, 60, close)

# ---------- jalur kabel (bidang YZ) ----------
CR = 8.0; CTOP = H-.1; CBY = BACK-1.0
def cable_path(y0=-4.3, z_end=HEAD_TOP-1.5):
    p = [(y0+(4-y0)*i/9, CTOP) for i in range(9)]
    p += [(4+CR*math.sin(math.radians(a)), CTOP-CR+CR*math.cos(math.radians(a))) for a in [90*i/18 for i in range(19)]]
    z0 = CTOP-CR
    p += [(CBY, z0+(z_end-z0)*i/14) for i in range(1, 15)]
    return p
def sweep(name, path, x, w, lo, hi, r, m):
    rings = []
    for i, (y, z) in enumerate(path):
        a = path[max(i-1, 0)]; b = path[min(i+1, len(path)-1)]
        d = Vector((b[0]-a[0], b[1]-a[1])).normalized(); nrm = (-d.y, d.x)  # normal ke luar
        rings.append([(x+u, y+nrm[0]*v, z+nrm[1]*v) for u, v in rr(0, (lo+hi)/2, w, hi-lo, r, 4)])
    return loft(name, rings, m)

# ---------- bodi ----------
prof = []   # (y, inset)
N = 14; DEP, INS, RC = 9.0, 8.0, 11.0
for i in range(N+1):
    a = math.pi/2*i/N; prof.append((FRONT+DEP*(1-math.sin(a)), INS*(1-math.cos(a))))
prof.reverse()
SEAM = 3.2
prof += [(SEAM-.25, 0), (SEAM-.12, .3), (SEAM+.12, .3), (SEAM+.25, 0)]
for i in range(N+1):
    a = math.pi/2*i/N; prof.append((BACK-DEP*(1-math.sin(a)), INS*(1-math.cos(a))))
body = loft("PB_Body", [[(x, y, z) for x, z in rr(0, H/2, W-2*q, H-2*q, max(RC-q, 3), 12)] for y, q in prof], M_SHELL, 35)

# baki konektor bergelombang + bibir
def pockets(g, y0, y1, tag):
    out = []
    for n, x in CABLES:
        w = (11.0 if n == "USB" else 9.3)+2*g
        out.append(prism(tag, rr(x, (HEAD_TOP+.4+13.2)/2, w, HEAD_TOP+.4-13.2+2*g, 1.2+g), y0, y1))
        out.append(prism(tag, rr(x, 13.4, 6.6+2*g, 6.6+2*g, 3.3+g, 12), y0+.013, y1+.017))
    base = out[0]
    for c in out[1:]: boolean(base, c, 'UNION')
    return base
lip = pockets(.85, BACK-.8, BACK+.45, "PB_BibirBaki")
cut = pockets(0, BACK-4.6, BACK+3, "cut")
boolean(lip, cut, keep=True)
boolean(body, cut)
for n, x in CABLES:
    c = sweep("cut", cable_path(-4.7, HEAD_TOP-2), x, 7.3, -1.35, 5, .5, None)
    boolean(lip, c, keep=True); boolean(body, c)
lip.data.materials.clear(); lip.data.materials.append(M_SHELL)

# jendela boneka, indikator, port, tombol, tali
WX, WZ, WR = 0, 28.0, 13.3
IX, IZ, IW, IH = 1.0, 62.5, 19.5, 5.0
boolean(body, revolve("cut", [(WR, FRONT-3), (WR, FRONT+2.8)], WX, WZ, None))
boolean(body, prism("cut", rr(IX, IZ, IW, IH, 9, 12), FRONT-3, FRONT+1.2))
PORTS = [("Micro", -2.6, 2.7, 8.0), ("TypeC", 2.0-.2, 3.2, 9.2)]
PZ = 67.0; BZ = 55.5
for n, y, w, h in PORTS: boolean(body, prism("cut", rr(y, PZ, w, h, 9, 8), W/2-6, W/2+4, axis='X'))
boolean(body, prism("cut", rr(-.4, BZ, 3.9, 8.1, 9, 8), W/2-1.2, W/2+4, axis='X'))
boolean(body, prism("cut", rr(0, 74, 6, 3.2, 1.2, 5), -W/2-4, -W/2+4.5, axis='X'))
for s in (-1, 1):
    # lubang senter di sudut atas
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.6, depth=8, location=(s*25, -.4, H-.7+4))
    boolean(body, bpy.context.object)
body.data.materials.clear(); body.data.materials.append(M_SHELL)
for ob, wd in ((body, .22), (lip, .16)):
    b = ob.modifiers.new("Bevel", 'BEVEL'); b.width = wd; b.segments = 2; b.limit_method = 'ANGLE'
    b.angle_limit = math.radians(40); b.use_clamp_overlap = True; b.miter_outer = 'MITER_ARC'
    apply(ob, b); ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=math.radians(40))
    w = ob.modifiers.new("WN", 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 100; apply(ob, w)

parts = [body, lip]
# isi port
for n, y, w, h in PORTS:
    parts.append(prism("PB_Port"+n, rr(y, PZ, w+.3, h+.3, 9, 8), W/2-7, W/2-3.4, M_DARK, 'X'))
    parts.append(prism("PB_PortDinding"+n, rr(y, PZ, .7, h-2.6, .3, 4), W/2-4, W/2-1.0, M_DARK, 'X'))
parts.append(softbox("PB_TombolPower", (W/2-.75, -.4, BZ), (1.8, 3.4, 7.6), .85, M_SHELL, 5))
parts.append(softbox("PB_PinTali", (-W/2+1.6, 0, 74), (1.4, 6.6, 1.4), .3, M_SHELL))

# ring emas + kaca
def ring_from_outline(name, outline_fn, y, rad, m):
    rings = []
    for k in range(16):
        a = 2*math.pi*k/16; g = rad*math.cos(a); rings.append([(x, y+rad*.95*math.sin(a), z) for x, z in outline_fn(g)])
    return loft(name, rings, m, 60, True)
parts.append(ring_from_outline("PB_RingEmas", lambda g: [(WX+(WR+.45+g)*math.cos(2*math.pi*k/96), WZ+(WR+.45+g)*math.sin(2*math.pi*k/96)) for k in range(96)], FRONT-.2, .72, M_GOLD))
parts.append(ring_from_outline("PB_BingkaiIndikator", lambda g: rr(IX, IZ, IW+.5+2*g, IH+.5+2*g, (IH+.5)/2+g, 14), FRONT-.1, .45, M_GOLD))
for s in (-1, 1):
    b = softbox("PB_OrnamenIndikator", (IX+s*(IW/2+1.15), FRONT-.1, IZ), (1.3, .8, 1.5), .3, M_GOLD)
    d = softbox("t", (IX+s*(IW/2+2.0), FRONT-.1, IZ), (.9, .7, .8), .3, M_GOLD)
    parts.append(join([b, d], "PB_OrnamenIndikator"))
dome_h = 3.2; Rs = (WR**2+dome_h**2)/(2*dome_h)
prof_d = [(WR*math.sin(math.pi/2*i/16), 0) for i in range(16, 0, -1)]+[(.02, 0)]
prof_d = [(r, FRONT-.2-(math.sqrt(Rs*Rs-r*r)-(Rs-dome_h))) for r, _ in prof_d]
glass = revolve("PB_KacaKubah", prof_d, WX, WZ, M_GLASS); parts.append(glass)
g2 = prism("PB_KacaIndikator", rr(IX, IZ, IW, IH, 9, 12), FRONT-.1, FRONT+.1, M_GLASS); parts.append(g2)
for g in (glass, g2): g.visible_shadow = False
for i in range(4):
    x = IX-6+i*4
    parts.append(revolve("PB_LED_%d" % (i+1), [(.85, FRONT+1.3), (.85, FRONT+1.0), (.6, FRONT+.75), (.02, FRONT+.65)], x, IZ, M_LED[i], 24))

# boneka beruang
blobs = [((0, 29.2), (5.3, 2.7, 4.4), -11.6), ((0, 25.0), (4.6, 2.7, 3.7), -11.7), ((0, 27), (4.7, 2.6, 4.2), -11.6),
         ((-5.6, 32.0), (2.75, 1.9, 2.6), -11.4), ((5.6, 32.0), (2.75, 1.9, 2.6), -11.4)]
bl = []
for (x, z), r, y in blobs:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1, location=(WX+x, y, z)); s = bpy.context.object
    s.scale = r; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bl.append(s)
bear = join(bl, "PB_Boneka")
for c in list(bear.users_collection): c.objects.unlink(bear)
COL.objects.link(bear)
rm = bear.modifiers.new("r", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .28; apply(bear, rm)
sm = bear.modifiers.new("s", 'SMOOTH'); sm.iterations = 8; sm.factor = .6; apply(bear, sm)
bear.data.materials.clear(); bear.data.materials.append(M_BEAR); bear.data.shade_smooth(); parts.append(bear)
def surf(x, z):
    ok, loc, _, _ = bear.ray_cast(Vector((x, -40, z)), Vector((0, 1, 0))); return loc.y if ok else -10.
def decal(name, pts_fn, nu, nv, off=.05):
    v = []; f = []
    for i in range(nu+1):
        for j in range(nv+1):
            x, z = pts_fn(i/nu, j/nv); v.append((x, surf(x, z)-off, z))
    for i in range(nu):
        for j in range(nv): a = i*(nv+1)+j; f.append((a, a+1, a+nv+2, a+nv+1))
    return obj(name, v, f, M_INK, 0)
ink = []
for sx in (-1, 1):
    for t in (45, 135):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        ink.append(decal("x", lambda u, w, c=c, s=s, sx=sx: (sx*2.25+(u-.5)*3.2*c-(w-.5)*.42*s, 28.9+(u-.5)*3.1*s+(w-.5)*.42*c), 14, 2, .05 if t == 45 else .07))
ink.append(decal("n", lambda u, w: (.75*u**.5*math.cos(2*math.pi*w), 26.5+.45*u**.5*math.sin(2*math.pi*w)), 4, 20))
parts.append(join(ink, "PB_BonekaMata"))
for p in ink[:1]:
    for poly in p.data.polygons:
        if poly.normal.y > 0: poly.flip()

# senter
for s in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=2.45)
    for v in bm.verts: v.co = Vector((v.co.x+s*25, v.co.y-.4, max(v.co.z, -.3)*.55+H-.7))
    me = bpy.data.meshes.new("PB_Senter"); bm.to_mesh(me); bm.free(); me.materials.append(M_LENS); me.shade_smooth()
    ob = bpy.data.objects.new("PB_Senter_"+("Kiri" if s < 0 else "Kanan"), me); COL.objects.link(ob); parts.append(ob)

# pendar senter: bola aditif, terang di tengah dan hilang di tepi
M_HALO = bpy.data.materials.new("PB_PendarSenter"); M_HALO.use_nodes = True; nt = M_HALO.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); ad = nt.nodes.new('ShaderNodeAddShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = lin("9CC4FF"); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; nt.links.new(lw.outputs['Facing'], inv.inputs[1])
pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 16; nt.links.new(inv.outputs[0], pw.inputs[0])
mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(pw.outputs[0], mu.inputs[0]); drive(mu.inputs[1], "default_value", "v*1.6", "senter")
nt.links.new(mu.outputs[0], em.inputs[1]); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0])
M_HALO.surface_render_method = 'BLENDED'; M_HALO.use_backface_culling = True
for s in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=27)
    for v in bm.verts: v.co += Vector((s*25, -.4, H+.6))
    me = bpy.data.meshes.new("PB_Pendar"); bm.to_mesh(me); bm.free(); me.materials.append(M_HALO); me.shade_smooth()
    ob = bpy.data.objects.new("PB_Pendar_"+("Kiri" if s < 0 else "Kanan"), me); COL.objects.link(ob); parts.append(ob)
    ob.visible_shadow = False; ob.visible_glossy = False; ob.visible_diffuse = False
    ob.display_type = 'WIRE'
    drive(ob, "hide_render", "v <= 0", "senter"); drive(ob, "hide_viewport", "v <= 0", "senter")

# tali gantungan
ctrl = [(-32.4, 74.9), (-35.5, 76.6), (-40, 75.2), (-43.3, 68), (-45, 56), (-45.8, 44), (-45.2, 35.5), (-42.2, 32), (-39.2, 35), (-38, 45), (-37.2, 57), (-36, 67), (-34.6, 71.6), (-32.4, 73.1)]
path = []
for i in range(len(ctrl)-1):
    P = [Vector(ctrl[max(0, min(len(ctrl)-1, k))]) for k in (i-1, i, i+1, i+2)]
    for t in [j/8 for j in range(8)]:
        path.append(.5*((2*P[1])+(P[2]-P[0])*t+(2*P[0]-5*P[1]+4*P[2]-P[3])*t*t+(3*P[1]-P[0]-3*P[2]+P[3])*t**3))
path.append(Vector(ctrl[-1])); rings = []
for i, p in enumerate(path):
    d = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized(); n = (-d.y, d.x)
    rings.append([(p.x+n[0]*v, u, p.y+n[1]*v) for u, v in rr(0, 0, 4.8, 1.3, .5, 4)])
parts.append(loft("PB_Tali", rings, M_CABLE))

# label belakang
tx = []
for body_t, size, x, z in (("POWER BANK", 3.5, 18.8, 66), ("Capacity: 20000mAh", 1.9, 21.4, 66), ("4 in 1 charging cable", 1.9, 23.8, 66)):
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = body_t; cu.size = size; cu.extrude = .015; cu.resolution_u = 2
    fp = "C:/Windows/Fonts/arialbd.ttf"
    if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp, check_existing=True)
    ob = bpy.data.objects.new("t", cu); COL.objects.link(ob)
    ob.matrix_world = Matrix(((0, -1, 0, x), (0, 0, 1, BACK+.01), (-1, 0, 0, z), (0, 0, 0, 1)))
    only(ob); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob = bpy.context.object; ob.data.materials.clear(); ob.data.materials.append(M_LABEL); tx.append(ob)
parts.append(join(tx, "PB_Label"))

# ---------- kabel + rig ----------
pts = cable_path()
arm = bpy.data.armatures.new("PB_RigKabel"); rig = bpy.data.objects.new("PB_RigKabel", arm); COL.objects.link(rig)
hinge = [(-4.3+(4+4.3)*i/3, CTOP) for i in range(4)]
bend = [(4+CR*math.sin(math.radians(a)), CTOP-CR+CR*math.cos(math.radians(a))) for a in (15, 30, 45, 60, 75, 90)]
z0 = CTOP-CR; downs = [(CBY, z0+(HEAD_TOP-z0)*i/4) for i in range(1, 5)]
joints = hinge+bend+downs+[(CBY, HEAD_BOT)]
only(rig); bpy.ops.object.mode_set(mode='EDIT')
for ci, (n, x) in enumerate(CABLES):
    prev = arm.edit_bones.new("K%d_akar" % (ci+1)); prev.head = (x, -6, CTOP); prev.tail = (x, -4.3, CTOP)
    for k in range(len(joints)-1):
        b = arm.edit_bones.new("K%d_%02d" % (ci+1, k)); b.head = (x, *joints[k]); b.tail = (x, *joints[k+1])
        b.parent = prev; prev = b
    for b in arm.edit_bones:
        b.align_roll(Vector((1, 0, 0)).cross((b.tail-b.head).normalized()))
bpy.ops.object.mode_set(mode='POSE')
# sudut total: tekukan 90 derajat diluruskan + 84 derajat berdiri
turns = {0: 24, 1: 28, 2: 28, 3: 14, 4: 14, 5: 14, 6: 14, 7: 14, 8: 14, 9: 7}
for ci in range(4):
    for k in range(len(joints)-1):
        pb = rig.pose.bones["K%d_%02d" % (ci+1, k)]; pb.rotation_mode = 'XYZ'
        if k in turns: drive(pb, "rotation_euler", "v*%.6f" % math.radians(turns[k]), "kabel_%d" % (ci+1), 0)
bpy.ops.object.mode_set(mode='OBJECT')
cum = [0]
for a, b in zip(joints, joints[1:]): cum.append(cum[-1]+math.dist(a, b))
for ci, (n, x) in enumerate(CABLES):
    rib = sweep("PB_Kabel_"+n, pts, x, 6.5, -1.05, 1.05, .45, M_CABLE); nr = len(rib.data.vertices)
    bv = CBY-.55; hw = 10.4 if n == "USB" else 8.7; plug = []
    zp = HEAD_BOT
    plug.append(softbox("h", (x, bv-.55, (HEAD_TOP+HEAD_BOT)/2), (hw, 4.0, HEAD_TOP-HEAD_BOT), .7, M_CABLE, 4))
    if n == "Lightning":
        plug.append(softbox("p", (x, bv-.5, zp-.3), (7.2, 2.4, 1.0), .2, M_METAL))
        plug.append(softbox("p", (x, bv-.5, zp-3.4), (6.7, 1.5, 6.4), .5, M_METAL, 4))
        for y in (bv-.5+.76, bv-.5-.76):
            plug.append(softbox("i", (x, y, zp-4.0), (5.3, .1, 3.2), 0, M_WHITE))
            for k in range(8): plug.append(softbox("c", (x-2.24+k*.64, y+(.05 if y > bv-.5 else -.05), zp-4.0), (.4, .06, 2.6), 0, M_CONTACT))
    elif n in ("TypeC", "Micro"):
        w, d, L = (8.0, 2.6, 6.6) if n == "TypeC" else (6.9, 2.0, 5.8)
        def ringp(g, z):
            if n == "TypeC": o = rr(0, 0, w-2*g, d-2*g, 9, 6)
            else:
                o = [(px*(1 if py > 0 else .82), py) for px, py in rr(0, 0, w-2*g, d-2*g, .35, 6)]
            return [(x+px, bv-.5+py, z) for px, py in o]
        plug.append(loft("p", [ringp(0, zp+.5), ringp(0, zp-L+.15), ringp(.12, zp-L), ringp(.35, zp-L), ringp(.35, zp-.5)], M_METAL))
        plug.append(softbox("i", (x, bv-.5, zp-L/2), (w-2.2, .65, L-1.2), .1, M_DARK))
        if n == "Micro":
            for s in (-1, 1): plug.append(softbox("i", (x+s*1.7, bv-.5+d/2, zp-2.6), (.9, .12, 1.6), 0, M_DARK))
    else:
        plug.append(softbox("p", (x, bv-.9, zp-3.0), (10.4, 2.0, 7.0), .35, M_CABLE))
        for k, (dx, l) in enumerate(((-3.5, 5), (-1.2, 4.3), (1.2, 4.3), (3.5, 5))):
            plug.append(softbox("c", (x+dx, bv+.13, zp-3.4+(4.3-l)/2), (1.25, .12, l), 0, M_CONTACT))
    tot = nr+sum(len(p.data.vertices) for p in plug)
    cab = join([rib]+plug, "PB_Kabel_"+n)
    assert len(cab.data.vertices) == tot
    vg = lambda name: cab.vertex_groups.get(name) or cab.vertex_groups.new(name=name)
    head = "K%d_%02d" % (ci+1, len(joints)-2)
    vg(head).add(list(range(nr, tot)), 1, 'REPLACE')
    per = nr//len(pts); s = 0
    for i, p in enumerate(pts):
        if i: s += math.dist(pts[i-1], p)
        idx = list(range(i*per, (i+1)*per))
        nb = len(joints)-2                                   # tulang pita 0..nb-1
        k = max(0, min(nb-1, next((q for q in range(nb) if s <= cum[q+1]), nb-1)))
        f = (s-cum[k])/(cum[k+1]-cum[k]); f = max(0, min(1, f))
        blend = .5+f if f < .5 else 1.5-f                    # bagi bobot di sekitar sendi
        other = k-1 if f < .5 else min(k+1, nb-1)
        if k == nb-1 and f >= .5: blend = 1
        vg("K%d_%02d" % (ci+1, k)).add(idx, blend, 'ADD')
        if blend < 1: vg("K%d_akar" % (ci+1) if other < 0 else "K%d_%02d" % (ci+1, other)).add(idx, 1-blend, 'ADD')
    md = cab.modifiers.new("Rig", 'ARMATURE'); md.object = rig; cab.parent = rig

# ---------- skala ke meter + parent ----------
S = Matrix.Scale(.001, 4)
for ob in COL.objects:
    if ob.type in ('MESH', 'ARMATURE'):
        ob.data.transform(S)
        if ob.type == 'MESH' and ob.parent is None: ob.parent = root
rig.parent = root; rig.show_in_front = True; rig.hide_render = True
for s, nm in ((-1, "Kiri"), (1, "Kanan")):
    ld = bpy.data.lights.new("PB_CahayaSenter_"+nm, 'SPOT'); ld.color = (.86, .92, 1); ld.spot_size = math.radians(75); ld.spot_blend = .6; ld.shadow_soft_size = .002
    lo = bpy.data.objects.new(ld.name, ld); COL.objects.link(lo); lo.parent = root
    lo.location = (s*.025, -.0004, H*.001+.003); lo.rotation_euler = (math.pi, 0, 0)
    drive(ld, "energy", "v*1.5", "senter")
for nm, loc in (("ANCHOR_PortTypeC", (W/2, 1.8, PZ)), ("ANCHOR_TombolPower", (W/2, -.4, BZ)), ("ANCHOR_Boneka", (0, FRONT-3, WZ)), ("ANCHOR_Indikator", (IX, FRONT, IZ))):
    e = bpy.data.objects.new(nm, None); e.empty_display_size = .005; COL.objects.link(e); e.parent = root; e.location = Vector(loc)*.001
for img in list(bpy.data.objects):
    if img.name not in COL.objects: print("STRAY", img.name)
COL.asset_mark()
bpy.context.view_layer.update()
print("TRIS", sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in COL.objects if o.type == 'MESH'))
for o in COL.objects:
    if o.type == 'MESH':
        bm = bmesh.new(); bm.from_mesh(o.data); print(o.name, len(o.data.vertices), "nonmanifold", sum(not e.is_manifold for e in bm.edges)); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "powerbank_boneka.blend"), compress=True)
