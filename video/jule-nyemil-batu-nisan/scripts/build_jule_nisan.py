"""Jule versi batu nisan -> assets/chr_jule/CHR_Jule_Nisan.blend (collection CHR_jule, root JULE_Root).
Dasar: CHR_Jule_Pusar.blend (dibaca saja). Pose/ekspresi tetap lewat API foto-bertiga (lihat nisan_api.py).
Kontrol lama: glow, sein_L, sein_R. Kontrol baru: lihat prop() di bawah."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_nisan import *  # noqa

SRC = r"D:\Anim\video\jule-ngecas-pusar\assets\chr_jule\CHR_Jule_Pusar.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
random.seed(5)
O = bpy.data.objects
C = bpy.data.collections["CHR_jule"]
root, head, pelvis, pusar = O["JULE_Root"], O["JULE_Head"], O["JULE_Pelvis"], O["JULE_Pusar"]
root["video"] = "jule-nyemil-batu-nisan"
prop(root, "marmer", 0, "kulit jadi marmer pucat")
prop(root, "marmer_baju", 0, "baju, rok, rambut ikut jadi marmer")
prop(root, "ukiran", 0, "ukiran nama di kening (poni tersibak otomatis)")
prop(root, "ompong", 0, "gigi rontok; tampil di ekspresi ketawa")
prop(root, "dingin", 0, "kristal es di perut")
prop(root, "bau", 0, "kepulan bau tanah basah dari mulut")
prop(root, "bau_fase", 0, "animasikan naik terus untuk kepulan bau", 0, 1000)
prop(root, "air_terjun", 0, "air terjun dari mata, 0..1 = panjang jatuhnya")
prop(root, "aliran", 0, "animasikan naik terus: arus air terjun", 0, 1000)
prop(root, "lumut", 0, "lumut tumbuh di badan")
prop(root, "dugong", 0, "0 kaki, 1 ekor + sirip dugong")
prop(root, "moncong", 0, "moncong dugong berkumis")
prop(root, "kibas", 0, "ekor maju-mundur -1..1", -1, 1)
prop(root, "ayun", 0, "ekor kiri-kanan -1..1", -1, 1)


# ------------------------------------------------------------ marmer: sisipkan mix sebelum Base Color
def marble(m, key):
    nt, b = m.node_tree, bsdf(m)
    N, L = nt.nodes.new, nt.links.new
    sock = b.inputs["Base Color"]
    tc, n1, rp, mx = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Distortion"].default_value = 2.7, 4, .8
    L(tc.outputs["Generated"], n1.inputs["Vector"])          # Generated: urat seragam walau skala bagian beda-beda
    e = rp.color_ramp.elements
    base = (226, 228, 232) if key == "marmer" else (196, 200, 208)
    e[0].position, e[0].color = .478, srgb(base)
    e.new(.495).color = srgb((150, 156, 168))
    e[-1].position, e[-1].color = .512, srgb(base)
    L(n1.outputs[0], rp.inputs[0])
    mx.data_type = "RGBA"
    if sock.links:
        L(sock.links[0].from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = sock.default_value
    L(rp.outputs[0], mx.inputs[7])
    L(mx.outputs[2], sock)
    drv(mx.inputs[0], "default_value", root, key)
    drv(b.inputs["Coat Weight"], "default_value", root, f"0.55*{key}")
    b.inputs["Coat Roughness"].default_value = .18
    if b.inputs["Subsurface Weight"].default_value:
        s = b.inputs["Subsurface Weight"].default_value
        drv(b.inputs["Subsurface Weight"], "default_value", root, f"{s:.3f}*(1-{key})")


done = set()
for o in list(C.all_objects):
    for s in getattr(o, "material_slots", []):
        m = s.material
        if not m or m.name in done:
            continue
        done.add(m.name)
        if any(k in m.name for k in ("Skin_JULE", "EarIn_JULE", "Blush", "LipTint", "Brow_JULE")):
            marble(m, "marmer")
        elif any(k in m.name for k in ("Shirt", "Pants", "Hair", "TrimWhite", "Shoe")):
            marble(m, "marmer_baju")

# ------------------------------------------------------------ ukiran di kening + poni tersibak
PW, PH, PZ = .125, .175, .283                                    # setengah lebar, tinggi, alas pelat (ruang Head)


def pelat(u, v):
    """u -1..1, v 0..1 -> titik muka pelat; tepi atas melengkung seperti nisan, badan mengikuti lengkung kening."""
    top = PH * (.62 + .38 * math.sqrt(max(0, 1 - u * u)))
    x, z = u * PW, PZ + v * top
    return x, -.216 + 1.5 * x * x + .30 * (z - PZ), z


NP = 24
vs, fs = [], []
for back in (0, 1):
    for j in range(9):
        for i in range(NP + 1):
            x, y, z = pelat(-math.cos(math.pi * i / NP), j / 8)
            vs.append((x, y + .055 * back, z))
q = 9 * (NP + 1)
for j in range(8):
    for i in range(NP):
        a = j * (NP + 1) + i
        fs += [(a, a + 1, a + NP + 2, a + NP + 1), (a + q + NP + 1, a + q + NP + 2, a + q + 1, a + q)]
rim = [i for i in range(NP + 1)] + [j * (NP + 1) + NP for j in range(1, 9)] + [8 * (NP + 1) + i for i in range(NP - 1, -1, -1)] + [j * (NP + 1) for j in range(7, 0, -1)]
for k in range(len(rim)):
    a, b_ = rim[k], rim[(k + 1) % len(rim)]
    fs.append((b_, a, a + q, b_ + q))
pl = mesh("JULE_PelatKening", vs, fs, stone("JN_Pelat", (208, 210, 216), (158, 162, 172), .55, .2, 14), C, head, local=True)
bv = pl.modifiers.new("Bevel", "BEVEL")
bv.width, bv.segments, bv.limit_method, bv.angle_limit = .006, 3, "ANGLE", R(40)
for k in range(3):
    drv(pl, "scale", root, "max(0.001,min(1,ukiran*2))", k)
drv(pl, "location", root, f"{PZ}*(1-max(0.001,min(1,ukiran*2)))", 2)
drv(pl, "location", root, "-0.17*(1-max(0.001,min(1,ukiran*2)))", 1)
show_if(pl, root, "ukiran > 0.01")
nx, nz = 28, 10
vs, uv, fs = [], [], []
for j in range(nz + 1):
    for i in range(nx + 1):
        u, v = i / nx, j / nz
        x, z = (u - .5) * .222, PZ + .012 + .112 * v
        vs.append((x, -.216 + 1.5 * x * x + .30 * (z - PZ) - .0015, z))
        uv.append((u, v))
for j in range(nz):
    for i in range(nx):
        a = j * (nx + 1) + i
        fs.append((a, a + 1, a + nx + 2, a + nx + 1))
um = img_mat("JN_UkiranKening", "ukiran_dahi.png", alpha=True, rough=.9)
nt, b = um.node_tree, bsdf(um)
mt = nt.nodes.new("ShaderNodeMath")
mt.operation = "MULTIPLY"
nt.links.new(nt.nodes["Gambar"].outputs[1], mt.inputs[0])
nt.links.new(mt.outputs[0], b.inputs["Alpha"])
drv(mt.inputs[1], "default_value", root, "max(0,min(1,ukiran*2-1))")
o = mesh("JULE_UkiranKening", vs, fs, um, C, head, uvs=uv, local=True)
o.visible_shadow = False
show_if(o, root, "ukiran > 0.5")
fr = [o for o in C.all_objects if o.name.startswith("JULE_Fringe")]
for o in fr:                                                    # poni naik ke ubun-ubun lalu hilang
    x, y, z = o.location
    drv(o, "location", root, f"{z}+0.10*min(1,ukiran*2)", 2)
    drv(o, "location", root, f"{y}+0.07*min(1,ukiran*2)", 1)
    show_if(o, root, "ukiran < 0.5")

# ------------------------------------------------------------ gigi rontok (di ekspresi ketawa)
teeth = O.get("JULE_Teeth_Ketawa")
if teeth:
    was = teeth.hide_viewport
    drv(teeth, "scale", root, f"max(0.0001,{teeth.scale.x}*(1-ompong))", 0)     # deret gigi utuh diganti tiga gigi yang tersisa
    for sx, w, h, dz in ((-.029, .0085, .0095, -.012), (.004, .0075, .0120, -.010), (.031, .0070, .0080, -.013)):
        o = sph(f"JULE_Ompong{sx}", (0, 0, 0), (1, 1, 1), teeth.active_material, C, None, 20)
        o.parent, o.matrix_parent_inverse = head, teeth.matrix_parent_inverse.copy()
        o.location = V(teeth.location) + V((sx, 0, dz))
        o["chr"], o["expr"] = "JULE", "ketawa"
        o.hide_render = o.hide_viewport = True
        for a, q in enumerate((w, .008, h)):
            drv(o, "scale", root, f"max(0.0001,{q}*ompong)", a)

# ------------------------------------------------------------ es di perut
ES = trans("JN_Es", (170, 226, 255), .72, .05, .35)
for i in range(24):
    a, r = i * 2.399, .012 + .025 * math.sqrt(i)
    ln = .085 * (1 - r / .20) + .025
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=.019, radius2=.003, depth=ln)
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.z += ln / 2
    o.name = f"JULE_Es{i}"
    o.data.materials.append(ES)
    d = V((math.cos(a) * r * 5.5, -1, math.sin(a) * r * 5.5))
    relink(o, C)
    o.parent = pusar
    o.location = (math.cos(a) * r * 1.15, -.022 + 2.6 * r * r, .03 + math.sin(a) * r)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for k in range(3):
        drv(o, "scale", root, f"max(0.0001,min(1,dingin*{1 + i * .05:.2f}))", k)

# ------------------------------------------------------------ bau tanah basah
BAU = [trans("JN_Bau1", (150, 128, 74), .5, 1.), trans("JN_Bau2", (112, 138, 70), .5, 1.)]
TNH = clay("JN_RemahTanah", (74, 48, 30), .95)
for i in range(9):
    off = i / 9
    p = f"fmod(bau_fase+{off:.3f},1)"
    g = [sph("b", (dx, dy, dz), (s, s, s), BAU[i % 2], C, None, 20) for dx, dy, dz, s in [(0, 0, 0, 1), (.8, .1, .25, .7), (-.75, .1, .1, .75), (.1, 0, .8, .65)]]
    o = relink(join(g, f"JULE_Bau{i}"), C)
    g = [sph("t", (random.uniform(-1, 1), random.uniform(-.9, -.3), random.uniform(-.6, 1)), (.10, .10, .10), TNH, C, None, 8) for _ in range(4)]
    t = relink(join(g, f"JULE_BauTanah{i}"), C)
    for q in (o, t):
        q.parent, q.visible_shadow = head, False
        q.matrix_parent_inverse.identity()
        drv(q, "location", root, f"{.06 * math.sin(i * 2.1):.3f}*{p}*2+0.05*sin(6*{p}+{i})", 0)
        drv(q, "location", root, f"-0.22-0.42*{p}", 1)
        drv(q, "location", root, f"0.13+0.20*{p}*{p}", 2)
        for k in range(3):
            drv(q, "scale", root, f"max(0.0001,bau*(0.014+0.055*{p})*min(1,(1-{p})*4))", k)

# ------------------------------------------------------------ air terjun dari mata
AT = bpy.data.materials.new("JN_AirTerjun")
AT.use_nodes = True
AT.surface_render_method = "BLENDED"
nt, b = AT.node_tree, bsdf(AT)
N, L = nt.nodes.new, nt.links.new
tc, sp, mp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ")
L(tc.outputs["UV"], sp.inputs[0])
ad = N("ShaderNodeMath")
ad.operation = "ADD"
L(sp.outputs[1], ad.inputs[0])
drv(ad.inputs[1], "default_value", root, "aliran")
mu = N("ShaderNodeMath")
mu.operation, mu.inputs[1].default_value = "MULTIPLY", 2.2
L(ad.outputs[0], mu.inputs[0])
mx = N("ShaderNodeMath")
mx.operation, mx.inputs[1].default_value = "MULTIPLY", 9
L(sp.outputs[0], mx.inputs[0])
L(mx.outputs[0], mp.inputs[0])
L(mu.outputs[0], mp.inputs[1])
ns = N("ShaderNodeTexNoise")
ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1.6, 3
L(mp.outputs[0], ns.inputs["Vector"])
rp = N("ShaderNodeValToRGB")
e = rp.color_ramp.elements
e[0].position, e[0].color = .40, srgb((58, 150, 226))
e.new(.52).color = srgb((130, 206, 250))
e[-1].position, e[-1].color = .62, (1, 1, 1, 1)
L(ns.outputs[0], rp.inputs[0])
L(rp.outputs[0], b.inputs["Base Color"])
L(rp.outputs[0], b.inputs["Emission Color"])
b.inputs["Emission Strength"].default_value, b.inputs["Roughness"].default_value = .28, .08
lt = N("ShaderNodeMath")                                       # ujung air: V < panjang
lt.operation = "LESS_THAN"
L(sp.outputs[1], lt.inputs[0])
drv(lt.inputs[1], "default_value", root, "air_terjun*1.02")
al = N("ShaderNodeMath")
al.operation, al.inputs[1].default_value = "MULTIPLY", .9
L(lt.outputs[0], al.inputs[0])
L(al.outputs[0], b.inputs["Alpha"])
BUIH = clay("JN_Buih", (240, 250, 255), .3, emit=.15)
for sd, sx in (("L", 1), ("R", -1)):
    vs, uv, fs = [], [], []
    n, m_ = 36, 10
    for j in range(n + 1):
        t = j / n
        y = -.185 - .17 * math.sin(min(1, t * 3.2) * math.pi / 2) - .02 * t
        z = .214 + .02 * math.sin(min(1, t * 6) * math.pi) * (t < 1 / 6) - 1.43 * max(0, t - .04) ** 1.25
        w = .020 + .034 * min(1, t * 2.2)
        for i in range(m_ + 1):
            u = i / m_
            q = (u - .5) * 2
            vs.append((sx * (.072 + .05 * t) + q * w, y + .022 * q * q + .004 * math.sin(u * 14 + t * 9), z))
            uv.append((u + (sx > 0) * 1.7, t))
    for j in range(n):
        for i in range(m_):
            a = j * (m_ + 1) + i
            fs.append((a + m_ + 1, a + m_ + 2, a + 1, a))
    o = mesh(f"JULE_AirTerjun_{sd}", vs, fs, AT, C, head, uvs=uv, local=True)
    o.visible_shadow = False
    show_if(o, root, "air_terjun > 0.01")
    for i in range(22):                                        # buih di kaki air terjun (menempel ke root/lantai)
        s = random.uniform(.018, .04)
        o = sph(f"JULE_Buih_{sd}{i}", (sx * .125 + random.uniform(-.11, .11), -.375 + random.uniform(-.08, .08), s * .5), (s,) * 3, BUIH, C, root, 14)
        for k in range(3):
            drv(o, "scale", root, f"max(0.0001,{s:.4f}*max(0,air_terjun*5-4)*(1+0.35*sin(aliran*20+{i * 1.7:.1f})))", k)
gen = sph("JULE_Genangan", (0, -.38, .004), (.42, .27, .008), trans("JN_Genangan", (90, 180, 236), .7, .03, .1), C, root, 40)
for k, q in enumerate((.42, .27, .008)):
    drv(gen, "scale", root, f"max(0.0001,{q}*max(0,air_terjun*5-4))", k)

# ------------------------------------------------------------ lumut tumbuh (raycast ke permukaan)
LM = stone("JN_Lumut", (104, 164, 60), (44, 94, 34), .95, .9, 40)
MS = []
for v in range(4):
    g = []
    for i in range(26):
        a, r = random.uniform(0, 6.28), 1.05 * random.random() ** .7
        s = random.uniform(.16, .36) * (1.15 - .5 * r)
        g.append(sph("l", (math.cos(a) * r * 1.25, math.sin(a) * r * .85, .16 * (1 - r)), (s, s, s * .75), LM, C, None, 8))
    for i in range(7):
        a, r = random.uniform(0, 6.28), random.uniform(0, .7)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=.05, radius2=.02, depth=.7, location=(math.cos(a) * r, math.sin(a) * r, .45), rotation=(random.uniform(-.4, .4), random.uniform(-.4, .4), 0))
        o = bpy.context.object
        o.data.materials.append(LM)
        g.append(relink(o, C))
        g.append(sph("l", (math.cos(a) * r, math.sin(a) * r, .82), (.075, .075, .075), LM, C, None, 8))
    o = join(g, f"_lm{v}")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    MS.append(o.data)
    bpy.data.objects.remove(o)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
cnt = 0
for tries in range(1800):
    if cnt >= 74:
        break
    z = random.uniform(.15, 1.66)
    a = random.uniform(0, math.tau)
    org = V((math.cos(a) * 2, math.sin(a) * 2, z + random.uniform(-.1, .5)))
    tgt = V((random.uniform(-.2, .2), 0, z))
    hit, loc, nrm, _, ob, _ = sc.ray_cast(dg, org, (tgt - org).normalized())
    if not hit or not ob.parent or ob.name.startswith(("JULE_Lumut", "JULE_Eye", "JULE_Mouth", "JULE_Fringe", "JULE_Skirt", "JULE_Sh", "JULE_Sole", "JULE_Air", "JULE_Genangan", "JULE_Buih")):
        continue
    if loc.y < -.12 and 1.33 < loc.z < 1.62 and abs(loc.x) < .13:     # wajah tetap terbaca
        continue
    s = random.uniform(.030, .072)
    o = bpy.data.objects.new(f"JULE_Lumut{cnt}", MS[cnt % 4])
    C.objects.link(o)
    par = O[ob.name].parent
    o.parent, o.matrix_parent_inverse = par, par.matrix_world.inverted()
    o.location, o.rotation_euler = loc - nrm * .004, nrm.to_track_quat("Z", "Y").to_euler()
    for k in range(3):
        drv(o, "scale", root, f"max(0.0001,{s:.4f}*max(0,min(1,lumut*2.2-{(cnt % 12) / 10:.2f})))", k)
    cnt += 1
print("LUMUT", cnt)

# ------------------------------------------------------------ badan dugong: ekor, sirip, moncong
DG = bpy.data.materials["JP_Clay_Skin_JULE"].copy()
DG.name = "JN_KulitDugong"
if DG.node_tree.animation_data:
    for f_ in list(DG.node_tree.animation_data.drivers):
        DG.node_tree.driver_remove(f_.data_path, f_.array_index)
b = bsdf(DG)
for l in list(b.inputs["Base Color"].links):
    DG.node_tree.links.remove(l)
b.inputs["Base Color"].default_value = srgb((126, 146, 160))
b.inputs["Subsurface Weight"].default_value, b.inputs["Coat Weight"].default_value = .05, .5
b.inputs["Emission Strength"].default_value = 0
PERUT = DG.copy()
PERUT.name = "JN_PerutDugong"
bsdf(PERUT).inputs["Base Color"].default_value = srgb((190, 200, 204))
for o in C.all_objects:
    if any(o.name.startswith(f"JULE_{k}") for k in ("Skirt", "Thigh", "KneeCap", "Shin", "Shoe", "Sole", "Hand_", "Thumb", "WristCuff")):
        show_if(o, root, "dugong < 0.5")
S_ = 40
prof = [(.195, .10), (.215, .02), (.222, -.08), (.212, -.18), (.186, -.29), (.150, -.40), (.112, -.50), (.080, -.58), (.062, -.63), (.05, -.66)]
vs, fs = [], []
bend = lambda z: -.34 * max(0, (-z - .22) / .44) ** 2          # noqa: E731  ujung ekor melengkung ke depan
for r, z in prof:
    for k in range(S_):
        a = k * math.tau / S_
        vs.append((r * math.cos(a), r * .82 * math.sin(a) + bend(z), z + .05 * max(0, (-z - .4) / .26) * 0))
for j in range(len(prof) - 1):
    for k in range(S_):
        fs.append(((j + 1) * S_ + k, (j + 1) * S_ + (k + 1) % S_, j * S_ + (k + 1) % S_, j * S_ + k))
fs.append(tuple((len(prof) - 1) * S_ + k for k in range(S_))[::-1])
ek = mesh("JULE_EkorDugong", vs, fs, DG, C, pelvis, local=True)
ca = ek.data.color_attributes.new("Perut", "FLOAT_COLOR", "POINT")
for i in range(len(ek.data.vertices)):
    j, k = divmod(i, S_)
    d = max(0, -math.sin(k * math.tau / S_)) * min(1, (len(prof) - 1 - j) / 3)   # 1 di depan, 0 di samping dan ujung ekor
    d = max(0, min(1, (d - .55) / .3))
    ca.data[i].color = (d * d * (3 - 2 * d),) * 3 + (1,)
EK = DG.copy()
EK.name = "JN_KulitEkor"
at, mm = EK.node_tree.nodes.new("ShaderNodeAttribute"), EK.node_tree.nodes.new("ShaderNodeMix")
at.attribute_name, mm.data_type = "Perut", "RGBA"
mm.inputs[6].default_value, mm.inputs[7].default_value = srgb((126, 146, 160)), srgb((190, 200, 204))
EK.node_tree.links.new(at.outputs["Fac"], mm.inputs[0])
EK.node_tree.links.new(mm.outputs[2], bsdf(EK).inputs["Base Color"])
ek.data.materials[0] = EK
# kipas ekor: dua cuping bulan sabit, rebah ke depan
vs, fs = [], []
nu, nv = 24, 8
for sgn in (1, -1):
    for i in range(nu + 1):
        t = i / nu
        cx = .33 * t
        lead, trail = -.02 - .16 * t ** 1.4 + .0, .0
        chord = .20 * (1 - t ** 2.2) + .012
        for j in range(nv + 1):
            q = j / nv
            y = -.05 - .06 * math.sin(t * 2.4) + chord * (q - .5) * 1.0 + .10 * t * t
            th = .030 * (1 - t * .8) * math.sin(math.pi * q) ** .7 + .002
            vs.append((sgn * cx, -.34 - y - .16, -.655 + th))
            vs.append((sgn * cx, -.34 - y - .16, -.655 - th))
    base = 0 if sgn == 1 else (nu + 1) * (nv + 1) * 2
    for i in range(nu):
        for j in range(nv):
            a = base + (i * (nv + 1) + j) * 2
            c_ = base + ((i + 1) * (nv + 1) + j) * 2
            fs += [(a, c_, c_ + 2, a + 2), (a + 3, c_ + 3, c_ + 1, a + 1)]
fl = mesh("JULE_KipasEkor", vs, fs, DG, C, pelvis, local=True)
bpy.context.view_layer.objects.active = fl
bpy.ops.object.select_all(action="DESELECT")
fl.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=.0006)
bpy.ops.mesh.normals_make_consistent()
bpy.ops.object.mode_set(mode="OBJECT")
for o in (ek, fl):
    o.shape_key_add(name="Basis")
    k1, k2 = o.shape_key_add(name="Kibas"), o.shape_key_add(name="Ayun")
    for i, v in enumerate(o.data.shape_keys.key_blocks["Basis"].data):
        d = max(0, -v.co.z / .66) ** 2
        k1.data[i].co = v.co + V((0, -.20 * d, .06 * d))
        k2.data[i].co = v.co + V((.22 * d, 0, .03 * d))
    for k_, nm in ((k1, "kibas"), (k2, "ayun")):
        k_.slider_min = -1
        drv(k_, "value", root, nm)
    m_ = o.modifiers.new("Sub", "SUBSURF")
    m_.levels, m_.render_levels = 1, 2
    show_if(o, root, "dugong > 0.5")
for sd, sg in (("L", 1), ("R", -1)):
    el = O[f"JULE_Elbow_{sd}"]
    o = sph(f"JULE_Sirip_{sd}", (0, 0, 0), (.088, .028, .15), DG, C, None, 32)
    for v in o.data.vertices:
        v.co.x += .30 * sg * v.co.z * v.co.z * (v.co.z < 0)
    o.parent, o.location = el, (0, -.005, -.255)
    show_if(o, root, "dugong > 0.5")
mz = [sph("JULE_Moncong_A", (0, 0, 0), (.088, .062, .058), DG, C, None, 32), sph("JULE_Moncong_B", (0, 0, 0), (.066, .03, .038), PERUT, C, None, 32)]
mz[0].location, mz[1].location = (0, -.185, .145), (0, -.234, .130)
for sx in (-1, 1):
    q = sph(f"JULE_Lubang{sx}", (0, 0, 0), (.009, .006, .006), O["JULE_Eye_neutral_L"].material_slots[0].material and clay("JN_Hitam", (20, 20, 24), .3), C, None, 12)
    q.location = (.028 * sx, -.231, .180)
    mz.append(q)
    for i in range(4):
        x, z = sx * (.018 + .014 * i), .118 + .010 * (i % 2)
        w = curve(f"JULE_Kumis{sx}{i}", [(x, -.255, z), (x + sx * .008, -.275, z - .004), (x + sx * .014, -.285, z - .016)], .0016, bpy.data.materials["JN_Hitam"], C)
        mz.append(w)
for o in mz:
    o.parent = head
    o.matrix_parent_inverse.identity()
    show_if(o, root, "moncong > 0.5")
save("chr_jule/CHR_Jule_Nisan.blend")
