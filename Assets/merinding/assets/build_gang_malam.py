import bpy
import bmesh
import math
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
ASSET_OUT = PROJECT_DIR / "assets" / "gang_malam_set.blend"
QA_TMP_DIR = PROJECT_DIR / "previews" / "tmp"

FPS = 60
USE_VOLUME_HAZE = False


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render_eevee(samples=8, res_pct=35):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = res_pct
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.eevee.taa_render_samples = samples
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    # World setup (Blender 5.2+ safe, no Volume Scatter)
    world = bpy.data.worlds.new("World_GangMalam")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.012, 0.018, 0.032, 1.0)
    bg.inputs["Strength"].default_value = 0.35
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_procedural_mat(name, base_col, dark_col, roughness=0.82, noise_scale=12.0, bump_strength=0.18, wave_scale=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.18

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.45

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = dark_col
    mix_col.inputs["B"].default_value = base_col

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.45

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.02

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    if wave_scale > 0.0:
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = wave_scale
        wave.inputs["Distortion"].default_value = 3.5
        nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])
        nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    else:
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name, color, strength=4.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def add_bevel(obj, width=0.015, segments=2):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments


def add_box(name, loc, scale, mat, col, bevel=0.015):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def build_gang_malam():
    env_col = bpy.data.collections.new("ENV_GangMalam")
    bpy.context.scene.collection.children.link(env_col)

    # Materials
    mat_asphalt = make_procedural_mat("Mat_Asphalt", (0.09, 0.095, 0.105, 1), (0.04, 0.042, 0.048, 1), roughness=0.88, noise_scale=18.0, bump_strength=0.25)
    mat_wall_cream = make_procedural_mat("Mat_WallPlaster", (0.42, 0.39, 0.34, 1), (0.24, 0.22, 0.19, 1), roughness=0.85, noise_scale=8.0, bump_strength=0.20)
    mat_wall_green = make_procedural_mat("Mat_WallWainscot", (0.16, 0.24, 0.21, 1), (0.09, 0.14, 0.12, 1), roughness=0.80, noise_scale=10.0, bump_strength=0.15)
    mat_concrete = make_procedural_mat("Mat_Concrete", (0.22, 0.22, 0.23, 1), (0.12, 0.12, 0.13, 1), roughness=0.90, noise_scale=14.0, bump_strength=0.22)
    mat_wood = make_procedural_mat("Mat_OldWood", (0.20, 0.12, 0.07, 1), (0.09, 0.05, 0.03, 1), roughness=0.78, noise_scale=6.0, bump_strength=0.24, wave_scale=8.0)
    mat_metal = make_procedural_mat("Mat_DarkMetal", (0.11, 0.12, 0.13, 1), (0.05, 0.055, 0.06, 1), roughness=0.55, noise_scale=16.0, bump_strength=0.10)
    mat_bulb_warm = make_emissive_mat("Mat_BulbWarm", (1.0, 0.72, 0.36, 1.0), strength=8.0)
    mat_slit_warm = make_emissive_mat("Mat_DoorSlitWarm", (1.0, 0.65, 0.28, 1.0), strength=3.2)

    # 1. Alley Floor (width 2.6m, length 18m along Y: -3 to +15)
    add_box("Alley_Floor", (0.0, 6.0, -0.05), (2.8, 18.0, 0.10), mat_asphalt, env_col, bevel=0.0)
    # Drainage curbs left & right
    add_box("Curb_Left", (-1.25, 6.0, 0.06), (0.18, 18.0, 0.12), mat_concrete, env_col, bevel=0.015)
    add_box("Curb_Right", (1.25, 6.0, 0.06), (0.18, 18.0, 0.12), mat_concrete, env_col, bevel=0.015)

    # 2. Left & Right Walls with architectural depth (wainscoting, pilasters, roof eaves)
    for side, x_pos in [("Left", -1.45), ("Right", 1.45)]:
        add_box(f"Wall_{side}_Main", (x_pos, 6.0, 1.80), (0.22, 18.0, 3.60), mat_wall_cream, env_col, bevel=0.01)
        # Lower wainscoting band
        w_in = x_pos + (0.12 if side == "Left" else -0.12)
        add_box(f"Wall_{side}_Wainscot", (w_in, 6.0, 0.52), (0.04, 18.0, 1.04), mat_wall_green, env_col, bevel=0.008)
        # Pilasters every 3m
        for idx, y_p in enumerate(range(-2, 16, 3)):
            p_x = x_pos + (0.14 if side == "Left" else -0.14)
            add_box(f"Pilaster_{side}_{idx}", (p_x, float(y_p), 1.80), (0.12, 0.24, 3.60), mat_concrete, env_col, bevel=0.012)
        # Roof eaves overhang
        e_x = x_pos + (0.28 if side == "Left" else -0.28)
        add_box(f"RoofEave_{side}", (e_x, 6.0, 3.55), (0.55, 18.0, 0.14), mat_wood, env_col, bevel=0.01)

    # 3. Old Wooden Door on Left Wall (at Y=4.5) with doorframe & warm interior light slit (for S10 infrasound)
    add_box("Door_Frame_Top", (-1.30, 4.5, 2.18), (0.14, 1.02, 0.10), mat_wood, env_col, bevel=0.008)
    add_box("Door_Frame_L", (-1.30, 4.02, 1.10), (0.14, 0.08, 2.20), mat_wood, env_col, bevel=0.008)
    add_box("Door_Frame_R", (-1.30, 4.98, 1.10), (0.14, 0.08, 2.20), mat_wood, env_col, bevel=0.008)
    add_box("Door_Leaf", (-1.32, 4.5, 1.08), (0.06, 0.88, 2.10), mat_wood, env_col, bevel=0.008)
    # Emissive slit inside doorframe (never behind solid wall)
    add_box("Door_LightSlit", (-1.28, 4.5, 0.03), (0.02, 0.86, 0.025), mat_slit_warm, env_col, bevel=0.0)

    # 4. Utility Pole + Warm Streetlamp (at Right side, Y=7.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.075, depth=5.2, location=(1.12, 7.5, 2.6))
    pole = bpy.context.active_object
    pole.name = "Utility_Pole"
    pole.data.materials.append(mat_metal)
    bpy.context.scene.collection.objects.unlink(pole)
    env_col.objects.link(pole)

    # Lamp arm + hood + bulb
    add_box("Lamp_Arm", (0.72, 7.5, 4.25), (0.85, 0.05, 0.05), mat_metal, env_col, bevel=0.005)
    add_box("Lamp_Hood", (0.32, 7.5, 4.20), (0.28, 0.18, 0.08), mat_metal, env_col, bevel=0.01)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0.32, 7.5, 4.13))
    bulb = bpy.context.active_object
    bulb.name = "Lamp_Bulb"
    bulb.data.materials.append(mat_bulb_warm)
    bpy.context.scene.collection.objects.unlink(bulb)
    env_col.objects.link(bulb)

    # 5. Distant Transformer Box at end of alley (Y=13.5, for S10 infrasound machine)
    add_box("Distant_Trafo_Box", (-0.95, 13.5, 2.2), (0.55, 0.65, 0.85), mat_metal, env_col, bevel=0.015)
    add_box("Back_End_Wall", (0.0, 15.0, 2.0), (3.4, 0.3, 4.0), mat_wall_cream, env_col, bevel=0.01)

    # 6. 3-Point Moody Lighting (Anti-Black-Void & Anti-Blowout)
    # Streetlamp warm key (SPOT pointing down)
    bpy.ops.object.light_add(type="SPOT", location=(0.32, 7.5, 4.02), rotation=(0.0, 0.0, 0.0))
    l_key = bpy.context.active_object
    l_key.name = "Light_Streetlamp_Key"
    l_key.data.energy = 160.0
    l_key.data.color = (1.0, 0.72, 0.42)
    l_key.data.spot_size = math.radians(105)
    l_key.data.spot_blend = 0.55
    l_key.data.shadow_soft_size = 0.25

    # Cool moonlight rim from above/back
    bpy.ops.object.light_add(type="AREA", location=(0.0, 10.5, 4.8), rotation=(math.radians(-35), 0.0, 0.0))
    l_rim = bpy.context.active_object
    l_rim.name = "Light_Moon_Rim"
    l_rim.data.energy = 55.0
    l_rim.data.color = (0.48, 0.66, 1.0)
    l_rim.data.size = 2.5

    # Soft front fill so foreground walls & character never turn pitch-black
    bpy.ops.object.light_add(type="AREA", location=(0.0, 1.0, 2.6), rotation=(math.radians(55), 0.0, 0.0))
    l_fill = bpy.context.active_object
    l_fill.name = "Light_Soft_Fill"
    l_fill.data.energy = 28.0
    l_fill.data.color = (0.65, 0.75, 0.95)
    l_fill.data.size = 2.2

    # Door slit warm spill
    bpy.ops.object.light_add(type="POINT", location=(-1.15, 4.5, 0.18))
    l_door = bpy.context.active_object
    l_door.name = "Light_Door_Spill"
    l_door.data.energy = 14.0
    l_door.data.color = (1.0, 0.62, 0.25)
    l_door.data.shadow_soft_size = 0.15


