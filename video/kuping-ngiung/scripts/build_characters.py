"""Build detailed Clay/Stylized character library for kuping-ngiung (Blender 5.2+ Eevee, 60 fps).

Upgrades:
- Multi-layer procedural Clay shader: AO crevice darkening + Noise/Voronoi fingerprint bump + roughness variation
- Stylized detailing: inner ear concha, subtle cheek blush, shirt pocket & sleeve cuffs, hair side-tufts
"""
import math
import pathlib
import bpy

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
ASSETS_DIR = ROOT / "assets"
QA_DIR = ROOT / "qa"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_clay_mat(name, base_color, roughness=0.66, sss_weight=0.08, bump_strength=0.035):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss_weight
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.015

    # AO crevice darkening
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.12
    ao.inputs["Color"].default_value = (*base_color, 1.0)

    dark_col = tuple(max(0.0, c * 0.58) for c in base_color)
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.inputs["A"].default_value = (*dark_col, 1.0)
    mix_ao.inputs["B"].default_value = (*base_color, 1.0)
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])
    if name == "Clay_Skin":
        # Procedural flat painted cheek blush in Head local/Object coords (zero 3D bump)
        tc_bl = nt.nodes.new("ShaderNodeTexCoord")
        bl_mask = None
        for cx in (0.112, -0.112):
            vmath = nt.nodes.new("ShaderNodeVectorMath")
            vmath.operation = "DISTANCE"
            vmath.inputs[1].default_value = (cx, -0.155, 0.165)
            nt.links.new(tc_bl.outputs["Object"], vmath.inputs[0])

            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.clamp = True
            mr.inputs["From Min"].default_value = 0.015
            mr.inputs["From Max"].default_value = 0.055
            mr.inputs["To Min"].default_value = 0.45
            mr.inputs["To Max"].default_value = 0.0
            nt.links.new(vmath.outputs["Value"], mr.inputs["Value"])

            if bl_mask is None:
                bl_mask = mr.outputs["Result"]
            else:
                add_m = nt.nodes.new("ShaderNodeMath")
                add_m.operation = "MAXIMUM"
                nt.links.new(bl_mask, add_m.inputs[0])
                nt.links.new(mr.outputs["Result"], add_m.inputs[1])
                bl_mask = add_m.outputs["Value"]

        mix_bl = nt.nodes.new("ShaderNodeMix")
        mix_bl.data_type = "RGBA"
        mix_bl.inputs["B"].default_value = (0.90, 0.42, 0.40, 1.0)
        nt.links.new(mix_ao.outputs["Result"], mix_bl.inputs["A"])
        nt.links.new(bl_mask, mix_bl.inputs["Factor"])
        nt.links.new(mix_bl.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Procedural fingerprint / clay micro-bump + roughness variation
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 52.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 90.0

    mix_b = nt.nodes.new("ShaderNodeMix")
    mix_b.data_type = "FLOAT"
    mix_b.inputs["Factor"].default_value = 0.35

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.004

    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["To Min"].default_value = max(0.35, roughness - 0.08)
    map_r.inputs["To Max"].default_value = min(0.95, roughness + 0.08)

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix_b.inputs["A"])
    nt.links.new(vor.outputs["Distance"], mix_b.inputs["B"])
    nt.links.new(mix_b.outputs["Result"], bump.inputs["Height"])
    nt.links.new(noise.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_glossy_mat(name, base_color, roughness=0.05):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add_subsurf(obj, levels=2):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    for p in obj.data.polygons:
        p.use_smooth = True


def add_sphere(name, loc, scale, mat, parent, col, subsurf=2):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    if subsurf > 0:
        add_subsurf(obj, subsurf)
    obj.parent = parent
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_capsule(name, loc, rot, radius, depth, mat, parent, col):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = radius * 0.35
    bev.segments = 3
    add_subsurf(obj, 1)
    obj.parent = parent
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def build_character(name="CHR_Gufron"):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)

    root = bpy.data.objects.new(f"{name}_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.25
    col.objects.link(root)

    m_skin = make_clay_mat("Clay_Skin", (0.85, 0.62, 0.48), roughness=0.65, sss_weight=0.14)
    m_ear_in = make_clay_mat("Clay_EarInner", (0.72, 0.45, 0.36), roughness=0.70, sss_weight=0.10)
    m_blush = make_clay_mat("Clay_Blush", (0.88, 0.50, 0.46), roughness=0.72, sss_weight=0.12)
    m_shirt = make_clay_mat("Clay_Shirt", (0.16, 0.24, 0.38), roughness=0.74, sss_weight=0.02)
    m_pocket = make_clay_mat("Clay_Pocket", (0.12, 0.19, 0.31), roughness=0.76, sss_weight=0.02)
    m_collar = make_clay_mat("Clay_Collar", (0.88, 0.86, 0.80), roughness=0.70, sss_weight=0.02)
    m_pants = make_clay_mat("Clay_Pants", (0.12, 0.13, 0.16), roughness=0.76, sss_weight=0.0)
    m_hair = make_clay_mat("Clay_Hair", (0.07, 0.06, 0.06), roughness=0.60, sss_weight=0.0)
    m_eye = make_glossy_mat("Clay_Eye", (0.02, 0.02, 0.02), roughness=0.04)
    m_mouth = make_clay_mat("Clay_Mouth", (0.38, 0.12, 0.13), roughness=0.52, sss_weight=0.06)

    # Torso, Hips, Collar (clean chest without protruding pocket bump)
    add_sphere("Hips", (0, 0, 0.72), (0.17, 0.13, 0.14), m_pants, root, col)
    add_sphere("Torso", (0, 0, 0.96), (0.19, 0.14, 0.23), m_shirt, root, col)
    add_capsule("Collar", (0, -0.01, 1.17), (math.radians(8), 0, 0), 0.11, 0.05, m_collar, root, col)

    # Legs + Shoes
    for side, sx in [("L", 0.085), ("R", -0.085)]:
        add_capsule(f"Leg_{side}", (sx, 0, 0.42), (0, 0, 0), 0.075, 0.56, m_pants, root, col)
        add_sphere(f"Shoe_{side}", (sx, -0.04, 0.08), (0.078, 0.12, 0.065), m_hair, root, col)

    # Head Pivot
    head_piv = bpy.data.objects.new(f"{name}_HeadPivot", None)
    head_piv.location = (0, 0, 1.22)
    head_piv.parent = root
    col.objects.link(head_piv)

    add_capsule("Neck", (0, 0, 0.02), (0, 0, 0), 0.065, 0.08, m_skin, head_piv, col)
    add_sphere("Head", (0, 0, 0.21), (0.21, 0.19, 0.22), m_skin, head_piv, col)
    add_sphere("Nose", (0, -0.195, 0.19), (0.036, 0.038, 0.032), m_skin, head_piv, col)

    # Detailed Ears (outer + inner concha)
    for side, sx, sgn in [("L", 0.205, 1), ("R", -0.205, -1)]:
        add_sphere(f"Ear_{side}", (sx, 0.01, 0.20), (0.042, 0.055, 0.065), m_skin, head_piv, col)
        add_sphere(f"EarInner_{side}", (sx + 0.014 * sgn, 0.005, 0.20), (0.024, 0.034, 0.040), m_ear_in, head_piv, col, subsurf=1)

    # Glossy bead eyes + sleek flush eyebrows (no cheek bumps, no protruding brow logs)
    for side, sx in [("L", 0.072), ("R", -0.072)]:
        add_sphere(f"Eye_{side}", (sx, -0.174, 0.23), (0.025, 0.018, 0.028), m_eye, head_piv, col, subsurf=1)
        br = add_capsule(f"Brow_{side}", (sx, -0.170, 0.282), (0, math.radians(90), 0), 0.0085, 0.048, m_hair, head_piv, col)
        br.scale = (0.85, 0.45, 1.0)

    # Mouth flush-embedded into lower face contour
    add_sphere("Mouth", (0, -0.167, 0.125), (0.034, 0.011, 0.014), m_mouth, head_piv, col, subsurf=1)

    # Hair cap + tuft + sideburns
    add_sphere("Hair_Cap", (0, 0.025, 0.265), (0.215, 0.20, 0.19), m_hair, head_piv, col)
    add_sphere("Hair_Tuft", (-0.04, -0.13, 0.38), (0.09, 0.08, 0.06), m_hair, head_piv, col)
    for side, sx in [("L", 0.185), ("R", -0.185)]:
        add_sphere(f"Hair_Sideburn_{side}", (sx, -0.04, 0.25), (0.030, 0.040, 0.055), m_hair, head_piv, col, subsurf=1)

    # Connected Arms with sleeve cuffs
    for side, sx in [("L", 0.21), ("R", -0.21)]:
        sh_piv = bpy.data.objects.new(f"{name}_Shoulder_{side}", None)
        sh_piv.location = (sx, 0, 1.11)
        sh_piv.parent = root
        col.objects.link(sh_piv)
        add_sphere(f"ShoulderCap_{side}", (0, 0, 0), (0.068, 0.068, 0.068), m_shirt, sh_piv, col)
        add_capsule(f"UpperArm_{side}", (sx * 0.06, 0, -0.11), (0, 0, 0), 0.060, 0.22, m_shirt, sh_piv, col)
        add_capsule(f"SleeveCuff_{side}", (sx * 0.06, 0, -0.205), (0, 0, 0), 0.064, 0.026, m_collar, sh_piv, col)

        el_piv = bpy.data.objects.new(f"{name}_Elbow_{side}", None)
        el_piv.location = (sx * 0.06, 0, -0.22)
        el_piv.parent = sh_piv
        col.objects.link(el_piv)
        add_sphere(f"ElbowCap_{side}", (0, 0, 0), (0.056, 0.056, 0.056), m_skin, el_piv, col)
        add_capsule(f"Forearm_{side}", (0, 0, -0.10), (0, 0, 0), 0.050, 0.20, m_skin, el_piv, col)
        add_sphere(f"Hand_{side}", (0, 0, -0.22), (0.058, 0.052, 0.062), m_skin, el_piv, col)

    return root


def main():
    clear_scene()
    build_character("CHR_Gufron")
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSETS_DIR / "characters_library.blend"))
    print("Saved polished assets/characters_library.blend")


if __name__ == "__main__":
    main()
