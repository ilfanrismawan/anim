"""FX_kelong_shadow: an AMBIGUOUS dark shape (S03 end of the gang, S05 shadow sliding over the kampung).
Run: blender -b -P scripts/build_fx_kelong_shadow.py  -> assets/FX_kelong_shadow.blend (collection FX_kelong_shadow)

Horror through atmosphere only: no face, no eyes, no gore, no jumpscare. A tall soft silhouette (long hair, long arms,
like the folk description of kélong wewe) whose edges dissolve into smoke. S19 reveals the dark shape was only a
swaying bush, so keep it ambiguous and place it near ANCHOR_BushEnd in S03.
Controls on CTRL_KelongShadow:
  presence    0..1  opacity of the visible silhouette (fade in/out; never pops)
  caster_only 0|1   1 = invisible to the camera, only its SHADOW is seen (S05 aerial)
  sway        0..1  slow sway (like a bush in the wind), driven by frame -> deterministic
Root: FX_KelongShadow_Root (place at the shot location; feet at z = 0).
"""
import math
import sys
import pathlib

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402

deg = math.radians


def main():
    sc = C.reset()
    root_c = C.collection("FX_kelong_shadow")
    R = C.empty("FX_KelongShadow_Root", root_c, kind="ARROWS", size=0.6)
    ctrl = C.empty("CTRL_KelongShadow", root_c, loc=(0.8, 0, 3.2), parent=R, kind="SPHERE", size=0.12)
    C.prop(ctrl, "presence", 0.0, "Opasitas siluet (0 = tak terlihat .. 1 = penuh)", 0.0, 1.0)
    C.prop(ctrl, "caster_only", 0, "1 = tak terlihat kamera, hanya bayangannya", 0, 1)
    C.prop(ctrl, "cast_light", 0.0, "Cahaya senja rendah di belakang sosok (S05): bayangan panjang melintas ke arah -Y", 0.0, 1.0)
    C.prop(ctrl, "sway", 0.6, "Goyangan pelan seperti semak tertiup angin", 0.0, 1.0)

    # metaball body: tall, thin, long hair to the knees, long hanging arms, long garment (no legs, no face)
    mb = bpy.data.metaballs.new("FX_KelongShadow_MB"); mb.resolution = 0.06; mb.render_resolution = 0.04; mb.threshold = 0.6
    def ball(co, r, kind="BALL", size=None):
        e = mb.elements.new(); e.type = kind; e.co = co; e.radius = r
        if size:
            e.size_x, e.size_y, e.size_z = size
        return e
    ball((0, 0, 2.5), 0.26)                                   # head (no face)
    ball((0, 0.08, 1.95), 0.42, "ELLIPSOID", (0.9, 0.6, 2.0))  # long hair drape (back)
    ball((0, 0.1, 1.25), 0.36, "ELLIPSOID", (0.85, 0.5, 1.8))
    ball((0, 0, 1.7), 0.38, "ELLIPSOID", (0.8, 0.55, 1.5))    # torso
    ball((0, 0, 0.85), 0.46, "ELLIPSOID", (0.95, 0.75, 2.1))  # long garment to the ground
    for s in (1, -1):
        ball((s * 0.3, 0, 1.75), 0.17, "ELLIPSOID", (1, 1, 2.6))     # upper arm
        ball((s * 0.34, 0, 1.12), 0.15, "ELLIPSOID", (1, 1, 3.0))    # long forearm to the knee
    mo = bpy.data.objects.new("FX_KelongShadow_Meta", mb); root_c.objects.link(mo)
    bpy.context.view_layer.objects.active = mo; mo.select_set(True)
    bpy.ops.object.convert(target="MESH")
    body = bpy.context.active_object; body.name = "FX_KelongShadow_Body"; body.data.name = "FX_KelongShadow_Body"
    tex = bpy.data.textures.new("FX_KelongShadow_Noise", "CLOUDS"); tex.noise_scale = 0.18
    d = body.modifiers.new("Ragged", "DISPLACE"); d.texture = tex; d.strength = 0.07; d.mid_level = 0.5
    C.set_smooth(body)

    m = C.principled("MAT_KelongSilhouette", (0.012, 0.012, 0.022), 0.9)
    m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    lw = C.node(nt, "ShaderNodeLayerWeight", loc=(-700, -200), Blend=0.35)
    edge = nt.nodes.new("ShaderNodeMapRange"); edge.location = (-500, -200)      # silhouette edges dissolve (smoky)
    edge.inputs["From Min"].default_value = 0.45; edge.inputs["From Max"].default_value = 0.97
    edge.inputs["To Min"].default_value = 1.0; edge.inputs["To Max"].default_value = 0.0
    nt.links.new(lw.outputs["Facing"], edge.inputs["Value"])
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-700, -450), Scale=3.0, Detail=4.0)
    wisp = nt.nodes.new("ShaderNodeMapRange"); wisp.location = (-500, -450)
    wisp.inputs["From Min"].default_value = 0.22; wisp.inputs["From Max"].default_value = 0.45
    nt.links.new(nz.outputs["Fac"], wisp.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.location = (-300, -300)
    nt.links.new(edge.outputs["Result"], mul.inputs[0]); nt.links.new(wisp.outputs["Result"], mul.inputs[1])
    pres = nt.nodes.new("ShaderNodeValue"); pres.name = pres.label = "presence"; pres.location = (-300, -500)
    C.drive(pres.outputs[0], "default_value", None, ctrl, "presence")
    mul2 = nt.nodes.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.location = (-120, -300)
    nt.links.new(mul.outputs[0], mul2.inputs[0]); nt.links.new(pres.outputs[0], mul2.inputs[1])
    cst = nt.nodes.new("ShaderNodeValue"); cst.name = cst.label = "caster_only"; cst.location = (-120, -500)
    C.drive(cst.outputs[0], "default_value", None, ctrl, "caster_only")
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.location = (50, -300)   # caster: fully opaque shadow
    nt.links.new(mul2.outputs[0], mx.inputs[0]); nt.links.new(cst.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], b.inputs["Alpha"])
    C.assign(body, m)
    C.keep_parent(body, R)
    C.drive(body, "visible_camera", None, ctrl, "caster_only", "var < 0.5")
    # caster mode: solid shadow even when presence is low (shadow, not ghost)
    fc = body.driver_add("rotation_euler", 1)
    dv = fc.driver; dv.type = "SCRIPTED"
    v = dv.variables.new(); v.name = "sway"; v.type = "SINGLE_PROP"; v.targets[0].id = ctrl; v.targets[0].data_path = '["sway"]'
    dv.expression = "sway*0.05*sin(frame/17.0)"
    fc = body.driver_add("rotation_euler", 0)
    dv = fc.driver; dv.type = "SCRIPTED"
    v = dv.variables.new(); v.name = "sway"; v.type = "SINGLE_PROP"; v.targets[0].id = ctrl; v.targets[0].data_path = '["sway"]'
    dv.expression = "sway*0.025*sin(frame/23.0 + 1.3)"
    # low warm "last sunlight" behind the figure: throws its long shadow down the gang toward -Y (S05)
    ld = bpy.data.lights.new("LIGHT_KelongCast", "SPOT"); ld.color = (1.0, 0.6, 0.35); ld.spot_size = deg(70); ld.spot_blend = 0.5
    ld.shadow_soft_size = 0.15
    lo = bpy.data.objects.new("LIGHT_KelongCast", ld); root_c.objects.link(lo)
    lo.location = (0.0, 2.2, 3.1)
    lo.rotation_euler = (C.Vector((0, -10.0, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    C.keep_parent(lo, R)
    C.drive(ld, "energy", None, ctrl, "cast_light", "2500*var")
    R["note"] = __doc__
    C.stats(root_c)
    C.save(C.ASSETS / "FX_kelong_shadow.blend")


main()
