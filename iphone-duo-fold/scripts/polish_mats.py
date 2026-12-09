"""Material helpers for the polish stage.
Rule: keep each material's name and its Principled BSDF node (drivers address its sockets by index). Only
sockets that carry no driver (Base Color, Roughness, Normal, Coat, Emission Color) are fed from new nodes."""
import bpy


def _bsdf(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _clear_link(nt, sock):
    for l in list(sock.links):
        nt.links.remove(l)


def N(nt, typ, x=0, y=0, **kw):
    n = nt.nodes.new(typ)
    n.location = (x, y)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def link(nt, a, b):
    nt.links.new(a, b)


def new_mat(name, color, metallic=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*color, 1)
    return m


def ramp(nt, fac_out, c0, c1, x=0, y=0, p0=0.0, p1=1.0):
    r = N(nt, "ShaderNodeValToRGB", x, y)
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = p0, p1
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*c0, 1), (*c1, 1)
    link(nt, fac_out, r.inputs["Fac"])
    return r


def surface(mat, *, color=None, color_var=0.0, rough=None, rough_var=0.0, scale=40.0, aniso=(1, 1, 1), bump=0.0,
            bump_dist=0.01, detail=6.0, metallic=None, coat=None, coat_rough=0.04, coords="Object", noise_rough=0.55):
    """Layered surface: noise-driven colour/roughness variation + bump, optional clear coat. Brushed metal = aniso (1, 60, 1)."""
    nt = mat.node_tree
    b = _bsdf(mat)
    tc = N(nt, "ShaderNodeTexCoord", -900, 0)
    mp = N(nt, "ShaderNodeMapping", -700, 0)
    mp.inputs["Scale"].default_value = aniso
    link(nt, tc.outputs["Object" if coords == "Object" else "Generated"], mp.inputs["Vector"])
    nz = N(nt, "ShaderNodeTexNoise", -500, 0)
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = noise_rough
    link(nt, mp.outputs["Vector"], nz.inputs["Vector"])
    fac = nz.outputs["Fac"]
    if color is not None:
        if color_var:
            lo = tuple(max(0.0, c * (1 - color_var)) for c in color)
            hi = tuple(min(1.0, c * (1 + color_var)) for c in color)
            r = ramp(nt, fac, lo, hi, -250, 200, 0.35, 0.65)
            _clear_link(nt, b.inputs["Base Color"])
            link(nt, r.outputs["Color"], b.inputs["Base Color"])
        else:
            b.inputs["Base Color"].default_value = (*color, 1)
    if rough is not None:
        if rough_var:
            mr = N(nt, "ShaderNodeMapRange", -250, -100)
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = max(0.0, rough - rough_var), min(1.0, rough + rough_var)
            link(nt, fac, mr.inputs["Value"])
            _clear_link(nt, b.inputs["Roughness"])
            link(nt, mr.outputs["Result"], b.inputs["Roughness"])
        else:
            b.inputs["Roughness"].default_value = rough
    if metallic is not None:
        b.inputs["Metallic"].default_value = metallic
    if bump:
        bn = N(nt, "ShaderNodeBump", -250, -350)
        bn.inputs["Strength"].default_value, bn.inputs["Distance"].default_value = bump, bump_dist
        link(nt, fac, bn.inputs["Height"])
        _clear_link(nt, b.inputs["Normal"])
        link(nt, bn.outputs["Normal"], b.inputs["Normal"])
    if coat is not None:
        for k, v in (("Coat Weight", coat), ("Coat Roughness", coat_rough)):
            if k in b.inputs:
                b.inputs[k].default_value = v
    return nt


def stripes(mat, count, axis=0, width=0.08, dark=0.55, coords="Generated", socket="Base Color"):
    """Fine marker lines across the length of a layer. Generated coordinates stay glued to the bending mesh, so the
    lines bend with each layer and show how far each layer slides."""
    nt = mat.node_tree
    b = _bsdf(mat)
    tc = N(nt, "ShaderNodeTexCoord", -1100, -600)
    sp = N(nt, "ShaderNodeSeparateXYZ", -900, -600)
    link(nt, tc.outputs[coords], sp.inputs["Vector"])
    mul = N(nt, "ShaderNodeMath", -700, -600, operation="MULTIPLY")
    mul.inputs[1].default_value = count
    link(nt, sp.outputs["XYZ"[axis]], mul.inputs[0])
    fr = N(nt, "ShaderNodeMath", -520, -600, operation="FRACT")
    link(nt, mul.outputs[0], fr.inputs[0])
    ab = N(nt, "ShaderNodeMath", -340, -600, operation="LESS_THAN")
    ab.inputs[1].default_value = width
    link(nt, fr.outputs[0], ab.inputs[0])
    mix = N(nt, "ShaderNodeMix", -150, -600, data_type="RGBA")
    mix.blend_type = "MULTIPLY"
    mix.inputs["B"].default_value = (dark, dark, dark, 1)
    link(nt, ab.outputs[0], mix.inputs["Factor"])
    src = b.inputs[socket]
    if src.links:
        link(nt, src.links[0].from_socket, mix.inputs["A"])
        _clear_link(nt, src)
    else:
        mix.inputs["A"].default_value = src.default_value
    link(nt, mix.outputs["Result"], src)
    return nt


def emission_color(mat, out_socket):
    """Feed the (undriven) Emission Color socket; Emission Strength driver is untouched."""
    nt = mat.node_tree
    b = _bsdf(mat)
    _clear_link(nt, b.inputs["Emission Color"])
    link(nt, out_socket, b.inputs["Emission Color"])


def screen_content(mat, *, top, bottom, icons, tile=0.012, region=(0.0, 0.0), strength_mul=0.55, vertical_axis=1, cols_axis=0, span=0.12, hue=0.0):
    """Diegetic phone UI without text: a vertical gradient wallpaper plus a grid of rounded icon tiles.
    top/bottom: wallpaper colours; icons: tuple of two tile colours. Colours are kept low so the driven strength never burns white."""
    nt = mat.node_tree
    b = _bsdf(mat)
    tc = N(nt, "ShaderNodeTexCoord", -1300, 400)
    sp = N(nt, "ShaderNodeSeparateXYZ", -1100, 400)
    link(nt, tc.outputs["Object"], sp.inputs["Vector"])
    # wallpaper: gradient along screen height
    gz = N(nt, "ShaderNodeMapRange", -900, 600)
    gz.inputs["From Min"].default_value, gz.inputs["From Max"].default_value = -span / 2, span / 2
    link(nt, sp.outputs["Z"], gz.inputs["Value"])
    wall = ramp(nt, gz.outputs["Result"], bottom, top, -650, 600)
    # icon grid: brick texture on (x, z)
    comb = N(nt, "ShaderNodeCombineXYZ", -900, 200)
    link(nt, sp.outputs["X"], comb.inputs["X"])
    link(nt, sp.outputs["Z"], comb.inputs["Y"])
    mp = N(nt, "ShaderNodeMapping", -700, 200)
    mp.inputs["Scale"].default_value = (1.0 / tile, 1.0 / tile, 1.0)
    link(nt, comb.outputs["Vector"], mp.inputs["Vector"])
    br = N(nt, "ShaderNodeTexBrick", -500, 200)
    br.offset = 0.0
    br.inputs["Color1"].default_value = (*icons[0], 1)
    br.inputs["Color2"].default_value = (*icons[1], 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.3
    br.inputs["Mortar Smooth"].default_value = 0.25
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    link(nt, mp.outputs["Vector"], br.inputs["Vector"])
    mask = br.outputs["Fac"]
    mix = N(nt, "ShaderNodeMix", -250, 400, data_type="RGBA")
    link(nt, mask, mix.inputs["Factor"])
    link(nt, br.outputs["Color"], mix.inputs["A"])
    link(nt, wall.outputs["Color"], mix.inputs["B"])
    emission_color(mat, mix.outputs["Result"])
    _clear_link(nt, b.inputs["Base Color"])
    link(nt, mix.outputs["Result"], b.inputs["Base Color"])
    return nt
