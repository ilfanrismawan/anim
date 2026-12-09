"""Procedural Eevee-safe materials for pocong-folklore (Blender 5.2.3 LTS)."""
import bpy


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    return m, nt, nt.links, b


def principled(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, emit_strength=0.0,
               alpha=1.0, coat=0.0, ior=1.45, blended=False):
    m, nt, L, b = _new(name)
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if alpha < 1.0 or blended:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    m.diffuse_color = (*color, 1.0)
    return m


def cloth_cotton(name, color=(0.90, 0.89, 0.85), rough=0.88, bump_strength=0.14, alpha=1.0, blended=False):
    """Woven white/off-white cotton fabric with fine cross-hatch weave bump."""
    m, nt, L, b = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv1 = nt.nodes.new("ShaderNodeTexWave")
    wv1.bands_direction = "X"
    wv1.inputs["Scale"].default_value = 95.0
    wv1.inputs["Distortion"].default_value = 0.8
    wv2 = nt.nodes.new("ShaderNodeTexWave")
    wv2.bands_direction = "Y"
    wv2.inputs["Scale"].default_value = 95.0
    wv2.inputs["Distortion"].default_value = 0.8
    L.new(tc.outputs["Object"], wv1.inputs["Vector"])
    L.new(tc.outputs["Object"], wv2.inputs["Vector"])

    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "ADD"
    L.new(wv1.outputs["Fac"], mx.inputs[0])
    L.new(wv2.outputs["Fac"], mx.inputs[1])

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18.0
    nz.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])

    col_mix = nt.nodes.new("ShaderNodeMix")
    col_mix.data_type = "RGBA"
    col_mix.inputs["Factor"].default_value = 0.08
    col_mix.inputs["A"].default_value = (*color, 1.0)
    col_mix.inputs["B"].default_value = (color[0] * 0.88, color[1] * 0.88, color[2] * 0.86, 1.0)
    L.new(nz.outputs["Fac"], col_mix.inputs["Factor"])
    L.new(col_mix.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Roughness"].default_value = rough
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.35
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_strength
    bp.inputs["Distance"].default_value = 0.0015
    L.new(mx.outputs["Value"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])

    if alpha < 1.0 or blended:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    m.diffuse_color = (*color, 1.0)
    return m


def rope_cord(name, color=(0.82, 0.77, 0.66), rough=0.82):
    """Twisted natural cotton cord / rope material."""
    m, nt, L, b = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = 60.0
    wv.inputs["Distortion"].default_value = 1.5
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (color[0] * 0.78, color[1] * 0.75, color[2] * 0.70, 1.0)
    r.color_ramp.elements[1].color = (*color, 1.0)
    L.new(wv.outputs["Fac"], r.inputs["Fac"])
    L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    bp.inputs["Distance"].default_value = 0.002
    L.new(wv.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*color, 1.0)
    return m


def wood_grain(name, color=(0.45, 0.30, 0.18), rough=0.55, scale=8.0):
    m, nt, L, b = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = scale * 2.0
    wv.inputs["Distortion"].default_value = 7.0
    wv.inputs["Detail"].default_value = 3.0
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (color[0] * 0.76, color[1] * 0.76, color[2] * 0.76, 1.0)
    r.color_ramp.elements[1].color = (min(1, color[0] * 1.12), min(1, color[1] * 1.12), min(1, color[2] * 1.12), 1.0)
    L.new(wv.outputs["Fac"], r.inputs["Fac"])
    L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.0015
    L.new(wv.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*color, 1.0)
    return m


def earth_soil(name, color=(0.24, 0.17, 0.12), rough=0.95):
    m, nt, L, b = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 14.0
    nz.inputs["Detail"].default_value = 6.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (color[0] * 0.65, color[1] * 0.65, color[2] * 0.65, 1.0)
    r.color_ramp.elements[1].color = (min(1, color[0] * 1.25), min(1, color[1] * 1.25), min(1, color[2] * 1.25), 1.0)
    L.new(nz.outputs["Fac"], r.inputs["Fac"])
    L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.004
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*color, 1.0)
    return m