def render_qa_views():
    QA_TMP_DIR.mkdir(parents=True, exist_ok=True)
    # Clean old QA PNGs first
    for old_png in QA_TMP_DIR.glob("qa_gang_*.png"):
        old_png.unlink()

    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "QA_Camera"
    cam.data.lens = 35.0
    bpy.context.scene.camera = cam

    views = [
        ("qa_gang_01_wide.png", (0.0, 0.2, 1.55), (math.radians(88), 0.0, 0.0)),
        ("qa_gang_02_door.png", (0.65, 2.8, 1.35), (math.radians(86), 0.0, math.radians(48))),
        ("qa_gang_03_lamp.png", (-0.6, 3.5, 1.45), (math.radians(102), 0.0, math.radians(-18))),
        ("qa_gang_04_end.png", (0.2, 8.8, 1.60), (math.radians(90), 0.0, math.radians(12))),
    ]

    for fname, loc, rot in views:
        cam.location = loc
        cam.rotation_euler = rot
        bpy.context.scene.render.filepath = str(QA_TMP_DIR / fname)
        bpy.ops.render.render(write_still=True)


def main():
    clear_scene()
    setup_render_eevee(samples=8, res_pct=35)
    build_gang_malam()

    ASSET_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_OUT))
    print(f"[OK] Saved asset: {ASSET_OUT}")

    render_qa_views()
    print(f"[OK] Rendered 4 QA views to: {QA_TMP_DIR}")


if __name__ == "__main__":
    main()
