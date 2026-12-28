"""Build detailed anti-flat night bedroom set for kuping-ngiung (Blender 5.2+ Eevee, 60 fps).

Upgrades:
- Multi-layer procedural materials: Wood grain (Wave+Noise+AO), woven fabric (Wave X+Y+AO), plaster micro-bump
- Set dressing: framed wall art above headboard, bedside alarm clock & book stack on nightstand,
  curtain rod + rings, blanket fold trim
"""
import math
import pathlib
import bpy

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
ASSETS_DIR = ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_procedural_mat(name, color, roughness=0.72, mode="plaster", emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.25

    dark_col = tuple(max(0.0, c * 0.55) for c in color)
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.inputs["A"].default_value = (*dark_col, 1.0)
    mix_ao.inputs["B"].default_value = (*color, 1.0)
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])

    if mode == "wood":
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "Y"
        wave.inputs["Scale"].default_value = 6.0
        wave.inputs["Distortion"].default_value = 5.5
        wave.inputs["Detail"].default_value = 4.0

        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 18.0

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.06
        bump.inputs["Distance"].default_value = 0.005

        mix_w = nt.nodes.new("ShaderNodeMix")
        mix_w.data_type = "RGBA"
        mix_w.inputs["Factor"].default_value = 0.25
        grain_col = tuple(max(0.0, c * 0.65) for c in color)
        mix_w.inputs["B"].default_value = (*grain_col, 1.0)

        nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(mix_ao.outputs["Result"], mix_w.inputs["A"])
        nt.links.new(wave.outputs["Fac"], mix_w.inputs["Factor"])
        nt.links.new(mix_w.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = roughness

    elif mode == "fabric":
        wave_u = nt.nodes.new("ShaderNodeTexWave")
        wave_u.inputs["Scale"].default_value = 55.0
        wave_v = nt.nodes.new("ShaderNodeTexWave")
        wave_v.bands_direction = "Y"
        wave_v.inputs["Scale"].default_value = 55.0

        mix_f = nt.nodes.new("ShaderNodeMix")
        mix_f.data_type = "FLOAT"
        mix_f.inputs["Factor"].default_value = 0.5

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.045
        bump.inputs["Distance"].default_value = 0.003

        nt.links.new(tc.outputs["Object"], wave_u.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], wave_v.inputs["Vector"])
        nt.links.new(wave_u.outputs["Fac"], mix_f.inputs["A"])
        nt.links.new(wave_v.outputs["Fac"], mix_f.inputs["B"])
        nt.links.new(mix_f.outputs["Result"], bump.inputs["Height"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = roughness

    else:  # plaster / paint
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 32.0
        noise.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.025
        bump.inputs["Distance"].default_value = 0.004

        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = roughness

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def add_box(name, loc, scale, mat, col, bevel=0.012, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    if bevel > 0:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel
        bev.segments = 2
    link_to(obj, col)
    return obj


def build_bedroom():
    col = bpy.data.collections.new("SET_Bedroom")
    bpy.context.scene.collection.children.link(col)

    m_wall = make_procedural_mat("BR_Wall", (0.14, 0.17, 0.24), roughness=0.84, mode="plaster")
    m_trim = make_procedural_mat("BR_Trim", (0.20, 0.23, 0.30), roughness=0.68, mode="plaster")
    m_wood = make_procedural_mat("BR_Wood", (0.20, 0.12, 0.07), roughness=0.58, mode="wood")
    m_floor = make_procedural_mat("BR_Floor", (0.16, 0.10, 0.06), roughness=0.60, mode="wood")
    m_sheet = make_procedural_mat("BR_Sheet", (0.78, 0.80, 0.86), roughness=0.86, mode="fabric")
    m_blanket = make_procedural_mat("BR_Blanket", (0.17, 0.25, 0.42), roughness=0.88, mode="fabric")
    m_curtain = make_procedural_mat("BR_Curtain", (0.22, 0.26, 0.36), roughness=0.86, mode="fabric")
    m_rug = make_procedural_mat("BR_Rug", (0.22, 0.18, 0.24), roughness=0.92, mode="fabric")
    m_art = make_procedural_mat("BR_Art", (0.10, 0.14, 0.24), roughness=0.45, mode="plaster")
    m_lamp_shade = make_procedural_mat("BR_LampShade", (0.95, 0.78, 0.52), roughness=0.6, emission=(1.0, 0.72, 0.35), emission_strength=1.9)
    m_moon = make_procedural_mat("BR_MoonPane", (0.35, 0.52, 0.90), roughness=0.2, emission=(0.35, 0.55, 0.95), emission_strength=2.2)

    # Floor planks
    add_box("Floor_Base", (0, 0, -0.02), (5.0, 5.0, 0.04), m_floor, col, bevel=0.0)
    for i in range(-5, 6):
        add_box(f"FloorPlank_{i+5}", (i * 0.42, 0, 0.002), (0.40, 4.8, 0.01), m_floor, col, bevel=0.003)

    # Walls + wainscoting + dado rail + pilasters
    add_box("Wall_Back", (0, 2.0, 1.6), (5.0, 0.12, 3.2), m_wall, col, bevel=0.0)
    add_box("Wall_Left", (-2.2, 0, 1.6), (0.12, 4.8, 3.2), m_wall, col, bevel=0.0)
    add_box("Wall_Right", (2.2, 0, 1.6), (0.12, 4.8, 3.2), m_wall, col, bevel=0.0)

    add_box("Baseboard_Back", (0, 1.93, 0.08), (4.5, 0.04, 0.16), m_trim, col, bevel=0.005)
    add_box("Dado_Back", (0, 1.93, 0.95), (4.5, 0.04, 0.06), m_trim, col, bevel=0.005)
    for x in [-1.6, -0.8, 0.0, 0.8, 1.6]:
        add_box(f"Wainscot_Back_{x}", (x, 1.935, 0.50), (0.64, 0.025, 0.68), m_trim, col, bevel=0.006)
    for x in [-2.12, 2.12]:
        add_box(f"Baseboard_Side_{x}", (x, 0, 0.08), (0.04, 4.5, 0.16), m_trim, col, bevel=0.005)
        add_box(f"Dado_Side_{x}", (x, 0, 0.95), (0.04, 4.5, 0.06), m_trim, col, bevel=0.005)
    for x in [-2.08, 2.08]:
        add_box(f"Pilaster_{x}", (x, 1.90, 1.6), (0.16, 0.16, 3.2), m_trim, col, bevel=0.01)

    # Framed Wall Art above bed
    add_box("WallArt_Frame", (-0.1, 1.92, 1.55), (0.72, 0.035, 0.52), m_wood, col, bevel=0.008)
    add_box("WallArt_Canvas", (-0.1, 1.90, 1.55), (0.62, 0.015, 0.42), m_art, col, bevel=0.0)

    # Window + Mullions + Curtains + Curtain Rod
    add_box("Window_Pane", (2.13, 0.2, 1.65), (0.02, 1.1, 1.25), m_moon, col, bevel=0.0)
    add_box("Window_Frame_Top", (2.11, 0.2, 2.30), (0.06, 1.22, 0.08), m_trim, col, bevel=0.008)
    add_box("Window_Frame_Bot", (2.11, 0.2, 1.00), (0.08, 1.26, 0.08), m_trim, col, bevel=0.008)
    add_box("Window_Mullion_V", (2.11, 0.2, 1.65), (0.04, 0.05, 1.24), m_trim, col, bevel=0.004)
    add_box("Window_Mullion_H", (2.11, 0.2, 1.65), (0.04, 1.12, 0.05), m_trim, col, bevel=0.004)
    add_box("Curtain_L", (2.05, -0.42, 1.65), (0.06, 0.28, 1.50), m_curtain, col, bevel=0.02)
    add_box("Curtain_R", (2.05, 0.82, 1.65), (0.06, 0.28, 1.50), m_curtain, col, bevel=0.02)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.018, depth=1.75, location=(2.04, 0.20, 2.42), rotation=(math.radians(90), 0, 0))
    rod = bpy.context.active_object
    rod.name = "Curtain_Rod"
    rod.data.materials.append(m_wood)
    link_to(rod, col)

    # Bed + Folded Blanket Rim + Pillow Piping
    add_box("Bed_Headboard", (-0.1, 1.80, 0.62), (1.35, 0.08, 1.05), m_wood, col, bevel=0.018)
    add_box("Bed_Frame", (-0.1, 0.85, 0.24), (1.35, 1.95, 0.24), m_wood, col, bevel=0.018)
    add_box("Bed_Mattress", (-0.1, 0.85, 0.42), (1.24, 1.85, 0.22), m_sheet, col, bevel=0.04)
    add_box("Bed_Blanket", (-0.1, 0.55, 0.48), (1.28, 1.25, 0.16), m_blanket, col, bevel=0.045)
    add_box("Bed_BlanketFold", (-0.1, 1.12, 0.55), (1.29, 0.14, 0.06), m_sheet, col, bevel=0.025)
    add_box("Bed_Pillow", (-0.1, 1.52, 0.58), (0.68, 0.38, 0.14), m_sheet, col, bevel=0.045)
    add_box("Floor_Rug", (-0.1, 0.3, 0.012), (1.8, 1.2, 0.016), m_rug, col, bevel=0.006)

    # Nightstand + Lamp + Small Book Stack
    add_box("Nightstand", (-1.05, 1.58, 0.28), (0.48, 0.44, 0.54), m_wood, col, bevel=0.015)
    add_box("Nightstand_Book1", (-0.90, 1.44, 0.57), (0.16, 0.22, 0.03), m_blanket, col, bevel=0.005)
    add_box("Nightstand_Book2", (-0.90, 1.44, 0.60), (0.14, 0.20, 0.025), m_art, col, bevel=0.005, rot=(0, 0, math.radians(12)))

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.06, depth=0.14, location=(-1.08, 1.62, 0.62))
    lamp_base = bpy.context.active_object
    lamp_base.name = "Lamp_Base"
    lamp_base.data.materials.append(m_trim)
    link_to(lamp_base, col)

    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.14, radius2=0.08, depth=0.18, location=(-1.08, 1.62, 0.78))
    lamp_shade = bpy.context.active_object
    lamp_shade.name = "Lamp_Shade"
    lamp_shade.data.materials.append(m_lamp_shade)
    link_to(lamp_shade, col)

    bpy.ops.wm.save_as_mainfile(filepath=str(ASSETS_DIR / "bedroom_set.blend"))
    print("Saved polished assets/bedroom_set.blend")


if __name__ == "__main__":
    clear_scene()
    build_bedroom()
