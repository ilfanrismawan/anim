"""
build_kamar_kipas.py
Fase 2 — Asset Builder: Set Kamar Tidur + Hero Kipas Angin (Proyek: panggilan-nama)
Standar: Blender 5.2+ Eevee | 1080x1920 (9:16) | 60 FPS | AgX | USE_VOLUME_HAZE = False
Output:
  - D:\Anim\video\panggilan-nama\assets\kamar_kipas_set.blend
  - D:\Anim\video\panggilan-nama\qa\tmp_kamar_kipas\qa_01..04.png
"""

import math
import os
import bpy
from mathutils import Euler, Vector

PROJECT_DIR = r"D:\Anim\video\panggilan-nama"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
QA_DIR = os.path.join(PROJECT_DIR, "qa", "tmp_kamar_kipas")
BLEND_OUT = os.path.join(ASSETS_DIR, "kamar_kipas_set.blend")

FPS = 60
USE_VOLUME_HAZE = False


def f_at(sec: float) -> int:
    return max(1, int(round(sec * FPS)))


def ensure_dirs():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(QA_DIR, exist_ok=True)
    for fname in os.listdir(QA_DIR):
        if fname.lower().endswith(".png"):
            try:
                os.remove(os.path.join(QA_DIR, fname))
            except OSError:
                pass


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name: str, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def add_bevel(obj, width=0.01, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    return mod


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for poly in obj.data.polygons:
            poly.use_smooth = True


def make_procedural_mat(
    name: str,
    base_color=(0.5, 0.5, 0.5, 1.0),
    roughness=0.65,
    metallic=0.0,
    bump_strength=0.08,
    noise_scale=12.0,
    use_wave=False,
    wave_scale=6.0,
    emission_color=None,
    emission_strength=0.0,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (250, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_color is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    # Ambient Occlusion mix for crevice depth
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.location = (-250, 220)
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.25
    ao.inputs["Color"].default_value = base_color

    dark_col = (
        base_color[0] * 0.55,
        base_color[1] * 0.55,
        base_color[2] * 0.55,
        1.0,
    )
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.location = (0, 200)
    mix_ao.inputs["A"].default_value = dark_col
    mix_ao.inputs["B"].default_value = base_color
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Procedural Bump (Noise + optional Wave for wood/fabric)
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-650, -150)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-350, -100)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (20, -150)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.02

    if use_wave:
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.location = (-350, -320)
        wave.wave_type = "BANDS"
        wave.inputs["Scale"].default_value = wave_scale
        wave.inputs["Distortion"].default_value = 4.5
        wave.inputs["Detail"].default_value = 4.0
        nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])

        math_add = nt.nodes.new("ShaderNodeMath")
        math_add.operation = "MULTIPLY_ADD"
        math_add.location = (-140, -180)
        math_add.inputs[1].default_value = 0.5
        nt.links.new(noise.outputs["Fac"], math_add.inputs[0])
        nt.links.new(wave.outputs["Fac"], math_add.inputs[2])
        nt.links.new(math_add.outputs["Value"], bump.inputs["Height"])
    else:
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def create_box(name, size, location, col, mat=None, bevel=0.008, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def create_cyl(name, radius, depth, location, col, mat=None, vertices=32, rotation=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation
    )
    obj = bpy.context.active_object
    obj.name = name
    set_smooth(obj)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def setup_render_and_world():
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 50
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.render.image_settings.file_format = "PNG"

    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 12
    if hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao = True

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.15

    # World setup (USE_VOLUME_HAZE = False -> no froxel blue-dot artifacts)
    world = bpy.data.worlds.new("World_NightRoom")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.015, 0.022, 0.042, 1.0)
    bg.inputs["Strength"].default_value = 0.35
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def build_room_architecture(col, mats):
    # Room bounds: X in [-2.1, 2.1], Y in [-2.3, 2.3], Z in [0.0, 2.9]
    W, D, H = 4.2, 4.6, 2.9

    # Floor planks (grooved planks, anti-flat)
    plank_w = 0.28
    num_planks = int(W / plank_w) + 1
    for i in range(num_planks):
        px = -W / 2 + plank_w * (i + 0.5)
        if abs(px) > W / 2 + 0.1:
            continue
        create_box(
            f"Floor_Plank_{i:02d}",
            (plank_w - 0.006, D, 0.04),
            (px, 0.0, -0.02),
            col,
            mats["wood_floor"],
            bevel=0.004,
        )

    # Ceiling + cornice
    create_box("Ceiling", (W + 0.2, D + 0.2, 0.12), (0.0, 0.0, H + 0.06), col, mats["wall_upper"], bevel=0.0)
    create_box("Cornice_Back", (W, 0.08, 0.08), (0.0, D / 2 - 0.04, H - 0.04), col, mats["trim"], bevel=0.008)
    create_box("Cornice_Left", (0.08, D, 0.08), (-W / 2 + 0.04, 0.0, H - 0.04), col, mats["trim"], bevel=0.008)
    create_box("Cornice_Right", (0.08, D, 0.08), (W / 2 - 0.04, 0.0, H - 0.04), col, mats["trim"], bevel=0.008)

    # Back Wall (+Y): Solid with wainscoting, dado rail & pilasters
    create_box("Wall_Back", (W + 0.2, 0.14, H), (0.0, D / 2 + 0.07, H / 2), col, mats["wall_upper"], bevel=0.0)
    create_box("Baseboard_Back", (W, 0.03, 0.14), (0.0, D / 2 - 0.015, 0.07), col, mats["trim"], bevel=0.005)
    create_box("DadoRail_Back", (W, 0.045, 0.055), (0.0, D / 2 - 0.02, 1.02), col, mats["trim"], bevel=0.006)

    for i, px in enumerate((-1.55, -0.52, 0.52, 1.55)):
        create_box(
            f"Wainscot_Back_{i}",
            (0.86, 0.025, 0.72),
            (px, D / 2 - 0.012, 0.56),
            col,
            mats["wall_lower"],
            bevel=0.008,
        )
    for i, px in enumerate((-2.02, -1.03, 0.0, 1.03, 2.02)):
        create_box(f"Pilaster_Back_{i}", (0.08, 0.035, H), (px, D / 2 - 0.015, H / 2), col, mats["trim"], bevel=0.006)

    # Right Wall (+X): Built with Doorway opening at Y in [0.95, 1.85], Z in [0.0, 2.15]
    # Segment 1: Y in [-2.3, 0.95] (len 3.25)
    create_box("Wall_Right_Main", (0.14, 3.25, H), (W / 2 + 0.07, -0.675, H / 2), col, mats["wall_upper"], bevel=0.0)
    # Segment 2: Y in [1.85, 2.3] (len 0.45)
    create_box("Wall_Right_Corner", (0.14, 0.45, H), (W / 2 + 0.07, 2.075, H / 2), col, mats["wall_upper"], bevel=0.0)
    # Segment 3: Header above door Y in [0.95, 1.85], Z in [2.15, 2.9]
    create_box("Wall_Right_Header", (0.14, 0.90, 0.75), (W / 2 + 0.07, 1.40, 2.525), col, mats["wall_upper"], bevel=0.0)

    # Wainscot & dado on right wall main segment
    create_box("Baseboard_Right", (0.03, 3.25, 0.14), (W / 2 - 0.015, -0.675, 0.07), col, mats["trim"], bevel=0.005)
    create_box("DadoRail_Right", (0.045, 3.25, 0.055), (W / 2 - 0.02, -0.675, 1.02), col, mats["trim"], bevel=0.006)
    for i, py in enumerate((-1.75, -0.70, 0.35)):
        create_box(f"Wainscot_Right_{i}", (0.025, 0.88, 0.72), (W / 2 - 0.012, py, 0.56), col, mats["wall_lower"], bevel=0.008)

    # Doorframe & Ajar Door + Emissive Hallway Slit INSIDE doorframe
    create_box("DoorFrame_PostA", (0.18, 0.07, 2.15), (W / 2 + 0.05, 0.95, 1.075), col, mats["wood_dark"], bevel=0.006)
    create_box("DoorFrame_PostB", (0.18, 0.07, 2.15), (W / 2 + 0.05, 1.85, 1.075), col, mats["wood_dark"], bevel=0.006)
    create_box("DoorFrame_Top", (0.18, 0.96, 0.07), (W / 2 + 0.05, 1.40, 2.15), col, mats["wood_dark"], bevel=0.006)

    # Hallway dark backdrop behind open door so there's no empty void
    create_box("Hallway_BackWall", (0.12, 2.2, H), (W / 2 + 1.35, 1.40, H / 2), col, mats["wall_hall"], bevel=0.0)
    create_box("Hallway_Floor", (1.4, 2.2, 0.04), (W / 2 + 0.7, 1.40, -0.02), col, mats["wood_floor"], bevel=0.0)
    create_box("Hallway_Ceiling", (1.4, 2.2, 0.1), (W / 2 + 0.7, 1.40, H + 0.05), col, mats["wall_hall"], bevel=0.0)

    # Door leaf hinged at Y=1.82, slightly ajar into hallway (+X) by 20 deg
    door_pivot = bpy.data.objects.new("Door_Hinge_Pivot", None)
    door_pivot.location = (W / 2 + 0.02, 1.82, 0.0)
    door_pivot.rotation_euler = (0.0, 0.0, math.radians(-22.0))
    link_to_col(door_pivot, col)

    door_leaf = create_box("Door_Leaf", (0.045, 0.84, 2.10), (0.0, -0.42, 1.05), col, mats["wood_door"], bevel=0.006)
    door_leaf.parent = door_pivot
    door_knob = create_cyl("Door_Handle", 0.025, 0.09, (-0.04, -0.74, 1.02), col, mats["metal_chrome"], rotation=(0, math.radians(90), 0))
    door_knob.parent = door_pivot

    # Emissive doorway light slit placed INSIDE doorframe gap (no wall blocking)
    create_box("Door_Light_Slit", (0.02, 0.24, 2.08), (W / 2 + 0.14, 1.06, 1.06), col, mats["hallway_glow"], bevel=0.0)

    # Left Wall (-X): Built with Window opening at Y in [-0.65, 0.65], Z in [1.05, 2.35]
    create_box("Wall_Left_Bottom", (0.14, D, 1.05), (-W / 2 - 0.07, 0.0, 0.525), col, mats["wall_upper"], bevel=0.0)
    create_box("Wall_Left_Top", (0.14, D, 0.55), (-W / 2 - 0.07, 0.0, 2.625), col, mats["wall_upper"], bevel=0.0)
    create_box("Wall_Left_South", (0.14, 1.65, 1.30), (-W / 2 - 0.07, -1.475, 1.70), col, mats["wall_upper"], bevel=0.0)
    create_box("Wall_Left_North", (0.14, 1.65, 1.30), (-W / 2 - 0.07, 1.475, 1.70), col, mats["wall_upper"], bevel=0.0)

    create_box("Baseboard_Left", (0.03, D, 0.14), (-W / 2 + 0.015, 0.0, 0.07), col, mats["trim"], bevel=0.005)
    create_box("DadoRail_Left", (0.045, D, 0.055), (-W / 2 + 0.02, 0.0, 1.02), col, mats["trim"], bevel=0.006)
    for i, py in enumerate((-1.65, -0.55, 0.55, 1.65)):
        create_box(f"Wainscot_Left_{i}", (0.025, 0.90, 0.72), (-W / 2 + 0.012, py, 0.56), col, mats["wall_lower"], bevel=0.008)

    # Window Frame + Mullions (casts moonlight gobo shadow)
    create_box("Win_Sill", (0.20, 1.38, 0.05), (-W / 2 + 0.02, 0.0, 1.05), col, mats["trim"], bevel=0.006)
    create_box("Win_Top", (0.18, 1.36, 0.05), (-W / 2, 0.0, 2.35), col, mats["trim"], bevel=0.006)
    create_box("Win_Mullion_V", (0.06, 0.05, 1.30), (-W / 2 - 0.02, 0.0, 1.70), col, mats["trim"], bevel=0.004)
    create_box("Win_Mullion_H", (0.06, 1.30, 0.05), (-W / 2 - 0.02, 0.0, 1.72), col, mats["trim"], bevel=0.004)

    # Curtain rod & stylized curtains
    create_cyl("Curtain_Rod", 0.016, 1.85, (-W / 2 + 0.09, 0.0, 2.46), col, mats["metal_dark"], rotation=(math.radians(90), 0, 0))
    for side, sy in (("Left", -0.78), ("Right", 0.78)):
        for fold in range(3):
            create_cyl(
                f"Curtain_{side}_{fold}",
                0.055,
                1.75,
                (-W / 2 + 0.10, sy + (fold - 1) * 0.075, 1.56),
                col,
                mats["curtain"],
                vertices=18,
            )

    # Front Wall (-Y) for enclosed reflections (camera stays inside room)
    create_box("Wall_Front", (W + 0.2, 0.14, H), (0.0, -D / 2 - 0.07, H / 2), col, mats["wall_upper"], bevel=0.0)


