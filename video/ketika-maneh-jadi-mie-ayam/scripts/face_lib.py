"""Bagian wajah & bahan yang dipakai ulang antar karakter. Impor SETELAH char_lib.setup().

F(x, z, off) = fungsi titik permukaan wajah milik karakter."""
from char_lib import *

TAU = 2 * math.pi
SIDES = (("L", 1), ("R", -1))


def eye_material(n, tex, look_y0=0., panic=None):
    """Mata bertekstur; UV berpusat di 0. Butuh property look_x, look_y (dan panic bila diisi)."""
    m = mat(n, (246, 243, 236), .07, bump=0, coat=1)
    t, u = img_node(m, tex)
    nt = m.node_tree
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(u.outputs[0], mp.inputs[0])
    nt.links.new(mp.outputs[0], t.inputs[0])
    b = nt.nodes["Principled BSDF"].inputs
    nt.links.new(t.outputs[0], b["Base Color"])
    nt.links.new(t.outputs[0], b["Emission Color"])
    b["Emission Strength"].default_value = .12
    if panic:
        for i in (0, 1):
            drive(mp.inputs["Scale"], "default_value", panic, (1, 1.25), i)
    drive(mp.inputs["Location"], "default_value", "look_x", (.5, -.11), 0)
    drive(mp.inputs["Location"], "default_value", "look_y", (.5 + look_y0, -.09), 1)
    return m


def eyes(pre, F, ex, ez, hw, up, dn, uvs_, M, bulge=.0125):
    """Bola mata + kelopak atas/bawah + garis mata + catchlight. M: dict mata, kelopak, garis, catch."""
    def eye(t):
        c = 2 * t - 1
        q = max(0, 1 - abs(c) ** 2.3) ** .5
        return ex + hw * c, ez + up * q, ez - dn * q

    def dome(t, h, hu, hl):
        return max(0, math.sin(math.pi * t) * math.sin(math.pi * max(0, min(1, (h - hl) / max(1e-5, hu - hl))))) ** .55
    NU, NV = 36, 14
    for s, k in SIDES:
        vs, uvs = [], []
        for i in range(NU + 1):
            x, hu, hl = eye(i / NU)
            for j in range(NV + 1):
                h = hl + (hu - hl) * j / NV
                vs.append(F(k * x, h, .0012 + bulge * dome(i / NU, h, hu, hl)))
                uvs.append(((k * x - k * ex) / uvs_, (h - ez) / uvs_))
        o = mesh(f"{pre}_Mata_{s}", vs, grid(NU, NV), M["mata"])
        u = o.data.uv_layers.new(name="UVMap")
        for l in o.data.loops:
            u.data[l.index].uv = uvs[l.vertex_index]
        rigid(o, "head")

        def atas(blink=0., k=k):
            vs = []
            for i in range(NU + 1):
                t = i / NU
                x, hu, hl = eye(t)
                low = hu + (hl - hu) * (.02 + .70 * blink)
                vs += [F(k * x, h, .0030 + (bulge + .0013) * dome(t, h, hu, hl) + .0012 * j / 9) for j in range(10) for h in [hu + .003 + (low - hu - .003) * j / 9]]
            return vs

        def bawah(blink=0., k=k):
            vs = []
            for i in range(NU + 1):
                t = i / NU
                x, hu, hl = eye(t)
                vs += [F(k * x, h, .0028 + (bulge + .0013) * dome(t, h, hu, hl)) for j in range(7) for h in [hl - .003 + ((hu - hl) * (.02 + .27 * blink) + .003) * j / 6]]
            return vs

        def garis(blink=0., k=k):
            vs = []
            for i in range(NU + 1):
                t = i / NU
                x, hu, hl = eye(t)
                h = hu + (hl - hu) * (.02 + .70 * blink)
                vs += [F(k * x, h + .0026 * math.cos(a), .0052 + (bulge + .0013) * dome(t, h, hu, hl) + .0018 * math.sin(a)) for a in [TAU * j / 6 for j in range(6)]]
            return vs
        for nm, fn, fa, m, sol in (("Kelopak", atas, grid(NU, 9), M["kelopak"], 1), ("KelopakBawah", bawah, grid(NU, 6), M["kelopak"], 1), ("GarisMata", garis, wrap(NU, 6), M["garis"], 0)):
            o = keyed(f"{pre}_{nm}_{s}", fn, fa, m, {"blink": dict(blink=1.)})
            if sol:
                mod(o, "SOLIDIFY", thickness=.002, offset=0)
            rigid(o, "head")
        rigid(ellip(f"{pre}_Catchlight_{s}", F(k * ex - hw * .3, ez + up * .33, bulge + .0017), (.0040, .0016, .0047), M["catch"], seg=14), "head")


