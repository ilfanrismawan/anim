"""Build Phase 2 Master Asset: CHR_tuyul_silhouette.blend
Friendly, kid-safe stylized folklore silhouette (~0.56 m tall) with dual solid/smoke modes.
Units: meters, Z-up, feet grounded at Z = 0.0.
Controls on TUYUL_Root:
  - smoke_mode  (0.0..1.0, default 0.0) -> 0=solid silhouette w/ moonlight rim, 1=translucent mist figure
  - walk_phase  (0.0..20.0, default 0.0) -> deterministic sneak/run cycle
  - head_tilt   (-0.6..0.6, default 0.0) -> curious/sneaky head tilt (rad)
  - coin_carry  (0.0..1.0, default 1.0) -> scales glowing carried coin in hands
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import tf_common as C

deg = C.deg


def make_tuyul_mat(root):
    m = bpy.data.materials.new("MAT_Tuyul_Dual")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.055, 0.085, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.45

    # Fresnel rim for readable silhouette in dark scenes + translucent smoke mode
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.02, 0.04, 0.07, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.35, 0.72, 0.95, 1.0)
    L.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])

    # Emission strength: 0.35 in solid mode -> 1.35 in smoke mode
    smoke_val = nt.nodes.new("ShaderNodeValue")
    smoke_val.name = "SmokeFactor"
    fc = smoke_val.outputs[0].driver_add("default_value")
    d = fc.driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "sm"
    v.type = "SINGLE_PROP"
    v.targets[0].id = root
    v.targets[0].data_path = '["smoke_mode"]'
    d.expression = "sm"

    emit_mix = nt.nodes.new("ShaderNodeMapRange")
    emit_mix.inputs["From Min"].default_value = 0.0
    emit_mix.inputs["From Max"].default_value = 1.0
    emit_mix.inputs["To Min"].default_value = 0.35
    emit_mix.inputs["To Max"].default_value = 1.35
    L.new(smoke_val.outputs[0], emit_mix.inputs["Value"])
    L.new(emit_mix.outputs["Result"], bsdf.inputs["Emission Strength"])

    # Alpha: 1.0 in solid mode -> 0.42 in smoke mode (modulated softly at edges)
    alpha_mix = nt.nodes.new("ShaderNodeMapRange")
    alpha_mix.inputs["From Min"].default_value = 0.0
    alpha_mix.inputs["From Max"].default_value = 1.0
    alpha_mix.inputs["To Min"].default_value = 1.0
    alpha_mix.inputs["To Max"].default_value = 0.42
    L.new(smoke_val.outputs[0], alpha_mix.inputs["Value"])
    L.new(alpha_mix.outputs["Result"], bsdf.inputs["Alpha"])

    L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.diffuse_color = (0.08, 0.12, 0.18, 1.0)
    return m


def build():
    C.reset(fps=60)
    coll = C.collection("CHR_tuyul_silhouette")
    root = C.empty("TUYUL_Root", coll, (0, 0, 0), kind="ARROWS", size=0.3)
    C.prop(root, "smoke_mode", 0.0, "0=solid silhouette, 1=translucent smoke metaphor", 0.0, 1.0)
    C.prop(root, "walk_phase", 0.0, "Sneak/run cycle phase in radians", 0.0, 200.0)
    C.prop(root, "head_tilt", 0.0, "Head tilt angle in radians", -0.6, 0.6)
    C.prop(root, "coin_carry", 1.0, "1=show glowing coin in hands, 0=hide", 0.0, 1.0)

    mat_body = make_tuyul_mat(root)
    mat_shorts = C.principled("MAT_Tuyul_Shorts", (0.86, 0.87, 0.90), rough=0.75)
    mat_eye_glow = C.principled("MAT_Tuyul_Eyes", (0.88, 0.95, 1.0), rough=0.2,
                                emit=(0.75, 0.92, 1.0), emit_strength=1.4)
    mat_coin = C.principled("MAT_Tuyul_Coin", (0.94, 0.86, 0.52), rough=0.22, metal=0.9,
                            emit=(1.0, 0.85, 0.35), emit_strength=1.2)

    # Pelvis & torso (~0.56 m total height)
    pelvis = C.empty("TUYUL_Pelvis", coll, (0, 0, 0.21), parent=root, size=0.12)
    C.drive(pelvis, "location", 2, root, "walk_phase", "0.21 + 0.018 * abs(sin(var))")
    C.drive(pelvis, "rotation_euler", 2, root, "walk_phase", "0.08 * sin(var)")

    torso = C.prim("sphere", "TUYUL_Torso", coll, parent=pelvis, segments=28, ring_count=16,
                   radius=1.0, location=(0, 0, 0.29))
    torso.scale = (0.095, 0.078, 0.115)
    C.assign(torso, mat_body)

    shorts = C.prim("cyl", "TUYUL_Shorts", coll, parent=pelvis, vertices=24,
                    radius=0.102, depth=0.11, location=(0, 0, 0.215))
    C.bevel(shorts, 0.015, 2)
    C.assign(shorts, mat_shorts)

    # Big cute bald head (distinctive stylized proportion)
    head_piv = C.empty("ANCHOR_Head", coll, (0, 0, 0.39), parent=pelvis, size=0.12)
    C.drive(head_piv, "rotation_euler", 1, root, "head_tilt", "var")

    head = C.prim("sphere", "TUYUL_Head", coll, parent=head_piv, segments=32, ring_count=18,
                  radius=0.125, location=(0, -0.01, 0.49))
    head.scale = (1.02, 0.98, 1.05)
    C.assign(head, mat_body)

    for side, sx in (("L", 1), ("R", -1)):
        ear = C.prim("sphere", f"TUYUL_Ear_{side}", coll, parent=head_piv, segments=16, ring_count=10,
                     radius=0.032, location=(sx * 0.122, 0.0, 0.485))
        ear.scale = (0.55, 0.85, 1.15)
        C.assign(ear, mat_body)
        # Friendly expressive soft glowing eyes protruding cleanly on front face (never scary/gore)
        eye = C.prim("sphere", f"TUYUL_Eye_{side}", coll, parent=head_piv, segments=16, ring_count=10,
                     radius=0.022, location=(sx * 0.044, -0.123, 0.495))
        eye.scale = (1.0, 0.65, 1.15)
        C.assign(eye, mat_eye_glow)

    # Limbs with deterministic sneak-walk cycle
    for side, sx, phase_off in (("L", 1, "0.0"), ("R", -1, "3.14159")):
        hip = C.empty(f"TUYUL_Hip_{side}", coll, (sx * 0.055, 0, 0.19), parent=pelvis, size=0.08)
        C.drive(hip, "rotation_euler", 0, root, "walk_phase", f"0.55 * sin(var + {phase_off})")
        leg = C.ellipsoid_between(f"TUYUL_Leg_{side}", coll,
                                  (sx * 0.055, 0, 0.18), (sx * 0.055, 0, 0.03),
                                  0.028, mat=mat_body, parent=hip)
        foot = C.prim("sphere", f"TUYUL_Foot_{side}", coll, parent=hip, segments=16, ring_count=10,
                      radius=0.028, location=(sx * 0.055, -0.025, 0.02))
        foot.scale = (0.9, 1.45, 0.65)
        C.assign(foot, mat_body)

        sh = C.empty(f"TUYUL_Shoulder_{side}", coll, (sx * 0.105, 0, 0.34), parent=pelvis, size=0.08)
        C.drive(sh, "rotation_euler", 0, root, "walk_phase", f"-0.35 * sin(var + {phase_off}) + 0.45")
        C.ellipsoid_between(f"TUYUL_Arm_{side}", coll,
                            (sx * 0.105, 0, 0.34), (sx * 0.065, -0.11, 0.25),
                            0.023, mat=mat_body, parent=sh)

    hands_anchor = C.empty("ANCHOR_Hands", coll, (0, -0.12, 0.25), parent=pelvis, size=0.1)
    carried_coin = C.prim("cyl", "TUYUL_CarriedCoin", coll, parent=hands_anchor, vertices=28,
                          radius=0.055, depth=0.012, location=(0, -0.13, 0.25),
                          rotation=(deg(75), 0, 0))
    C.bevel(carried_coin, 0.003, 2)
    C.assign(carried_coin, mat_coin)
    for ax in (0, 1, 2):
        C.drive(carried_coin, "scale", ax, root, "coin_carry", "max(0.001, var)")

    C.empty("ANCHOR_Feet", coll, (0, 0, 0), parent=root, size=0.15)
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    C.stats(coll)
    C.save_blend(C.ASSETS / "CHR_tuyul_silhouette.blend")


if __name__ == "__main__":
    build()