def build_furniture_props(col, mats):
    # Bed placed against Back Wall (+Y), slightly left of center (X = -0.35, Y = 1.25)
    bed_x, bed_y = -0.35, 1.25
    create_box("Bed_Frame", (1.42, 2.02, 0.28), (bed_x, bed_y, 0.18), col, mats["wood_dark"], bevel=0.015)
    create_box("Bed_Headboard", (1.46, 0.09, 1.02), (bed_x, bed_y + 0.98, 0.56), col, mats["wood_dark"], bevel=0.015)
    create_box("Bed_Mattress", (1.34, 1.94, 0.24), (bed_x, bed_y, 0.42), col, mats["mattress"], bevel=0.04)
    create_box("Bed_Blanket", (1.38, 1.32, 0.12), (bed_x, bed_y - 0.30, 0.52), col, mats["blanket"], bevel=0.045)

    # Pillow & Bolster (Guling khas Indonesia)
    create_box("Bed_Pillow", (0.58, 0.36, 0.14), (bed_x - 0.18, bed_y + 0.70, 0.60), col, mats["pillow"], bevel=0.05)
    create_cyl(
        "Bed_Guling",
        0.105,
        0.82,
        (bed_x + 0.36, bed_y + 0.32, 0.62),
        col,
        mats["pillow"],
        vertices=24,
        rotation=(math.radians(90), 0, math.radians(-8)),
        bevel=0.03,
    )

    # Rug on floor next to bed
    create_box("Floor_Rug", (1.75, 1.25, 0.016), (0.15, -0.35, 0.008), col, mats["rug"], bevel=0.006)

    # Nightstand (Nakas) on left of bed (X = -1.45, Y = 1.95)
    nx, ny = -1.42, 1.92
    create_box("Nightstand_Body", (0.50, 0.44, 0.54), (nx, ny, 0.27), col, mats["wood_dark"], bevel=0.012)
    create_box("Nightstand_Drawer", (0.42, 0.03, 0.16), (nx, ny - 0.22, 0.36), col, mats["wood_door"], bevel=0.006)
    create_cyl("Nightstand_Knob", 0.016, 0.025, (nx, ny - 0.25, 0.36), col, mats["metal_chrome"], rotation=(math.radians(90), 0, 0))

    # Bedside Lamp
    create_cyl("Lamp_Base", 0.09, 0.04, (nx, ny, 0.56), col, mats["metal_dark"], bevel=0.005)
    create_cyl("Lamp_Stem", 0.018, 0.22, (nx, ny, 0.68), col, mats["metal_chrome"])
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.14, radius2=0.085, depth=0.19, location=(nx, ny, 0.84))
    shade = bpy.context.active_object
    shade.name = "Lamp_Shade"
    set_smooth(shade)
    shade.data.materials.append(mats["lamp_shade"])
    link_to_col(shade, col)

    # Wall Poster Frame above bed
    create_box("Poster_Frame", (0.64, 0.03, 0.84), (bed_x, 2.27, 1.68), col, mats["wood_dark"], bevel=0.006)
    create_box("Poster_Art", (0.56, 0.015, 0.76), (bed_x, 2.255, 1.68), col, mats["poster"], bevel=0.0)

    # Small wall shelf on right wall
    create_box("Wall_Shelf", (0.22, 0.85, 0.04), (1.98, -0.55, 1.48), col, mats["wood_dark"], bevel=0.006)
    create_box("Shelf_Book1", (0.14, 0.05, 0.20), (1.98, -0.78, 1.60), col, mats["blanket"], bevel=0.004)
    create_box("Shelf_Book2", (0.14, 0.045, 0.18), (1.98, -0.72, 1.59), col, mats["curtain"], bevel=0.004)