def mouth(pre, F, mc, w0, M, props=("mouth_open", "smile", "frown"), open_=.042):
    """Mulut: bibir, rongga, lidah, gigi. M: dict bibir, rongga, lidah, gigi."""
    def mpt(a, mouth_open=0., smile=0., frown=0., grow=0.):
        w = w0 - .004 * mouth_open + .016 * smile + .004 * frown + grow
        up = .0030 + open_ * .3 * mouth_open + .002 * smile + grow
        dn = .0035 + open_ * .7 * mouth_open + .015 * smile + grow
        c, s = math.cos(a), math.sin(a)
        x = w * math.copysign(abs(c) ** .85, c)
        return x, mc + (.020 * smile - .016 * frown - .003) * ((x / w) ** 2 - .4) + (up if s > 0 else dn) * s

    def bibir(**p):
        return [F(*mpt(TAU * i / 64, grow=.0042 * math.cos(b), **p), .0030 + .0038 * math.sin(b)) for i in range(64) for b in [TAU * j / 8 for j in range(8)]]

    def rongga(**p):
        vs = []
        for i in range(13):
            for j in range(64):
                x0, h0 = mpt(TAU * j / 64, **p)
                vs.append(F(x0 * i / 12, mc + (h0 - mc) * i / 12, .0012))
        return vs

    def lidah(**p):
        op = p.get("mouth_open", 0) + .25 * p.get("smile", 0)
        lo = mpt(-math.pi / 2, **p)[1]
        return [F(.019 * q * math.cos(a) * (.5 + .5 * min(1, op)), lo + .004 + .014 * op * (1 + q * math.sin(a)) * .9, .0016 + .0055 * op * (1 - q * q)) for q in [i / 8 for i in range(9)] for a in [TAU * j / 24 for j in range(24)]]

    def gigi(**p):
        vs = []
        op = min(1, p.get("mouth_open", 0) + .6 * p.get("smile", 0))
        for i in range(17):
            x, hu = mpt(math.pi * (.80 - .60 * i / 16), **p)
            vs += [F(x, hu - .009 * op * j / 3, .0020 + .0012 * op) for j in range(4)]
        return vs
    tor = [(i * 8 + j, i * 8 + (j + 1) % 8, ((i + 1) % 64) * 8 + (j + 1) % 8, ((i + 1) % 64) * 8 + j) for i in range(64) for j in range(8)]
    for nm, fn, fa, m in (("Bibir", bibir, tor, "bibir"), ("RonggaMulut", rongga, wrap(12, 64), "rongga"), ("Lidah", lidah, wrap(8, 24), "lidah"), ("Gigi", gigi, grid(16, 3), "gigi")):
        rigid(keyed(f"{pre}_{nm}", fn, fa, M[m], {q: {q: 1.} for q in props}), "head")


def plaid(m, cols, w=.55):
    """Kotak-kotak kain dari UV (1 kotak = 1 unit UV)."""
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    uv, sp, add, hf, rp = N("ShaderNodeUVMap"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeValToRGB")
    uv.uv_map = "UVMap"
    L(uv.outputs[0], sp.inputs[0])
    for i in (0, 1):
        fr, gt = N("ShaderNodeMath"), N("ShaderNodeMath")
        fr.operation, gt.operation = "FRACT", "GREATER_THAN"
        gt.inputs[1].default_value = w
        L(sp.outputs[i], fr.inputs[0])
        L(fr.outputs[0], gt.inputs[0])
        L(gt.outputs[0], add.inputs[i])
    rp.color_ramp.interpolation = "CONSTANT"
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0, srgb(cols[0])
    e[1].position, e[1].color = .75, srgb(cols[2])
    e.new(.3).color = srgb(cols[1])
    hf.operation = "MULTIPLY"
    hf.inputs[1].default_value = .5
    L(add.outputs[0], hf.inputs[0])
    L(hf.outputs[0], rp.inputs[0])
    L(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])


