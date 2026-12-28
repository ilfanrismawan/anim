"""Procedural detail materials (no image textures -> nothing to pack, Eevee-cheap). Object-space coords in meters."""
import bpy


def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    return m, nt, nt.links, b


def _ramp(nt, stops, loc=(0, 0)):
    r = nt.nodes.new("ShaderNodeValToRGB"); r.location = loc
    cr = r.color_ramp
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = (*stops[0][1], 1)
    for p, c in stops[1:]:
        e = cr.elements.new(p); e.color = (*c, 1)
    return r


def _coord(nt, kind="Object"):
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-1200, 0)
    return tc.outputs[kind]


def _bump(nt, L, b, height_socket, strength=0.3, distance=0.002):
    bp = nt.nodes.new("ShaderNodeBump"); bp.location = (200, -400)
    bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = distance
    L.new(height_socket, bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return bp


def wood_planks(name, c_dark, c_light, plank_w=0.14, plank_l=1.2, rough=0.5):
    """Floor boards: brick texture rows = planks, wave texture = grain, gaps darkened and bumped."""
    m, nt, L, b = _new(name)
    co = _coord(nt)
    br = nt.nodes.new("ShaderNodeTexBrick"); br.location = (-900, 200)
    br.offset = 0.5; br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = plank_l; br.inputs["Row Height"].default_value = plank_w
    br.inputs["Mortar Size"].default_value = 0.003; br.inputs["Mortar Smooth"].default_value = 0.2
    br.inputs["Color1"].default_value = (*c_light, 1); br.inputs["Color2"].default_value = (*c_dark, 1)
    br.inputs["Mortar"].default_value = (0.03, 0.02, 0.015, 1)
    L.new(co, br.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.location = (-900, -200); wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 18.0; wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3.0
    L.new(co, wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.location = (-500, 100)
    mix.inputs["Factor"].default_value = 0.25
    L.new(br.outputs["Color"], mix.inputs["A"])
    g = _ramp(nt, [(0.0, (0.75, 0.75, 0.75)), (1.0, (1, 1, 1))], (-700, -200)); L.new(wv.outputs["Fac"], g.inputs["Fac"])
    L.new(g.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(br.outputs["Fac"], inv.inputs[1])
    _bump(nt, L, b, inv.outputs[0], 0.4, 0.002)
    m.diffuse_color = (*c_light, 1)
    return m


def wood_grain(name, color, rough=0.5, scale=10.0):
    m, nt, L, b = _new(name)
    co = _coord(nt)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.location = (-900, 0); wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = scale * 2.5; wv.inputs["Distortion"].default_value = 8.0; wv.inputs["Detail"].default_value = 3.0
    L.new(co, wv.inputs["Vector"])
    dark = tuple(c * 0.8 for c in color)
    r = _ramp(nt, [(0.0, dark), (0.5, color), (1.0, tuple(min(1, c * 1.07) for c in color))], (-600, 0))
    L.new(wv.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    _bump(nt, L, b, wv.outputs["Fac"], 0.08, 0.001)
    m.diffuse_color = (*color, 1)
    return m


def painted_wall(name, color, low_color=None, split_z=0.9, rough=0.85):
    """Matte paint with a faint roller texture; optional darker lower band (two-tone wall)."""
    m, nt, L, b = _new(name)
    co = _coord(nt)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-900, -200); nz.inputs["Scale"].default_value = 60.0
    L.new(co, nz.inputs["Vector"])
    col = nt.nodes.new("ShaderNodeRGB"); col.outputs[0].default_value = (*color, 1); col.location = (-700, 200)
    out_col = col.outputs[0]
    if low_color:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-900, 300)
        tcw = nt.nodes.new("ShaderNodeTexCoord"); tcw.location = (-1100, 300)
        geo = nt.nodes.new("ShaderNodeNewGeometry"); geo.location = (-1100, 450)
        L.new(geo.outputs["Position"], sep.inputs[0])          # world position -> same split height on every wall
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "LESS_THAN"; gt.inputs[1].default_value = split_z
        L.new(sep.outputs["Z"], gt.inputs[0])
        lc = nt.nodes.new("ShaderNodeRGB"); lc.outputs[0].default_value = (*low_color, 1); lc.location = (-700, 0)
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-450, 200)
        L.new(gt.outputs[0], mx.inputs["Factor"]); L.new(col.outputs[0], mx.inputs["A"]); L.new(lc.outputs[0], mx.inputs["B"])
        out_col = mx.outputs["Result"]
    L.new(out_col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    _bump(nt, L, b, nz.outputs["Fac"], 0.05, 0.002)
    m.diffuse_color = (*color, 1)
    return m


def dotted_fabric(name, base, dot, dot_scale=25.0, dot_size=0.12, rough=0.9, sheen=0.3):
    """Fabric with a scattered dot/star-like print (voronoi cells) and a soft weave bump."""
    m, nt, L, b = _new(name)
    co = _coord(nt)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.location = (-900, 200); vo.inputs["Scale"].default_value = dot_scale
    vo.inputs["Randomness"].default_value = 0.8
    L.new(co, vo.inputs["Vector"])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.location = (-650, 200); lt.inputs[1].default_value = dot_size
    L.new(vo.outputs["Distance"], lt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-400, 200)
    mx.inputs["A"].default_value = (*base, 1); mx.inputs["B"].default_value = (*dot, 1)
    L.new(lt.outputs[0], mx.inputs["Factor"]); L.new(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Sheen Weight"].default_value = sheen
    except KeyError:
        pass
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.location = (-900, -250); wv.inputs["Scale"].default_value = 260.0
    L.new(co, wv.inputs["Vector"])
    _bump(nt, L, b, wv.outputs["Fac"], 0.06, 0.0005)
    m.diffuse_color = (*base, 1)
    return m


def rings_rug(name, c1, c2, rings=6.0):
    m, nt, L, b = _new(name)
    co = _coord(nt)
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; ln.location = (-900, 0)
    L.new(co, ln.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = rings; mu.location = (-700, 0)
    L.new(ln.outputs["Value"], mu.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "PINGPONG"; fr.inputs[1].default_value = 0.5; fr.location = (-550, 0)
    L.new(mu.outputs[0], fr.inputs[0])
    r = _ramp(nt, [(0.0, c1), (0.35, c1), (0.42, c2), (0.5, c2)], (-350, 0))
    L.new(fr.outputs[0], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 1.0
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 300.0; L.new(co, nz.inputs["Vector"])
    _bump(nt, L, b, nz.outputs["Fac"], 0.25, 0.002)
    m.diffuse_color = (*c1, 1)
    return m


def night_sky(name):
    """Emissive window backdrop: gradient + stars (night) mixable to warm morning via node 'SkyMix' Fac."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; L = nt.links; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
    em = nt.nodes.new("ShaderNodeEmission"); em.name = "SkyEmit"; em.location = (500, 0)
    co = nt.nodes.new("ShaderNodeTexCoord"); co.location = (-900, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, 200); L.new(co.outputs["Generated"], sep.inputs[0])
    grad = _ramp(nt, [(0.0, (0.05, 0.08, 0.2)), (1.0, (0.01, 0.015, 0.05))], (-500, 200))
    L.new(sep.outputs["X"], grad.inputs["Fac"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.location = (-700, -150); vo.inputs["Scale"].default_value = 140.0
    L.new(co.outputs["Generated"], vo.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "LESS_THAN"; st.inputs[1].default_value = 0.035; st.location = (-500, -150)
    L.new(vo.outputs["Distance"], st.inputs[0])
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = 0.8; sm.location = (-350, -150)
    L.new(st.outputs[0], sm.inputs[0])
    add = nt.nodes.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.location = (-200, 100)
    add.inputs["Factor"].default_value = 1.0
    L.new(grad.outputs["Color"], add.inputs["A"]); L.new(sm.outputs[0], add.inputs["B"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.name = "SkyMix"; mix.location = (100, 100)
    L.new(add.outputs["Result"], mix.inputs["A"]); mix.inputs["B"].default_value = (1.0, 0.78, 0.55, 1)
    L.new(mix.outputs["Result"], em.inputs["Color"]); L.new(em.outputs[0], out.inputs["Surface"])
    em.inputs["Strength"].default_value = 1.0
    return m


def skin(name, color, blush=None, sss=0.15):
    m, nt, L, b = _new(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.48
    try:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.01
    except KeyError:
        pass
    co = _coord(nt)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 400.0; L.new(co, nz.inputs["Vector"])
    _bump(nt, L, b, nz.outputs["Fac"], 0.04, 0.0003)
    m.diffuse_color = (*color, 1)
    return m


def hair(name, color):
    m, nt, L, b = _new(name)
    co = _coord(nt)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.bands_direction = "Z"; wv.wave_profile = "SAW"; wv.location = (-900, 0)
    wv.inputs["Scale"].default_value = 90.0; wv.inputs["Distortion"].default_value = 3.0
    L.new(co, wv.inputs["Vector"])
    r = _ramp(nt, [(0.0, color), (1.0, tuple(min(1, c * 2.6 + 0.02) for c in color))], (-600, 0))
    L.new(wv.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    try:
        b.inputs["Coat Weight"].default_value = 0.2
    except KeyError:
        pass
    _bump(nt, L, b, wv.outputs["Fac"], 0.25, 0.001)
    m.diffuse_color = (*color, 1)
    return m


def striped_fabric(name, base, stripe, scale=30.0, width=0.35, axis="Z", rough=0.85, sheen=0.35, coord="Object"):
    """Classic pyjama stripes along one axis + soft weave bump. coord="Generated" = fixed stripe count per part
    (use for unapplied-scale primitives such as bone-parented ellipsoid limbs)."""
    m, nt, L, b = _new(name)
    co = _coord(nt, coord)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-1000, 200); L.new(co, sep.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = scale; mu.location = (-850, 200)
    L.new(sep.outputs[axis], mu.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; fr.location = (-700, 200); L.new(mu.outputs[0], fr.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width; lt.location = (-550, 200)
    L.new(fr.outputs[0], lt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-350, 200)
    mx.inputs["A"].default_value = (*base, 1); mx.inputs["B"].default_value = (*stripe, 1)
    L.new(lt.outputs[0], mx.inputs["Factor"]); L.new(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Sheen Weight"].default_value = sheen
    except KeyError:
        pass
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 260.0; L.new(co, wv.inputs["Vector"])
    _bump(nt, L, b, wv.outputs["Fac"], 0.06, 0.0005)
    m.diffuse_color = (*base, 1)
    return m
