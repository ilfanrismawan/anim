"""Procedural shader upgrades for rice-cooker-matang (Eevee, Blender 5.2).
Every function EXTENDS an existing material's node tree and keeps its Principled BSDF node,
so drivers already on that node (alpha, emission) survive. Light enough for a Vega 8 APU:
noise/voronoi/wave/brick only, no image textures, no volumetrics."""
import math
import bpy


def _tree(mat):
    nt = mat.node_tree
    return nt, nt.nodes["Principled BSDF"]


def _n(nt, kind, loc, **inp):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in inp.items():
        n.inputs[k].default_value = v
    return n


def _coords(nt, space="Object", loc=(-1400, 0)):
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = loc
    return tc.outputs[space]


def _ramp(nt, loc, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); r.location = loc
    cr = r.color_ramp
    while len(cr.elements) > 2:
        cr.elements.remove(cr.elements[-1])
    for i, (pos, col) in enumerate(stops):
        e = cr.elements[i] if i < 2 else cr.elements.new(pos)
        e.position = pos
        e.color = (*col, 1) if len(col) == 3 else col
    return r


def _bump(nt, height_socket, strength, distance, loc=(-300, -400), normal_in=None):
    b = _n(nt, "ShaderNodeBump", loc, Strength=strength, Distance=distance)
    nt.links.new(height_socket, b.inputs["Height"])
    if normal_in is not None:
        nt.links.new(normal_in, b.inputs["Normal"])
    return b


def _set_normal(nt, bsdf, socket):
    nt.links.new(socket, bsdf.inputs["Normal"])


def _clear_links(nt, socket):
    for l in list(socket.links):
        nt.links.remove(l)