def set_uv(o, uvs):
    u = o.data.uv_layers.new(name="UVMap")
    for l in o.data.loops:
        u.data[l.index].uv = uvs[l.vertex_index]


def morph(o, prop, fn):
    """Tambahkan shape key ber-driver dari fungsi posisi (mesh final, sebelum modifier dinamis)."""
    if not o.data.shape_keys:
        o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name=prop, from_mix=False)
    for a, b in zip(sk.data, o.data.shape_keys.reference_key.data):
        a.co = fn(b.co.copy())
    sk.slider_max = 1
    drive(sk, "value", prop)


def mix_color(m, steps, rough=None, metal=None):
    """Campur warna dasar berurutan: steps [(property, warna, skala)]. rough/metal: (property, dari, ke)."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"].inputs
    src = b["Base Color"].links[0].from_socket if b["Base Color"].links else None
    for prop, col, sc in steps:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        if src:
            nt.links.new(src, mx.inputs[6])
        else:
            mx.inputs[6].default_value = b["Base Color"].default_value[:]
        mx.inputs[7].default_value = srgb(col)
        drive(mx.inputs[0], "default_value", prop, (0, sc))
        src = mx.outputs[2]
    nt.links.new(src, b["Base Color"])
    for nm, v in (("Roughness", rough), ("Metallic", metal)):
        if v:
            drive(b[nm], "default_value", v[0], (v[1], v[2] - v[1]))


def smoke_material(n, amount, phase, strength=.75, speed=-6):
    """Asap/uap lembaran transparan: atribut 'a' = kepekatan, UV.y = arah gerak."""
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, mx, tr, em, at, uv, mp, nz, rp, m1, m2 = (N("ShaderNode" + q) for q in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "Attribute", "UVMap", "Mapping", "TexNoise", "ValToRGB", "Math", "Math"))
    em.inputs[0].default_value = (.86, .90, 1, 1)
    em.inputs[1].default_value = .55
    at.attribute_name = "a"
    uv.uv_map = "UVMap"
    nz.inputs["Scale"].default_value = 3.2
    nz.inputs["Detail"].default_value = 3
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .36, .72
    m1.operation = m2.operation = "MULTIPLY"
    drive(mp.inputs["Location"], "default_value", phase, (0, speed), 1)
    drive(m2.inputs[1], "default_value", amount, (0, strength))
    for a, b in ((uv.outputs[0], mp.inputs[0]), (mp.outputs[0], nz.inputs["Vector"]), (nz.outputs[0], rp.inputs[0]), (rp.outputs[0], m1.inputs[0]), (at.outputs["Fac"], m1.inputs[1]),
                 (m1.outputs[0], m2.inputs[0]), (m2.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (em.outputs[0], mx.inputs[2]), (mx.outputs[0], out.inputs[0])):
        L(a, b)
    return m


def float_attr(o, name, vals):
    at = o.data.attributes.new(name, "FLOAT", "POINT")
    for i, v in enumerate(vals):
        at.data[i].value = v


def lathe(n, prof_, axis, origin, m, seg=64, col=None):
    """Benda putar. prof_ = [(jarak sepanjang sumbu, radius)]."""
    ax = V(axis).normalized()
    q = ax.to_track_quat("Z", "Y").to_matrix()
    vs = [V(origin) + q @ V((r * math.cos(a), r * math.sin(a), d)) for d, r in prof_ for a in [TAU * j / seg for j in range(seg)]]
    o = mesh(n, vs, wrap(len(prof_) - 1, seg), m, col)
    normals(o)
    return o


def ramp(target, path, prop, pts, index=-1):
    """Driver dengan pemetaan titik [(nilai property, hasil)], halus di antaranya."""
    drive(target, path, prop, None, index)
    jl = target.path_from_id(path) if not isinstance(target, bpy.types.ID) else path
    fc = [d for d in target.id_data.animation_data.drivers if d.data_path == jl and (index < 0 or d.array_index == index)][-1]
    for m in list(fc.modifiers):
        fc.modifiers.remove(m)
    while len(fc.keyframe_points):
        fc.keyframe_points.remove(fc.keyframe_points[0])
    fc.keyframe_points.add(len(pts))
    for k, p in zip(fc.keyframe_points, pts):
        k.co = p
        k.interpolation = "BEZIER"
        k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
    fc.extrapolation = "CONSTANT"
    fc.update()
