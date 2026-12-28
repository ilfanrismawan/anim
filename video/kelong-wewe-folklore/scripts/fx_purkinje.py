"""FX_purkinje_vision: compositor node group that shows how the EYE perceives a dimming scene (S14, S15, S19).
Build asset:  blender -b -P scripts/fx_purkinje.py            -> assets/FX_purkinje_vision.blend (NG_PurkinjeVision, fake user)
Use in a shot: import fx_purkinje; fx_purkinje.apply(scene)  -> scene["purkinje_vision"] drives the effect.

scene["purkinje_vision"]: 1.0 = cone vision (normal colours) .. ~0.5 = mesopic .. 0.0 = rod vision.
  - c07 (Purkinje): red loses brightness first (red channel attenuates from 0.9 down), green/blue hold longer.
  - c06: below ~0.45 colour drains toward a rod 'luminance' (weights ~0.03 R / 0.52 G / 0.45 B: rods barely see red).
  - c08: below ~0.4 a soft blur = lower rod acuity ("bentuk jadi samar").
This is a STYLIZED PERCEPTION SIMULATION (a grade on the rendered image), not a physical light change. It is a
photographic colour/blur grade, not an editorial overlay (no text, labels or graphics).
"""
import pathlib

import bpy

GROUP = "NG_PurkinjeVision"


def _maprange(g, src, a, b, c, d, loc):
    m = g.nodes.new("ShaderNodeMapRange"); m.location = loc; m.interpolation_type = "SMOOTHSTEP"
    m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b
    m.inputs["To Min"].default_value = c; m.inputs["To Max"].default_value = d
    g.links.new(src, m.inputs["Value"])
    return m.outputs["Result"]


def _math(g, op, a, b, loc):
    m = g.nodes.new("ShaderNodeMath"); m.operation = op; m.location = loc
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            g.links.new(v, m.inputs[i])
    return m.outputs[0]


def build_group():
    g = bpy.data.node_groups.get(GROUP)
    if g:
        return g
    g = bpy.data.node_groups.new(GROUP, "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    s = g.interface.new_socket("vision", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 1.0
    s = g.interface.new_socket("blur_px", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 7.0
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi = g.nodes.new("NodeGroupInput"); gi.location = (-1400, 0)
    go = g.nodes.new("NodeGroupOutput"); go.location = (900, 0)
    v = gi.outputs["vision"]
    sep = g.nodes.new("CompositorNodeSeparateColor"); sep.location = (-1150, 250)
    g.links.new(gi.outputs["Image"], sep.inputs["Image"])
    R, G, B = sep.outputs["Red"], sep.outputs["Green"], sep.outputs["Blue"]
    # c07: per-channel fade, red first
    kR = _maprange(g, v, 0.3, 0.9, 0.16, 1.0, (-900, 450))
    kG = _maprange(g, v, 0.05, 0.6, 0.55, 1.0, (-900, 250))
    kB = _maprange(g, v, 0.05, 0.5, 0.68, 1.0, (-900, 50))
    mes = g.nodes.new("CompositorNodeCombineColor"); mes.location = (-450, 300)
    g.links.new(_math(g, "MULTIPLY", R, kR, (-650, 450)), mes.inputs["Red"])
    g.links.new(_math(g, "MULTIPLY", G, kG, (-650, 300)), mes.inputs["Green"])
    g.links.new(_math(g, "MULTIPLY", B, kB, (-650, 150)), mes.inputs["Blue"])
    g.links.new(sep.outputs["Alpha"], mes.inputs["Alpha"])
    # c06: rod luminance (no colour), slightly cool
    lum = _math(g, "ADD", _math(g, "MULTIPLY", R, 0.03, (-900, -150)),
                _math(g, "ADD", _math(g, "MULTIPLY", G, 0.52, (-900, -300)), _math(g, "MULTIPLY", B, 0.45, (-900, -450)), (-700, -350)),
                (-500, -200))
    rod = g.nodes.new("CompositorNodeCombineColor"); rod.location = (-300, -200)
    for ch, k in (("Red", 0.8), ("Green", 0.9), ("Blue", 1.06)):
        g.links.new(_math(g, "MULTIPLY", lum, k, (-450, -350)), rod.inputs[ch])
    g.links.new(sep.outputs["Alpha"], rod.inputs["Alpha"])
    sat = _maprange(g, v, 0.02, 0.45, 0.0, 1.0, (-300, 100))
    mix = g.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.location = (0, 150)
    g.links.new(sat, mix.inputs["Factor"]); g.links.new(rod.outputs["Image"], mix.inputs["A"]); g.links.new(mes.outputs["Image"], mix.inputs["B"])
    # c08: acuity drop
    bl = g.nodes.new("CompositorNodeBlur"); bl.location = (250, -100)
    g.links.new(mix.outputs["Result"], bl.inputs["Image"])
    try:
        g.links.new(gi.outputs["blur_px"], bl.inputs["Size"])
    except Exception:
        pass
    sharp = _maprange(g, v, 0.0, 0.4, 0.0, 1.0, (250, 250))
    fin = g.nodes.new("ShaderNodeMix"); fin.data_type = "RGBA"; fin.location = (600, 100)
    g.links.new(sharp, fin.inputs["Factor"]); g.links.new(bl.outputs["Image"], fin.inputs["A"]); g.links.new(mix.outputs["Result"], fin.inputs["B"])
    g.links.new(fin.outputs["Result"], go.inputs["Image"])
    g.use_fake_user = True
    return g


def apply(scene, vision=1.0, blur_px=None):
    """Wire RenderLayers -> NG_PurkinjeVision -> output and drive 'vision' from scene['purkinje_vision']."""
    g = build_group()
    scene["purkinje_vision"] = float(scene.get("purkinje_vision", vision))
    ui = scene.id_properties_ui("purkinje_vision")
    ui.update(min=0.0, max=1.0, description="1 = penglihatan kerucut (normal) .. 0 = penglihatan batang (abu-abu, samar)")
    tree = bpy.data.node_groups.new(f"COMP_{scene.name}", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = tree.nodes.new("CompositorNodeRLayers"); rl.location = (-300, 0); rl.scene = scene
    gn = tree.nodes.new("CompositorNodeGroup"); gn.node_tree = g; gn.location = (0, 0); gn.name = "PurkinjeVision"
    out = tree.nodes.new("NodeGroupOutput"); out.location = (300, 0)
    tree.links.new(rl.outputs["Image"], gn.inputs["Image"]); tree.links.new(gn.outputs["Image"], out.inputs["Image"])
    if blur_px is not None:
        gn.inputs["blur_px"].default_value = blur_px
    else:  # keep the blur proportional to frame width (7 px at 1080)
        gn.inputs["blur_px"].default_value = 7.0 * scene.render.resolution_x * scene.render.resolution_percentage / 100 / 1080
    fc = gn.inputs["vision"].driver_add("default_value")
    var = fc.driver.variables.new(); var.name = "var"; var.type = "SINGLE_PROP"
    var.targets[0].id_type = "SCENE"; var.targets[0].id = scene; var.targets[0].data_path = '["purkinje_vision"]'
    fc.driver.expression = "var"
    scene.compositing_node_group = tree
    scene.render.use_compositing = True
    return tree


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import kw_common as C
    C.reset()
    g = build_group()
    g["note"] = __doc__
    C.save(C.ASSETS / "FX_purkinje_vision.blend")