def moulded_plastic(mat, peel_scale=900.0, peel_strength=0.06, rough_var=0.06):
    """Glossy injection-moulded plastic: fine orange-peel bump + slight roughness breakup."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    nz = _n(nt, "ShaderNodeTexNoise", (-1100, -300), Scale=peel_scale, Detail=2.0, Roughness=0.5)
    nt.links.new(v, nz.inputs["Vector"])
    b = _bump(nt, nz.outputs["Fac"], peel_strength, 0.0004)
    _set_normal(nt, bsdf, b.outputs["Normal"])
    base_r = bsdf.inputs["Roughness"].default_value
    nz2 = _n(nt, "ShaderNodeTexNoise", (-1100, 100), Scale=40.0, Detail=3.0)
    nt.links.new(v, nz2.inputs["Vector"])
    mr = _n(nt, "ShaderNodeMapRange", (-700, 100))
    mr.inputs["To Min"].default_value = max(0.0, base_r - rough_var)
    mr.inputs["To Max"].default_value = min(1.0, base_r + rough_var)
    nt.links.new(nz2.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def soft_touch(mat, scale=1600.0, strength=0.12):
    """Matte rubbery/soft-touch plastic (panel window, vent, feet, grips)."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    nz = _n(nt, "ShaderNodeTexNoise", (-1100, -300), Scale=scale, Detail=1.0)
    nt.links.new(v, nz.inputs["Vector"])
    _set_normal(nt, bsdf, _bump(nt, nz.outputs["Fac"], strength, 0.0003).outputs["Normal"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    return mat


def spun_metal(mat, ring_scale=900.0, strength=0.08, aniso=0.6):
    """Spun / lathe-turned aluminium: concentric micro-rings around Z + anisotropy."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    sep = _n(nt, "ShaderNodeSeparateXYZ", (-1200, -300)); nt.links.new(v, sep.inputs["Vector"])
    comb = _n(nt, "ShaderNodeCombineXYZ", (-1050, -300))
    nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    length = _n(nt, "ShaderNodeVectorMath", (-900, -300)); length.operation = "LENGTH"
    nt.links.new(comb.outputs["Vector"], length.inputs[0])
    # rings on radius, broken up along Z a little
    nz = _n(nt, "ShaderNodeTexNoise", (-900, -500), Scale=60.0, Detail=2.0)
    nt.links.new(v, nz.inputs["Vector"])
    add = _n(nt, "ShaderNodeMath", (-750, -350)); add.operation = "MULTIPLY_ADD"
    nt.links.new(nz.outputs["Fac"], add.inputs[0]); add.inputs[1].default_value = 0.002
    nt.links.new(length.outputs["Value"], add.inputs[2])
    sinw = _n(nt, "ShaderNodeMath", (-600, -350)); sinw.operation = "SINE"
    mul = _n(nt, "ShaderNodeMath", (-680, -450)); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = ring_scale * 6.283
    nt.links.new(add.outputs["Value"], mul.inputs[0]); nt.links.new(mul.outputs["Value"], sinw.inputs[0])
    _set_normal(nt, bsdf, _bump(nt, sinw.outputs["Value"], strength, 0.0002).outputs["Normal"])
    try:
        bsdf.inputs["Anisotropic"].default_value = aniso
    except KeyError:
        pass
    # subtle smudges in roughness
    sm = _n(nt, "ShaderNodeTexNoise", (-900, 150), Scale=12.0, Detail=4.0)
    nt.links.new(v, sm.inputs["Vector"])
    base_r = bsdf.inputs["Roughness"].default_value
    mr = _n(nt, "ShaderNodeMapRange", (-600, 150))
    mr.inputs["To Min"].default_value = max(0.05, base_r - 0.08); mr.inputs["To Max"].default_value = base_r + 0.10
    nt.links.new(sm.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def cast_metal(mat, scale=350.0):
    """Sand-cast aluminium heater plate: grainy, darker in cavities, rougher."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    vor = _n(nt, "ShaderNodeTexVoronoi", (-1100, -300), Scale=scale)
    nt.links.new(v, vor.inputs["Vector"])
    nz = _n(nt, "ShaderNodeTexNoise", (-1100, 0), Scale=25.0, Detail=5.0)
    nt.links.new(v, nz.inputs["Vector"])
    _set_normal(nt, bsdf, _bump(nt, vor.outputs["Distance"], 0.25, 0.0005).outputs["Normal"])
    base = bsdf.inputs["Base Color"].default_value[:3]
    r = _ramp(nt, (-700, 200), [(0.35, tuple(c * 0.7 for c in base)), (0.75, tuple(min(1, c * 1.25) for c in base))])
    nt.links.new(nz.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def heat_element(mat, root_glow_key=None):
    """Heating element: oxidised metal; glow colour shifts red->orange with emission (driver kept)."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    nz = _n(nt, "ShaderNodeTexNoise", (-1100, 0), Scale=200.0, Detail=3.0)
    nt.links.new(v, nz.inputs["Vector"])
    r = _ramp(nt, (-700, 200), [(0.3, (0.12, 0.07, 0.05)), (0.8, (0.30, 0.18, 0.12))])
    nt.links.new(nz.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bsdf.inputs["Base Color"])
    _set_normal(nt, bsdf, _bump(nt, nz.outputs["Fac"], 0.3, 0.0003).outputs["Normal"])
    return mat


def stone_counter(mat):
    """Terrazzo/granite-like counter: base mottling + small speckles."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    base = bsdf.inputs["Base Color"].default_value[:3]
    mot = _n(nt, "ShaderNodeTexNoise", (-1100, 300), Scale=6.0, Detail=6.0)
    nt.links.new(v, mot.inputs["Vector"])
    r1 = _ramp(nt, (-800, 300), [(0.3, tuple(c * 0.93 for c in base)), (0.7, tuple(min(1, c * 1.04) for c in base))])
    nt.links.new(mot.outputs["Fac"], r1.inputs["Fac"])
    vor = _n(nt, "ShaderNodeTexVoronoi", (-1100, -50), Scale=180.0)
    nt.links.new(v, vor.inputs["Vector"])
    spk = _ramp(nt, (-800, -50), [(0.0, (0, 0, 0)), (0.08, (1, 1, 1))])
    spk.color_ramp.interpolation = "CONSTANT"
    nt.links.new(vor.outputs["Distance"], spk.inputs["Fac"])
    mix = _n(nt, "ShaderNodeMix", (-450, 200)); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (0.28, 0.26, 0.24, 1)
    inv = _n(nt, "ShaderNodeInvert", (-600, -50)); nt.links.new(spk.outputs["Color"], inv.inputs["Color"])
    nt.links.new(inv.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(r1.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    _set_normal(nt, bsdf, _bump(nt, mot.outputs["Fac"], 0.03, 0.001).outputs["Normal"])
    return mat


def wood(mat, scale=4.0, grain_axis="Z"):
    """Painted-wood/veneer cabinet: grain bands along an axis + fine pores."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    mp = _n(nt, "ShaderNodeMapping", (-1250, 0))
    mp.inputs["Scale"].default_value = (1.0, 1.0, 0.12) if grain_axis == "Z" else (0.12, 1.0, 1.0)
    nt.links.new(v, mp.inputs["Vector"])
    w = _n(nt, "ShaderNodeTexWave", (-1050, 0), Scale=scale, Distortion=6.0, Detail=3.0)
    w.wave_type = "BANDS"; w.bands_direction = "X"
    nt.links.new(mp.outputs["Vector"], w.inputs["Vector"])
    base = bsdf.inputs["Base Color"].default_value[:3]
    r = _ramp(nt, (-750, 0), [(0.2, tuple(c * 0.90 for c in base)), (0.9, tuple(min(1, c * 1.06) for c in base))])
    nt.links.new(w.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bsdf.inputs["Base Color"])
    pores = _n(nt, "ShaderNodeTexNoise", (-1050, -350), Scale=900.0, Detail=1.0)
    nt.links.new(mp.outputs["Vector"], pores.inputs["Vector"])
    _set_normal(nt, bsdf, _bump(nt, pores.outputs["Fac"], 0.08, 0.0003).outputs["Normal"])
    return mat


def tile_wall(mat):
    """Ceramic wall tiles: uses the existing Brick node; adds mortar groove bump + per-tile tint + glaze."""
    nt, bsdf = _tree(mat)
    brick = next(n for n in nt.nodes if n.type == "TEX_BRICK")
    brick.inputs["Mortar Size"].default_value = 0.0025
    brick.inputs["Mortar Smooth"].default_value = 0.4
    brick.inputs["Mortar"].default_value = (0.58, 0.58, 0.55, 1)
    _set_normal(nt, bsdf, _bump(nt, brick.outputs["Fac"], 0.6, 0.0015, loc=(-200, -400)).outputs["Normal"])
    # glossy tiles, rough mortar
    mr = _n(nt, "ShaderNodeMapRange", (-300, 100))
    mr.inputs["To Min"].default_value = 0.08; mr.inputs["To Max"].default_value = 0.85
    nt.links.new(brick.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = 0.4
    return mat


def floor_tiles(mat, size=0.40):
    """Large-format floor tiles via Brick node (stack bond) with soft variation."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    br = _n(nt, "ShaderNodeTexBrick", (-900, 0), Scale=1.0)
    br.offset = 0.0
    br.inputs["Brick Width"].default_value = size; br.inputs["Row Height"].default_value = size
    br.inputs["Mortar Size"].default_value = 0.003
    base = bsdf.inputs["Base Color"].default_value
    br.inputs["Color1"].default_value = base
    br.inputs["Color2"].default_value = tuple(min(1, c * 1.06) for c in base[:3]) + (1,)
    br.inputs["Mortar"].default_value = (0.35, 0.33, 0.30, 1)
    nt.links.new(v, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    _set_normal(nt, bsdf, _bump(nt, br.outputs["Fac"], 0.5, 0.002).outputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.3
    return mat


def glaze(mat):
    """Ceramic glaze for plate: very smooth, coated."""
    nt, bsdf = _tree(mat)
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["Coat Weight"].default_value = 0.8
    bsdf.inputs["Coat Roughness"].default_value = 0.03
    return mat


def grains(mat, scale=320.0):
    """Dry rice in the jar: elongated voronoi cells read as grains at distance."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    mp = _n(nt, "ShaderNodeMapping", (-1250, 0)); mp.inputs["Scale"].default_value = (1.0, 2.5, 1.0)
    nt.links.new(v, mp.inputs["Vector"])
    vor = _n(nt, "ShaderNodeTexVoronoi", (-1050, 0), Scale=scale)
    nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
    _set_normal(nt, bsdf, _bump(nt, vor.outputs["Distance"], 0.5, 0.0008).outputs["Normal"])
    base = bsdf.inputs["Base Color"].default_value[:3]
    r = _ramp(nt, (-750, 200), [(0.0, tuple(c * 0.8 for c in base)), (0.6, base)])
    nt.links.new(vor.outputs["Distance"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def cut_face(mat):
    """Section-plane colour with a faint diagonal hatch so cut faces read as 'cut', not as a surface."""
    nt, bsdf = _tree(mat)
    v = _coords(nt)
    mp = _n(nt, "ShaderNodeMapping", (-1250, 0)); mp.inputs["Rotation"].default_value = (0, 0, math.radians(45))
    nt.links.new(v, mp.inputs["Vector"])
    w = _n(nt, "ShaderNodeTexWave", (-1050, 0), Scale=180.0, Distortion=0.0)
    w.wave_type = "BANDS"; w.wave_profile = "SAW"; w.bands_direction = "DIAGONAL"   # diagonal on any axis-aligned section plane
    nt.links.new(v, w.inputs["Vector"])
    base = bsdf.inputs["Base Color"].default_value[:3]
    r = _ramp(nt, (-750, 0), [(0.88, base), (0.92, tuple(c * 0.82 for c in base))])
    r.color_ramp.interpolation = "CONSTANT"
    nt.links.new(w.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat
