"""Build Phase 4 Behavior & FX Asset: FX_banaspati_behavior.blend
Deterministic, keyframe-driven 3D FX components (Blender 5.2.3 LTS, Eevee):
  1. FX_cool_flame_orb     (layered blue-violet cool flame orb + point light)
  2. FX_methane_bubbles    (rising schematic gas bubbles from decaying leaves)
  3. FX_cold_gas_wisp      (unignited cold methane mist drifting into night air)
  4. FX_surface_charges    (schematic cyan vs amber charge shells on Bubble_A / Bubble_B, no +/- text)
  5. FX_microlightning_arc (3D jagged microlightning spark + ignition glow at spark gap)
  6. FX_fireflies_ambient  (warm yellow-green fireflies for SHOT_17-18 natural light contrast)

All animations are driven by normalized properties on FX_Root (safe for 30fps authoring -> 60fps render).
Zero 2D overlays/labels/text. Renders 3 before/during/after Eevee previews into previews/assets/.
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector

import bp_common as C

deg = C.deg


def make_orb_shell_mat(name, col_inner, col_outer, base_alpha=0.55, emit_mult=4.0, fresnel_invert=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*col_inner, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.2
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.65
    L.new(tc.outputs["Object"], nz.inputs["Vector"])

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.50

    # Soft wispy alpha modulated by noise & squared facing so outer sphere edge fades cleanly to 0
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[0].default_value = 1.0
    L.new(lw.outputs["Facing"], sub.inputs[1])

    fade_raw = sub.outputs[0] if fresnel_invert else lw.outputs["Facing"]
    pwr = nt.nodes.new("ShaderNodeMath")
    pwr.operation = "POWER"
    pwr.use_clamp = True
    pwr.inputs[1].default_value = 2.6 if fresnel_invert else 1.5
    L.new(fade_raw, pwr.inputs[0])

    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"
    L.new(pwr.outputs[0], mul_a.inputs[0])
    L.new(nz.outputs["Fac"], mul_a.inputs[1])

    val_alpha = nt.nodes.new("ShaderNodeValue")
    val_alpha.name = "AlphaCtrl"
    val_alpha.outputs[0].default_value = base_alpha

    mul_a2 = nt.nodes.new("ShaderNodeMath")
    mul_a2.operation = "MULTIPLY"
    L.new(mul_a.outputs[0], mul_a2.inputs[0])
    L.new(val_alpha.outputs[0], mul_a2.inputs[1])
    L.new(mul_a2.outputs[0], bsdf.inputs["Alpha"])

    # Color ramp from inner violet-white to outer cool blue
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.2
    rmp.color_ramp.elements[0].color = (*col_outer, 1.0)
    rmp.color_ramp.elements[1].position = 0.85
    rmp.color_ramp.elements[1].color = (*col_inner, 1.0)
    L.new(lw.outputs["Facing"], rmp.inputs["Fac"])
    L.new(rmp.outputs["Color"], bsdf.inputs["Emission Color"])

    val_emit = nt.nodes.new("ShaderNodeValue")
    val_emit.name = "EmitCtrl"
    val_emit.outputs[0].default_value = emit_mult
    L.new(val_emit.outputs[0], bsdf.inputs["Emission Strength"])

    L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


def make_charge_mat(name, color_rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.2
    bsdf.inputs["Emission Color"].default_value = (*color_rgb, 1.0)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.15
    rmp.color_ramp.elements[0].color = (0.04, 0.04, 0.04, 1.0)
    rmp.color_ramp.elements[1].position = 0.90
    rmp.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)
    L.new(lw.outputs["Facing"], rmp.inputs["Fac"])

    val_c = nt.nodes.new("ShaderNodeValue")
    val_c.name = "ChargeAlpha"
    val_c.outputs[0].default_value = 1.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L.new(rmp.outputs["Color"], mul.inputs[0])
    L.new(val_c.outputs[0], mul.inputs[1])
    L.new(mul.outputs[0], bsdf.inputs["Alpha"])

    val_e = nt.nodes.new("ShaderNodeValue")
    val_e.name = "ChargeEmit"
    val_e.outputs[0].default_value = 5.5
    L.new(val_e.outputs[0], bsdf.inputs["Emission Strength"])
    L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


def build():
    sc = C.reset(fps=30, width=1080, height=1920)
    col = C.collection("FX_banaspati_behavior")
    root = C.empty("FX_Root", col, loc=(0, 0, 0), kind="CUBE", size=0.3)

    # Normalized animation controls on FX_Root
    C.prop(root, "orb_intensity", 1.0, "Cool-flame orb intensity 0..2", 0.0, 2.0)
    C.prop(root, "orb_phase", 0.0, "Cool-flame hover/flicker phase", 0.0, 20.0)
    C.prop(root, "gas_rise_phase", 0.35, "Rising methane bubbles progress 0..1", 0.0, 2.0)
    C.prop(root, "cold_gas_opacity", 0.75, "Unlit cold methane wisp opacity 0..1", 0.0, 1.0)
    C.prop(root, "cold_gas_phase", 0.0, "Cold gas drift phase", 0.0, 10.0)
    C.prop(root, "charge_intensity", 1.0, "Schematic surface charge shell intensity 0..1", 0.0, 1.0)
    C.prop(root, "charge_approach", 0.95, "Matches MICRO_Root.bubble_approach 0..1", 0.0, 1.0)
    C.prop(root, "spark_flash", 1.0, "Microlightning arc visibility/flash 0..1", 0.0, 1.0)
    C.prop(root, "ignition_glow", 0.85, "Blue-violet ignition bloom 0..1", 0.0, 1.0)
    C.prop(root, "firefly_intensity", 1.0, "Ambient fireflies brightness 0..1", 0.0, 1.0)
    C.prop(root, "firefly_phase", 0.0, "Ambient fireflies flight phase", 0.0, 20.0)

    # 1. FX_cool_flame_orb
    c_orb = C.collection("FX_cool_flame_orb", col)
    orb_root = C.empty("ORB_Root", c_orb, loc=(0, 0, 0), parent=root, size=0.22)
    mat_core = make_orb_shell_mat("MAT_CoolFlameCore", (0.75, 0.90, 1.0), (0.35, 0.58, 1.0), base_alpha=0.92, emit_mult=12.0)
    mat_mid = make_orb_shell_mat("MAT_CoolFlameWisp", (0.35, 0.72, 1.0), (0.30, 0.25, 0.95), base_alpha=0.58, emit_mult=6.5)
    mat_halo = make_orb_shell_mat("MAT_CoolFlameHalo", (0.20, 0.50, 1.0), (0.18, 0.20, 0.85), base_alpha=0.26, emit_mult=3.2)

    tex_flame = bpy.data.textures.new("TEX_FlameWisp", "CLOUDS")
    tex_flame.noise_scale = 0.35

    core = C.prim("sphere", "ORB_Core", c_orb, segments=28, ring_count=14, radius=0.075, location=(0, 0, 0))
    core.visible_shadow = False
    C.assign(core, mat_core)
    C.keep_parent(core, orb_root)

    mid = C.prim("sphere", "ORB_FlameWisp", c_orb, segments=32, ring_count=16, radius=0.145, location=(0, 0, 0.02))
    mid.visible_shadow = False
    mid.scale = (1.0, 1.0, 1.28)
    dm = mid.modifiers.new("FlameWarp", "DISPLACE")
    dm.texture = tex_flame
    dm.strength = 0.035
    C.assign(mid, mat_mid)
    C.keep_parent(mid, orb_root)

    halo = C.prim("sphere", "ORB_AuraHalo", c_orb, segments=28, ring_count=14, radius=0.26, location=(0, 0, 0.03))
    halo.visible_shadow = False
    halo.scale = (1.0, 1.0, 1.18)
    C.assign(halo, mat_halo)
    C.keep_parent(halo, orb_root)

    l_orb_d = bpy.data.lights.new("LIGHT_CoolFlameOrb", "POINT")
    l_orb_d.energy = 28.0
    l_orb_d.color = (0.32, 0.65, 1.0)
    l_orb_d.shadow_soft_size = 0.16
    l_orb = bpy.data.objects.new("LIGHT_CoolFlameOrb", l_orb_d)
    l_orb.location = (0, 0, 0)
    c_orb.objects.link(l_orb)
    C.keep_parent(l_orb, orb_root)

    C.drive(l_orb_d, "energy", None, root, "orb_intensity", "28.0 * var")
    for mat_o, base_e, base_a in ((mat_core, 12.0, 0.92), (mat_mid, 6.5, 0.58), (mat_halo, 3.2, 0.26)):
        C.drive(mat_o.node_tree.nodes["EmitCtrl"].outputs[0], "default_value", None, root, "orb_intensity", f"{base_e} * var")
        C.drive(mat_o.node_tree.nodes["AlphaCtrl"].outputs[0], "default_value", None, root, "orb_intensity", f"{base_a} * min(1.0, var)")
    C.drive(mid, "scale", 2, root, "orb_phase", "1.28 + 0.10 * sin(var * 3.1)")
    C.drive(mid, "rotation_euler", 2, root, "orb_phase", "var * 0.45")

    # 2. FX_methane_bubbles (translucent Fresnel rim bubbles)
    c_bub = C.collection("FX_methane_bubbles", col)
    bub_root = C.empty("BUB_Rising_Root", c_bub, loc=(0, 0, 0), parent=root, size=0.15)
    mat_gas_bub = make_charge_mat("MAT_MethaneBubble", (0.55, 0.88, 0.98))
    mat_gas_bub.node_tree.nodes["ChargeEmit"].outputs[0].default_value = 1.6
    mat_gas_bub.node_tree.nodes["ChargeAlpha"].outputs[0].default_value = 0.72
    rng = random.Random(314)
    for i in range(10):
        bx = rng.uniform(-0.14, 0.14)
        by = rng.uniform(-0.14, 0.14)
        br = rng.uniform(0.016, 0.036)
        offset = i * 0.10
        bb = C.prim("sphere", f"FX_GasBubble_{i:02d}", c_bub, segments=22, ring_count=12, radius=br, location=(bx, by, 0.0))
        bb.visible_shadow = False
        C.assign(bb, mat_gas_bub)
        C.keep_parent(bb, bub_root)
        C.drive(bb, "location", 2, root, "gas_rise_phase", f"((var + {offset:.2f}) % 1.0) * 1.20")
        C.drive(bb, "location", 0, root, "gas_rise_phase", f"{bx:.3f} + 0.025 * sin((var * 6.28) + {i})")

    # 3. FX_cold_gas_wisp
    c_cold = C.collection("FX_cold_gas_wisp", col)
    cold_root = C.empty("COLDGAS_Root", c_cold, loc=(0, 0, 0), parent=root, size=0.15)
    mat_cold = make_orb_shell_mat("MAT_ColdGasWisp", (0.55, 0.65, 0.72), (0.35, 0.44, 0.52), base_alpha=0.35, emit_mult=0.25)
    for i in range(4):
        cg = C.prim("sphere", f"FX_ColdGasPuff_{i:02d}", c_cold, segments=22, ring_count=12,
                    radius=0.10 + 0.03 * i, location=(0.06 * math.sin(i * 1.6), 0.04 * math.cos(i), 0.08 + i * 0.14))
        cg.visible_shadow = False
        cg.scale = (1.1, 0.9, 1.35)
        dmc = cg.modifiers.new("WispWarp", "DISPLACE")
        dmc.texture = tex_flame
        dmc.strength = 0.04
        C.assign(cg, mat_cold)
        C.keep_parent(cg, cold_root)
        C.drive(cg, "location", 0, root, "cold_gas_phase", f"{0.06 * math.sin(i * 1.6):.3f} + 0.06 * sin(var + {i})")
    C.drive(mat_cold.node_tree.nodes["AlphaCtrl"].outputs[0], "default_value", None, root, "cold_gas_opacity", "0.38 * var")

    # 4. FX_surface_charges (cyan vs amber shells matching MICRO_Bubble_A & MICRO_Bubble_B in SET_microbubble_lab_set)
    c_chg = C.collection("FX_surface_charges", col)
    chg_root = C.empty("CHARGE_Root", c_chg, loc=(0, 0, 0), parent=root, size=0.18)
    mat_chg_a = make_charge_mat("MAT_ChargeCyan", (0.15, 0.80, 1.0))
    mat_chg_b = make_charge_mat("MAT_ChargeAmber", (1.0, 0.56, 0.12))

    sh_a = C.prim("sphere", "FX_ChargeShell_A", c_chg, segments=48, ring_count=24, radius=0.382, location=(-0.44, 0.0, -0.48))
    sh_a.visible_shadow = False
    C.assign(sh_a, mat_chg_a)
    C.keep_parent(sh_a, chg_root)
    C.drive(sh_a, "location", 0, root, "charge_approach", "-0.62 + 0.22 * var")

    sh_b = C.prim("sphere", "FX_ChargeShell_B", c_chg, segments=44, ring_count=22, radius=0.242, location=(0.34, 0.0, -0.48))
    sh_b.visible_shadow = False
    C.assign(sh_b, mat_chg_b)
    C.keep_parent(sh_b, chg_root)
    C.drive(sh_b, "location", 0, root, "charge_approach", "0.52 - 0.24 * var")

    for mc in (mat_chg_a, mat_chg_b):
        C.drive(mc.node_tree.nodes["ChargeAlpha"].outputs[0], "default_value", None, root, "charge_intensity", "var")
        C.drive(mc.node_tree.nodes["ChargeEmit"].outputs[0], "default_value", None, root, "charge_intensity", "5.5 * var")

    # 5. FX_microlightning_arc
    c_spk = C.collection("FX_microlightning_arc", col)
    spk_root = C.empty("SPARK_Root", c_spk, loc=(0.01, 0.0, -0.48), parent=root, size=0.12)
    mat_spark = C.principled("MAT_MicroLightning", (0.90, 0.96, 1.0), rough=0.1, emit=(0.75, 0.92, 1.0), emit_strength=42.0)
    mat_ign = make_orb_shell_mat("MAT_IgnitionBloom", (0.20, 0.55, 1.0), (0.16, 0.28, 0.95), base_alpha=0.55, emit_mult=6.5)

    cu = bpy.data.curves.new("FX_MicrolightningCurve", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0042
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    arc_pts = [
        (-0.068, 0.0, 0.004),
        (-0.048, 0.005, 0.015),
        (-0.028, 0.008, 0.022),
        (-0.012, -0.003, -0.004),
        (0.002, -0.006, -0.015),
        (0.020, 0.004, 0.012),
        (0.038, 0.006, 0.018),
        (0.058, 0.0, -0.002),
    ]
    sp = cu.splines.new("POLY")
    sp.points.add(len(arc_pts) - 1)
    for k, pt in enumerate(arc_pts):
        sp.points[k].co = (*pt, 1.0)
    # Fine secondary branch
    fork_pts = [(-0.005, -0.006, -0.014), (0.012, -0.014, -0.036), (0.030, -0.010, -0.044)]
    sp2 = cu.splines.new("POLY")
    sp2.points.add(len(fork_pts) - 1)
    for k, pt in enumerate(fork_pts):
        sp2.points[k].co = (*pt, 0.6)

    arc_obj = bpy.data.objects.new("FX_MicrolightningArc", cu)
    arc_obj.location = (0.01, 0.0, -0.48)
    c_spk.objects.link(arc_obj)
    C.assign(arc_obj, mat_spark)
    C.keep_parent(arc_obj, spk_root)
    C.drive(arc_obj, "hide_render", None, root, "spark_flash", "var < 0.05")
    C.drive(arc_obj, "hide_viewport", None, root, "spark_flash", "var < 0.05")
    C.drive(mat_spark.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "spark_flash", "36.0 * var")

    l_spk_d = bpy.data.lights.new("LIGHT_MicroSpark", "POINT")
    l_spk_d.energy = 18.0
    l_spk_d.color = (0.72, 0.88, 1.0)
    l_spk_d.shadow_soft_size = 0.04
    l_spk = bpy.data.objects.new("LIGHT_MicroSpark", l_spk_d)
    l_spk.location = (0.01, -0.05, -0.48)
    c_spk.objects.link(l_spk)
    C.keep_parent(l_spk, spk_root)
    C.drive(l_spk_d, "energy", None, root, "spark_flash", "18.0 * var")

    ign_orb = C.prim("sphere", "FX_IgnitionBloom", c_spk, segments=28, ring_count=14, radius=0.14, location=(0.01, 0.05, -0.44))
    ign_orb.visible_shadow = False
    C.assign(ign_orb, mat_ign)
    C.keep_parent(ign_orb, spk_root)
    C.drive(ign_orb, "scale", 0, root, "ignition_glow", "0.2 + 1.2 * var")
    C.drive(ign_orb, "scale", 1, root, "ignition_glow", "0.2 + 1.2 * var")
    C.drive(ign_orb, "scale", 2, root, "ignition_glow", "0.2 + 1.5 * var")
    C.drive(mat_ign.node_tree.nodes["AlphaCtrl"].outputs[0], "default_value", None, root, "ignition_glow", "0.55 * var")
    C.drive(mat_ign.node_tree.nodes["EmitCtrl"].outputs[0], "default_value", None, root, "ignition_glow", "6.5 * var")

    # 6. FX_fireflies_ambient
    c_ff = C.collection("FX_fireflies_ambient", col)
    ff_root = C.empty("FIREFLY_Root", c_ff, loc=(0, 0, 0), parent=root, size=0.15)
    mat_ff = C.principled("MAT_FireflyWarm", (0.85, 1.0, 0.35), rough=0.2, emit=(0.82, 1.0, 0.28), emit_strength=14.0)
    C.drive(mat_ff.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "firefly_intensity", "14.0 * var")
    for i in range(7):
        fx0 = rng.uniform(-0.85, 0.85)
        fy0 = rng.uniform(-0.65, 0.65)
        fz0 = rng.uniform(-0.25, 0.45)
        ff = C.prim("sphere", f"FX_Firefly_{i:02d}", c_ff, segments=12, ring_count=8, radius=0.018, location=(fx0, fy0, fz0))
        C.assign(ff, mat_ff)
        C.keep_parent(ff, ff_root)
        C.drive(ff, "location", 0, root, "firefly_phase", f"{fx0:.3f} + 0.28 * sin(var * 1.4 + {i * 1.1})")
        C.drive(ff, "location", 2, root, "firefly_phase", f"{fz0:.3f} + 0.14 * cos(var * 1.9 + {i * 0.9})")

    blend_path = C.ASSETS / "FX_banaspati_behavior.blend"
    C.save_blend(blend_path)

    # Render 3 before/during/after Eevee previews (540x960, 16 samples)
    w = bpy.data.worlds.new("WORLD_FXPreview")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.022, 0.045, 1.0)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7

    sc.render.resolution_x = 540
    sc.render.resolution_y = 960
    sc.eevee.taa_render_samples = 16
    sc.render.image_settings.file_format = "PNG"

    cam_d = bpy.data.cameras.new("_PREVIEW_Cam")
    cam = bpy.data.objects.new("_PREVIEW_Cam", cam_d)
    col.objects.link(cam)
    sc.camera = cam

    C.PREVIEWS.mkdir(parents=True, exist_ok=True)

    # Preview A: Cool flame orb + fireflies
    c_chg.hide_render = True
    c_spk.hide_render = True
    c_bub.hide_render = True
    c_cold.hide_render = True
    orb_root.location = (0.0, 0.0, 0.25)
    ff_root.location = (0.35, 0.15, 0.10)
    cam.location = (0.0, -1.65, 0.25)
    cam_d.lens = 50.0
    C.look_at(cam, (0.05, 0.0, 0.22))
    sc.render.filepath = str(C.PREVIEWS / "fx_cool_flame_orb.png")
    bpy.ops.render.render(write_still=True)

    # Preview B: Surface charges (before spark)
    c_orb.hide_render = True
    c_ff.hide_render = True
    c_chg.hide_render = False
    c_spk.hide_render = False
    root["spark_flash"] = 0.0
    root["ignition_glow"] = 0.0
    bpy.context.view_layer.update()
    cam.location = (-0.55, -1.85, -0.45)
    cam_d.lens = 65.0
    C.look_at(cam, (-0.04, 0.0, -0.48))
    sc.render.filepath = str(C.PREVIEWS / "fx_charges_before_spark.png")
    bpy.ops.render.render(write_still=True)

    # Preview C: Microlightning spark + ignition glow (during/after spark)
    root["spark_flash"] = 1.0
    root["ignition_glow"] = 0.9
    bpy.context.view_layer.update()
    cam.location = (0.01, -1.25, -0.46)
    cam_d.lens = 85.0
    C.look_at(cam, (0.01, 0.0, -0.46))
    sc.render.filepath = str(C.PREVIEWS / "fx_microlightning_ignition.png")
    bpy.ops.render.render(write_still=True)
    print("FX_PREVIEWS_DONE")


if __name__ == "__main__":
    build()