def build_hero_kipas_angin(col, mats):
    """
    Hero Prop: Standing Fan (Kipas Angin Berdiri) with HIGH-CONTRAST white tip markers
    on blades so 60 FPS rotation reads clearly on camera.
    Location: (1.22, 0.32, 0.0), facing bed (-X, +Y).
    """
    root = bpy.data.objects.new("Hero_Kipas_Root", None)
    root.location = (1.22, 0.32, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(128.0))  # faces toward bed
    link_to_col(root, col)

    def attach(obj):
        obj.parent = root
        return obj

    # Pedestal Base + Control Buttons
    attach(create_cyl("Fan_Base_Bottom", 0.22, 0.045, (0, 0, 0.0225), col, mats["fan_body"], bevel=0.008))
    attach(create_cyl("Fan_Base_Top", 0.15, 0.035, (0, 0, 0.06), col, mats["fan_accent"], bevel=0.006))
    for i, bx in enumerate((-0.045, -0.015, 0.015, 0.045)):
        btn_mat = mats["fan_marker"] if i == 2 else mats["metal_dark"]
        attach(create_box(f"Fan_Btn_{i}", (0.02, 0.03, 0.018), (bx, -0.10, 0.08), col, btn_mat, bevel=0.003))

    # Telescoping Pole
    attach(create_cyl("Fan_Pole_Lower", 0.024, 0.56, (0, 0, 0.35), col, mats["fan_body"]))
    attach(create_cyl("Fan_Pole_Collar", 0.032, 0.05, (0, 0, 0.63), col, mats["metal_chrome"], bevel=0.004))
    attach(create_cyl("Fan_Pole_Upper", 0.017, 0.44, (0, 0, 0.84), col, mats["metal_chrome"]))

    # Motor Head Pivot (for gentle oscillation if animated in shot scripts)
    head_pivot = bpy.data.objects.new("Fan_Head_Pivot", None)
    head_pivot.location = (0.0, 0.0, 1.08)
    head_pivot.parent = root
    link_to_col(head_pivot, col)

    motor = create_cyl(
        "Fan_Motor_Housing",
        0.075,
        0.18,
        (0.0, 0.06, 0.0),
        col,
        mats["fan_body"],
        rotation=(math.radians(90), 0, 0),
        bevel=0.012,
    )
    motor.parent = head_pivot

    # Protective Cage Rings (front & rear torus)
    for cname, cy, rad in (("Fan_Cage_Rear", -0.02, 0.24), ("Fan_Cage_Mid", -0.07, 0.255), ("Fan_Cage_Front", -0.11, 0.21)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad,
            minor_radius=0.0065,
            major_segments=36,
            minor_segments=10,
            location=(0.0, cy, 0.0),
            rotation=(math.radians(90), 0, 0),
        )
        ring = bpy.context.active_object
        ring.name = cname
        set_smooth(ring)
        ring.data.materials.append(mats["metal_chrome"])
        link_to_col(ring, col)
        ring.parent = head_pivot

    # Front center cap logo
    cap = create_cyl(
        "Fan_Cage_CenterCap",
        0.048,
        0.015,
        (0.0, -0.115, 0.0),
        col,
        mats["fan_accent"],
        rotation=(math.radians(90), 0, 0),
        bevel=0.003,
    )
    cap.parent = head_pivot

    # 8 Radial Spokes on front grill
    for i in range(8):
        ang = math.radians(i * 45.0)
        spoke = create_cyl(
            f"Fan_Grill_Spoke_{i}",
            0.0035,
            0.22,
            (math.cos(ang) * 0.11, -0.11, math.sin(ang) * 0.11),
            col,
            mats["metal_chrome"],
            vertices=8,
            rotation=(0.0, math.radians(90) - ang, 0.0),
        )
        spoke.parent = head_pivot

    # Spinning Blade Pivot (rotate around local Y axis!)
    blade_pivot = bpy.data.objects.new("Fan_Blade_Pivot", None)
    blade_pivot.location = (0.0, -0.065, 0.0)
    blade_pivot.parent = head_pivot
    link_to_col(blade_pivot, col)

    hub = create_cyl(
        "Fan_Blade_Hub",
        0.042,
        0.045,
        (0.0, 0.0, 0.0),
        col,
        mats["fan_accent"],
        rotation=(math.radians(90), 0, 0),
        bevel=0.006,
    )
    hub.parent = blade_pivot

    # 3 Blades + High-Contrast White Motion Markers at tips
    for i in range(3):
        b_arm = bpy.data.objects.new(f"Fan_Blade_Arm_{i}", None)
        b_arm.rotation_euler = (0.0, math.radians(i * 120.0), 0.0)
        b_arm.parent = blade_pivot
        link_to_col(b_arm, col)

        blade = create_box(
            f"Fan_Blade_{i}",
            (0.095, 0.012, 0.185),
            (0.0, 0.0, 0.115),
            col,
            mats["fan_blade"],
            bevel=0.005,
            rotation=(0.0, 0.0, math.radians(18.0)),
        )
        blade.parent = b_arm

        # High-contrast white tip marker so rotation reads unmistakably at 60 FPS
        marker = create_box(
            f"Fan_Blade_Marker_{i}",
            (0.082, 0.015, 0.032),
            (0.0, -0.001, 0.190),
            col,
            mats["fan_marker"],
            bevel=0.003,
            rotation=(0.0, 0.0, math.radians(18.0)),
        )
        marker.parent = b_arm

    # Default 60 FPS continuous spin test keyframes (0s -> 5s = 15 full rotations)
    blade_pivot.rotation_euler = (0.0, 0.0, 0.0)
    blade_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(0.0))
    blade_pivot.rotation_euler = (0.0, math.radians(360.0 * 15.0), 0.0)
    blade_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(5.0))


def build_lighting(col):
    # 1. Warm Bedside Lamp Key (capped energy to avoid blowout)
    lamp_data = bpy.data.lights.new("Light_Bedside_Warm", type="POINT")
    lamp_data.energy = 28.0
    lamp_data.color = (1.0, 0.68, 0.36)
    lamp_data.shadow_soft_size = 0.18
    lamp_obj = bpy.data.objects.new("Light_Bedside_Warm", lamp_data)
    lamp_obj.location = (-1.42, 1.92, 0.88)
    link_to_col(lamp_obj, col)

    # 2. Cool Moonlight Rim through Left Window (-X) -> casts window mullion gobo
    moon_data = bpy.data.lights.new("Light_Moonlight_Gobo", type="SPOT")
    moon_data.energy = 220.0
    moon_data.color = (0.48, 0.68, 1.0)
    moon_data.spot_size = math.radians(52.0)
    moon_data.spot_blend = 0.35
    moon_data.shadow_soft_size = 0.06
    moon_obj = bpy.data.objects.new("Light_Moonlight_Gobo", moon_data)
    moon_obj.location = (-3.25, -0.15, 2.35)
    # Point toward bed / back wall
    direction = Vector((0.3, 0.9, 0.65)) - moon_obj.location
    moon_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_to_col(moon_obj, col)

    # 3. Hallway Doorway Spill Light (placed INSIDE doorway gap, never behind solid wall)
    hall_data = bpy.data.lights.new("Light_Doorway_Spill", type="AREA")
    hall_data.energy = 18.0
    hall_data.color = (1.0, 0.84, 0.60)
    hall_data.shape = "RECTANGLE"
    hall_data.size = 0.22
    hall_data.size_y = 1.95
    hall_obj = bpy.data.objects.new("Light_Doorway_Spill", hall_data)
    hall_obj.location = (2.18, 1.08, 1.08)
    direction_h = Vector((0.2, 0.6, 0.85)) - hall_obj.location
    hall_obj.rotation_euler = direction_h.to_track_quat("-Z", "Y").to_euler()
    link_to_col(hall_obj, col)

    # 4. Soft Overhead Cool Fill (anti-black-void)
    fill_data = bpy.data.lights.new("Light_Ambient_Fill", type="AREA")
    fill_data.energy = 14.0
    fill_data.color = (0.52, 0.62, 0.85)
    fill_data.size = 2.6
    fill_obj = bpy.data.objects.new("Light_Ambient_Fill", fill_data)
    fill_obj.location = (0.0, -0.4, 2.75)
    fill_obj.rotation_euler = (0.0, 0.0, 0.0)
    link_to_col(fill_obj, col)


