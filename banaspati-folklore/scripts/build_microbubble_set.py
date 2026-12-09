"""Build Phase 3 Mechanism Asset: SET_microbubble_lab_set.blend
Conceptual microscopic gas-water interface set for SHOT_10, SHOT_11, SHOT_12.
Demonstrates two rising methane-containing microbubbles of different sizes approaching
at the water-air interface before charge accumulation and microlightning ignition (Phase 4).
Note: Microscopic scale is enlarged conceptually for 9:16 mobile clarity. Zero text/overlays.
Controls on MICRO_Root:
  - bubble_approach (0..1, default 0.55): drives spacing between Bubble_A and Bubble_B
  - ambient_glow    (0..2, default 1.0): subtle deep-water rim lighting
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy

import bp_common as C

deg = C.deg


def make_bubble_mat(name, tint=(0.45, 0.80, 1.0)):
    """Eevee-friendly thin translucent soap/gas bubble with crisp fresnel rim."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["IOR"].default_value = 1.18
    bsdf.inputs["Coat Weight"].default_value = 0.8
    bsdf.inputs["Coat Roughness"].default_value = 0.03

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.32

    # Fresnel controls alpha: transparent center, visible bright rim
    ramp_a = nt.nodes.new("ShaderNodeValToRGB")
    ramp_a.color_ramp.elements[0].position = 0.05
    ramp_a.color_ramp.elements[0].color = (0.14, 0.14, 0.14, 1.0)
    ramp_a.color_ramp.elements[1].position = 0.88
    ramp_a.color_ramp.elements[1].color = (0.92, 0.92, 0.92, 1.0)
    L.new(lw.outputs["Facing"], ramp_a.inputs["Fac"])
    L.new(ramp_a.outputs["Color"], bsdf.inputs["Alpha"])

    # Subtle cyan rim emission for readability in dark water
    ramp_e = nt.nodes.new("ShaderNodeValToRGB")
    ramp_e.color_ramp.elements[0].position = 0.35
    ramp_e.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_e.color_ramp.elements[1].position = 0.95
    ramp_e.color_ramp.elements[1].color = (tint[0] * 0.6, tint[1] * 0.7, tint[2], 1.0)
    L.new(lw.outputs["Facing"], ramp_e.inputs["Fac"])
    L.new(ramp_e.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.6

    L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    m.diffuse_color = (*tint, 0.6)
    return m


def build():
    sc = C.reset(fps=30, width=1080, height=1920)
    col = C.collection("SET_microbubble_lab_set")
    root = C.empty("MICRO_Root", col, loc=(0, 0, 0), kind="CUBE", size=0.35)

    C.prop(root, "bubble_approach", 0.55, "0=separated, 1=critical spark gap", 0.0, 1.0)
    C.prop(root, "ambient_glow", 1.0, "Deep water rim lighting multiplier", 0.2, 2.0)

    # Deep sapphire microscopic water world
    w = bpy.data.worlds.new("WORLD_MicroWater")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.0
    rmp.color_ramp.elements[0].color = (0.008, 0.018, 0.045, 1.0)
    rmp.color_ramp.elements[1].position = 0.9
    rmp.color_ramp.elements[1].color = (0.025, 0.075, 0.145, 1.0)
    nt.links.new(sep.outputs["Z"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.9
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    mat_bubble_a = make_bubble_mat("MAT_MicroBubble_A", (0.40, 0.82, 1.0))
    mat_bubble_b = make_bubble_mat("MAT_MicroBubble_B", (0.60, 0.88, 1.0))
    mat_bg_bubble = make_bubble_mat("MAT_MicroBubble_Ambient", (0.28, 0.58, 0.85))
    mat_meniscus = C.principled("MAT_WaterMeniscus", (0.12, 0.42, 0.68), rough=0.06, alpha=0.35, emit=(0.10, 0.35, 0.65), emit_strength=0.6)

    # Top water-air meniscus plane at Z = 0.0 with gentle organic curvature
    men = C.prim("plane", "ENV_WaterMeniscus", col, size=6.0, location=(0.0, 0.0, 0.0))
    C.assign(men, mat_meniscus)
    C.keep_parent(men, root)

    # Hero Microbubble Pair (different radii -> opposite charge separation in Zare PNAS 2025)
    # Center around Z = -0.48
    bub_a = C.prim("sphere", "MICRO_Bubble_A", col, segments=36, ring_count=20, radius=0.36, location=(-0.44, 0.0, -0.48))
    C.assign(bub_a, mat_bubble_a)
    C.keep_parent(bub_a, root)
    # bubble_approach=0 -> X=-0.62, bubble_approach=1 -> X=-0.40 (surface at -0.04)
    C.drive(bub_a, "location", 0, root, "bubble_approach", "-0.62 + 0.22 * var")

    bub_b = C.prim("sphere", "MICRO_Bubble_B", col, segments=32, ring_count=18, radius=0.22, location=(0.34, 0.0, -0.48))
    C.assign(bub_b, mat_bubble_b)
    C.keep_parent(bub_b, root)
    # bubble_approach=0 -> X=0.52, bubble_approach=1 -> X=0.28 (surface at +0.06 -> gap = 0.10m!)
    C.drive(bub_b, "location", 0, root, "bubble_approach", "0.52 - 0.24 * var")

    # Background swarm of smaller ambient microbubbles for scale & depth
    rng = random.Random(2025)
    swarm_root = C.empty("MICRO_AmbientBubbles", col, loc=(0, 0, -0.5), parent=root, size=0.15)
    for i in range(24):
        bx = rng.uniform(-1.6, 1.6)
        if abs(bx) < 0.45:
            bx = 0.55 + abs(bx) if i % 2 == 0 else -(0.55 + abs(bx))
        by = rng.uniform(0.65, 2.2)   # behind hero pair and clear of spark gap
        bz = rng.uniform(-1.4, -0.12)
        br = rng.uniform(0.035, 0.11)
        ab = C.prim("sphere", f"MICRO_AmbientBubble_{i:02d}", col, segments=16, ring_count=10,
                    radius=br, location=(bx, by, bz))
        C.assign(ab, mat_bg_bubble)
        C.keep_parent(ab, swarm_root)

    # Crisp rim lighting for specular bubble highlights
    l1 = bpy.data.lights.new("LIGHT_MicroRimLeft", "AREA")
    l1.energy = 110.0
    l1.size = 2.0
    l1.color = (0.55, 0.85, 1.0)
    l1_o = bpy.data.objects.new("LIGHT_MicroRimLeft", l1)
    l1_o.location = (-1.8, -0.8, 0.4)
    C.look_at(l1_o, (0.0, 0.0, -0.48))
    col.objects.link(l1_o)
    C.keep_parent(l1_o, root)
    C.drive(l1, "energy", None, root, "ambient_glow", "110.0 * var")

    l2 = bpy.data.lights.new("LIGHT_MicroRimRight", "AREA")
    l2.energy = 90.0
    l2.size = 1.8
    l2.color = (0.85, 0.92, 1.0)
    l2_o = bpy.data.objects.new("LIGHT_MicroRimRight", l2)
    l2_o.location = (1.8, 0.6, -0.2)
    C.look_at(l2_o, (0.0, 0.0, -0.48))
    col.objects.link(l2_o)
    C.keep_parent(l2_o, root)
    C.drive(l2, "energy", None, root, "ambient_glow", "90.0 * var")

    # Anchors
    C.empty("ANCHOR_WaterMeniscus", col, loc=(0.0, 0.0, 0.0), parent=root, size=0.2)
    C.empty("ANCHOR_BubblePairCenter", col, loc=(-0.05, 0.0, -0.48), parent=root, size=0.2)
    C.empty("ANCHOR_BubbleA", col, loc=(-0.44, 0.0, -0.48), parent=bub_a, size=0.15)
    C.empty("ANCHOR_BubbleB", col, loc=(0.34, 0.0, -0.48), parent=bub_b, size=0.15)
    C.empty("ANCHOR_SparkGap", col, loc=(0.01, 0.0, -0.48), parent=root, size=0.12)

    blend_path = C.ASSETS / "SET_microbubble_lab_set.blend"
    C.save_blend(blend_path)

    # Render 2 blocking previews (540x960, 16 Eevee samples)
    sc.render.resolution_x = 540
    sc.render.resolution_y = 960
    sc.eevee.taa_render_samples = 16
    sc.render.image_settings.file_format = "PNG"

    cam_d = bpy.data.cameras.new("_PREVIEW_Cam")
    cam = bpy.data.objects.new("_PREVIEW_Cam", cam_d)
    col.objects.link(cam)
    sc.camera = cam

    views = [
        ("micro_diagonal_approach.png", (-0.85, -2.05, -0.78), (-0.05, 0.0, -0.45), 65.0),
        ("micro_spark_gap_profile.png", (0.01, -1.65, -0.48), (0.01, 0.0, -0.48), 85.0),
    ]
    C.PREVIEWS.mkdir(parents=True, exist_ok=True)
    # Set bubble_approach=0.95 for tight gap preview
    root["bubble_approach"] = 0.95
    bpy.context.view_layer.update()
    for fname, loc, tgt, lens in views:
        cam.location = loc
        cam_d.lens = lens
        C.look_at(cam, tgt)
        sc.render.filepath = str(C.PREVIEWS / fname)
        bpy.ops.render.render(write_still=True)
        print("PREVIEW_RENDERED", fname)


if __name__ == "__main__":
    build()