def render_qa_angles(col):
    cam_data = bpy.data.cameras.new("QA_Camera")
    cam_data.lens = 32.0
    cam_obj = bpy.data.objects.new("QA_Camera", cam_data)
    link_to_col(cam_obj, col)
    bpy.context.scene.camera = cam_obj

    shots = [
        ("qa_01_overview.png", (-0.15, -1.85, 1.48), (-0.05, 1.05, 0.82), 28.0),
        ("qa_02_bed_door.png", (-1.55, -0.75, 1.25), (0.85, 1.25, 0.92), 34.0),
        ("qa_03_fan_hero.png", (0.25, -0.55, 1.08), (1.22, 0.32, 0.95), 42.0),
        ("qa_04_window_wall.png", (1.35, -0.95, 1.32), (-1.55, 0.65, 1.15), 32.0),
    ]

    for fname, loc, target, lens in shots:
        cam_data.lens = lens
        cam_obj.location = Vector(loc)
        direction = Vector(target) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        out_path = os.path.join(QA_DIR, fname)
        bpy.context.scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)


def main():
    ensure_dirs()
    clear_scene()
    setup_render_and_world()

    col_arch = get_or_create_collection("Set_Kamar_Arsitektur")
    col_furn = get_or_create_collection("Set_Kamar_Furnitur")
    col_fan = get_or_create_collection("Hero_Kipas_Angin")
    col_light = get_or_create_collection("Lighting_Setup")
    col_qa = get_or_create_collection("QA_Cameras")

    mats = {
        "wood_floor": make_procedural_mat("Mat_WoodFloor", (0.16, 0.10, 0.06, 1.0), roughness=0.58, bump_strength=0.10, use_wave=True, wave_scale=9.0),
        "wood_dark": make_procedural_mat("Mat_WoodDark", (0.12, 0.075, 0.045, 1.0), roughness=0.52, bump_strength=0.08, use_wave=True, wave_scale=7.0),
        "wood_door": make_procedural_mat("Mat_WoodDoor", (0.22, 0.13, 0.075, 1.0), roughness=0.55, bump_strength=0.09, use_wave=True, wave_scale=8.0),
        "wall_upper": make_procedural_mat("Mat_WallUpper", (0.20, 0.23, 0.28, 1.0), roughness=0.82, bump_strength=0.06, noise_scale=28.0),
        "wall_lower": make_procedural_mat("Mat_WallLower", (0.13, 0.16, 0.21, 1.0), roughness=0.72, bump_strength=0.04, noise_scale=20.0),
        "wall_hall": make_procedural_mat("Mat_WallHall", (0.09, 0.09, 0.11, 1.0), roughness=0.85, bump_strength=0.05),
        "trim": make_procedural_mat("Mat_Trim", (0.68, 0.66, 0.62, 1.0), roughness=0.55, bump_strength=0.03),
        "mattress": make_procedural_mat("Mat_Mattress", (0.72, 0.72, 0.75, 1.0), roughness=0.85, bump_strength=0.09, noise_scale=40.0),
        "blanket": make_procedural_mat("Mat_Blanket", (0.14, 0.24, 0.36, 1.0), roughness=0.88, bump_strength=0.12, noise_scale=35.0),
        "pillow": make_procedural_mat("Mat_Pillow", (0.80, 0.78, 0.74, 1.0), roughness=0.84, bump_strength=0.08, noise_scale=42.0),
        "rug": make_procedural_mat("Mat_Rug", (0.28, 0.17, 0.15, 1.0), roughness=0.92, bump_strength=0.18, noise_scale=55.0),
        "curtain": make_procedural_mat("Mat_Curtain", (0.18, 0.21, 0.29, 1.0), roughness=0.88, bump_strength=0.10, noise_scale=30.0),
        "poster": make_procedural_mat("Mat_Poster", (0.25, 0.32, 0.42, 1.0), roughness=0.45, bump_strength=0.02),
        "lamp_shade": make_procedural_mat(
            "Mat_LampShade",
            (0.95, 0.78, 0.52, 1.0),
            roughness=0.70,
            bump_strength=0.05,
            emission_color=(1.0, 0.72, 0.38, 1.0),
            emission_strength=1.6,
        ),
        "hallway_glow": make_procedural_mat(
            "Mat_HallwayGlow",
            (1.0, 0.85, 0.62, 1.0),
            roughness=0.4,
            bump_strength=0.0,
            emission_color=(1.0, 0.84, 0.58, 1.0),
            emission_strength=2.2,
        ),
        "metal_chrome": make_procedural_mat("Mat_Chrome", (0.75, 0.77, 0.80, 1.0), roughness=0.28, metallic=0.88, bump_strength=0.02),
        "metal_dark": make_procedural_mat("Mat_MetalDark", (0.12, 0.13, 0.15, 1.0), roughness=0.42, metallic=0.75, bump_strength=0.03),
        "fan_body": make_procedural_mat("Mat_FanBody", (0.22, 0.26, 0.32, 1.0), roughness=0.42, metallic=0.10, bump_strength=0.02),
        "fan_accent": make_procedural_mat("Mat_FanAccent", (0.78, 0.80, 0.83, 1.0), roughness=0.38, metallic=0.15, bump_strength=0.02),
        "fan_blade": make_procedural_mat("Mat_FanBlade", (0.11, 0.36, 0.48, 1.0), roughness=0.35, metallic=0.05, bump_strength=0.02),
        "fan_marker": make_procedural_mat(
            "Mat_FanMarker",
            (0.96, 0.97, 0.98, 1.0),
            roughness=0.30,
            bump_strength=0.01,
            emission_color=(0.95, 0.98, 1.0, 1.0),
            emission_strength=0.35,
        ),
    }

    build_room_architecture(col_arch, mats)
    build_furniture_props(col_furn, mats)
    build_hero_kipas_angin(col_fan, mats)
    build_lighting(col_light)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    render_qa_angles(col_qa)
    print(f"[OK] Saved: {BLEND_OUT}")
    print(f"[OK] QA renders saved in: {QA_DIR}")


if __name__ == "__main__":
    main()
