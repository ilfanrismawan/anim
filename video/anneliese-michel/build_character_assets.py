import bpy
import math
import pathlib

PROJ = pathlib.Path(r"D:\Anim\video\anneliese-michel")
ASSETS_DIR = PROJ / "assets"
QA_DIR = PROJ / "qa"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = eng
        break
    except Exception:
        pass
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.fps = 60
scene.render.fps_base = 1.0
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
try:
    scene.view_settings.view_transform = "AgX"
except Exception:
    pass

world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.04, 0.042, 0.048, 1.0)
    bg.inputs[1].default_value = 0.32

def make_mat(name, color, rough=0.65, metal=0.0, noise_scale=40.0, bump_str=0.06):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if bump_str > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 5.0
        bm = nt.nodes.new("ShaderNodeBump")
        bm.inputs["Strength"].default_value = bump_str
        bm.inputs["Distance"].default_value = 0.003
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bm.inputs["Height"])
        nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True

def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def part_sphere(name, loc, scale, mat, parent, col, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    smooth(o)
    o.parent = parent
    link_to_col(o, col)
    return o

def part_cyl(name, loc, r, d, mat, parent, col, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    smooth(o)
    o.parent = parent
    link_to_col(o, col)
    return o

def part_cone(name, loc, r1, r2, d, mat, parent, col, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    smooth(o)
    o.parent = parent
    link_to_col(o, col)
    return o

def part_box(name, loc, scale, mat, parent, col, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    bev = o.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.004
    bev.segments = 2
    smooth(o)
    o.parent = parent
    link_to_col(o, col)
    return o

def part_torus(name, loc, maj_r, min_r, mat, parent, col, rot=(math.radians(90), 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=28, minor_segments=12,
        major_radius=maj_r, minor_radius=min_r,
        location=loc, rotation=rot
    )
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    smooth(o)
    o.parent = parent
    link_to_col(o, col)
    return o

def build_character(name, x_offset, role="student"):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = (x_offset, 0.0, 0.0)
    col.objects.link(root)

    # Warmer natural skin tone
    m_skin = make_mat(f"{name}_Skin", (0.68, 0.48, 0.36), rough=0.58, bump_str=0.02)
    m_shoe = make_mat(f"{name}_Shoe", (0.05, 0.04, 0.035), rough=0.35, bump_str=0.05)
    m_eye = make_mat("EyeDark", (0.025, 0.025, 0.03), rough=0.12, bump_str=0.0)

    if role == "anneliese":
        h_scale = 0.94
        m_top = make_mat("Anneliese_Top", (0.56, 0.50, 0.44), rough=0.82, bump_str=0.09)
        m_bot = make_mat("Anneliese_Skirt", (0.14, 0.17, 0.24), rough=0.8, bump_str=0.09)
        m_hair = make_mat("Anneliese_Hair", (0.06, 0.038, 0.025), rough=0.5, bump_str=0.08)
    elif role == "pastor":
        h_scale = 1.02
        m_top = make_mat("Pastor_Cassock", (0.035, 0.035, 0.04), rough=0.82, bump_str=0.09)
        m_bot = m_top
        m_hair = make_mat("Pastor_Hair", (0.34, 0.33, 0.32), rough=0.6, bump_str=0.08)
    elif role == "father":
        h_scale = 1.03
        m_top = make_mat("Father_Sweater", (0.28, 0.18, 0.11), rough=0.86, bump_str=0.12)
        m_bot = make_mat("Father_Pants", (0.11, 0.11, 0.12), rough=0.78, bump_str=0.08)
        m_hair = make_mat("Father_Hair", (0.15, 0.11, 0.08), rough=0.58, bump_str=0.08)
    elif role == "doctor":
        h_scale = 1.01
        m_top = make_mat("Doctor_Coat", (0.86, 0.88, 0.9), rough=0.72, bump_str=0.07)
        m_bot = make_mat("Doctor_Pants", (0.14, 0.16, 0.2), rough=0.75, bump_str=0.08)
        m_hair = make_mat("Doctor_Hair", (0.2, 0.18, 0.16), rough=0.58, bump_str=0.08)
    else:  # judge
        h_scale = 1.04
        m_top = make_mat("Judge_Robe", (0.03, 0.03, 0.035), rough=0.8, bump_str=0.09)
        m_bot = m_top
        m_hair = make_mat("Judge_Hair", (0.58, 0.58, 0.58), rough=0.6, bump_str=0.08)

    # Lower body
    if role in ("pastor", "judge"):
        part_cone(f"{name}_RobeLower", (0, 0, 0.52), 0.24, 0.15, 0.92, m_bot, root, col)
    elif role == "anneliese":
        part_cone(f"{name}_Skirt", (0, 0, 0.66), 0.20, 0.13, 0.52, m_bot, root, col)
        for s, dx in (("L", -0.085), ("R", 0.085)):
            part_cyl(f"{name}_Shin_{s}", (dx, 0, 0.24), 0.04, 0.42, m_skin, root, col)
    else:
        for s, dx in (("L", -0.092), ("R", 0.092)):
            part_cyl(f"{name}_Leg_{s}", (dx, 0, 0.46), 0.06, 0.82, m_bot, root, col)

    # Shoes
    for s, dx in (("L", -0.09), ("R", 0.09)):
        part_sphere(f"{name}_Shoe_{s}", (dx, -0.035, 0.045), (0.052, 0.11, 0.045), m_shoe, root, col)

    # Torso & smooth shoulders
    part_cone(f"{name}_Torso", (0, 0, 1.14), 0.145, 0.182, 0.52, m_top, root, col)
    part_sphere(f"{name}_Shoulders", (0, 0, 1.37), (0.215, 0.115, 0.085), m_top, root, col)

    # Visible role-specific garment details (pushed forward in -Y)
    m_white = make_mat("CollarWhite", (0.94, 0.94, 0.94), rough=0.6, bump_str=0.02)
    if role == "pastor":
        part_cyl(f"{name}_Collar", (0, 0, 1.43), 0.066, 0.042, m_white, root, col)
        m_stole = make_mat("Pastor_Stole", (0.38, 0.08, 0.48), rough=0.62, bump_str=0.08)
        part_box(f"{name}_StoleL", (-0.075, -0.175, 1.05), (0.048, 0.014, 0.68), m_stole, root, col, (0.04, 0, 0))
        part_box(f"{name}_StoleR", (0.075, -0.175, 1.05), (0.048, 0.014, 0.68), m_stole, root, col, (0.04, 0, 0))
    elif role == "judge":
        part_box(f"{name}_JudgeBib", (0, -0.185, 1.32), (0.095, 0.014, 0.20), m_white, root, col, (0.06, 0, 0))
    elif role == "doctor":
        m_tie = make_mat("Doctor_Shirt", (0.18, 0.32, 0.52), rough=0.7, bump_str=0.04)
        part_box(f"{name}_ShirtV", (0, -0.175, 1.28), (0.095, 0.014, 0.24), m_tie, root, col, (0.05, 0, 0))
        m_glass = make_mat("GlassesFrame", (0.12, 0.12, 0.14), rough=0.22, metal=0.88, bump_str=0.0)
        part_torus(f"{name}_GlassL", (-0.04, -0.118, 1.595), 0.024, 0.004, m_glass, root, col)
        part_torus(f"{name}_GlassR", (0.04, -0.118, 1.595), 0.024, 0.004, m_glass, root, col)
        part_box(f"{name}_GlassBridge", (0.0, -0.118, 1.595), (0.032, 0.006, 0.006), m_glass, root, col)

    # Capsule-style connected arms (shoulder joint -> upper arm -> elbow joint -> forearm -> hand)
    for s, side in (("L", -1), ("R", 1)):
        part_sphere(f"{name}_ShJoint_{s}", (side * 0.195, 0, 1.355), (0.058, 0.058, 0.058), m_top, root, col)
        part_cyl(f"{name}_UpperArm_{s}", (side * 0.215, 0, 1.21), 0.048, 0.28, m_top, root, col, (0, side * 0.10, 0))
        part_sphere(f"{name}_ElbJoint_{s}", (side * 0.23, -0.008, 1.07), (0.046, 0.046, 0.046), m_top, root, col)
        part_cyl(f"{name}_ForeArm_{s}", (side * 0.238, -0.025, 0.94), 0.041, 0.25, m_top, root, col, (0.12, side * 0.04, 0))
        part_sphere(f"{name}_Hand_{s}", (side * 0.242, -0.042, 0.80), (0.035, 0.044, 0.054), m_skin, root, col)

    # Neck & Head
    part_cyl(f"{name}_Neck", (0, 0, 1.44), 0.052, 0.10, m_skin, root, col)
    part_sphere(f"{name}_Head", (0, 0, 1.58), (0.105, 0.115, 0.128), m_skin, root, col)
    part_sphere(f"{name}_EyeL", (-0.038, -0.102, 1.595), (0.011, 0.008, 0.011), m_eye, root, col)
    part_sphere(f"{name}_EyeR", (0.038, -0.102, 1.595), (0.011, 0.008, 0.011), m_eye, root, col)
    part_sphere(f"{name}_Nose", (0, -0.116, 1.568), (0.014, 0.018, 0.022), m_skin, root, col)

    # Hair
    if role == "anneliese":
        part_sphere(f"{name}_HairTop", (0, 0.015, 1.62), (0.116, 0.125, 0.118), m_hair, root, col)
        part_cyl(f"{name}_HairBack", (0, 0.055, 1.48), 0.115, 0.26, m_hair, root, col, scale=(1.0, 0.72, 1.0))
        part_sphere(f"{name}_HairSideL", (-0.095, -0.01, 1.51), (0.038, 0.065, 0.13), m_hair, root, col)
        part_sphere(f"{name}_HairSideR", (0.095, -0.01, 1.51), (0.038, 0.065, 0.13), m_hair, root, col)
    else:
        part_sphere(f"{name}_HairCap", (0, 0.015, 1.635), (0.112, 0.12, 0.095), m_hair, root, col)

    root.scale = (h_scale, h_scale, h_scale)
    return root

build_character("Char_Anneliese", -1.4, "anneliese")
build_character("Char_Pastor",    -0.7, "pastor")
build_character("Char_Ayah",       0.0, "father")
build_character("Char_Dokter",     0.7, "doctor")
build_character("Char_Hakim",      1.4, "judge")

m_floor = make_mat("StudioFloor", (0.12, 0.12, 0.13), rough=0.65, bump_str=0.04)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.05))
fl = bpy.context.active_object
fl.name = "PreviewFloor"
fl.scale = (8, 5, 0.1)
fl.data.materials.append(m_floor)

for lname, loc, energy, col, rot in (
    ("Key", (1.2, -3.2, 2.8), 360, (1.0, 0.94, 0.86), (math.radians(58), 0, math.radians(18))),
    ("Fill", (-2.2, -2.5, 2.0), 150, (0.72, 0.84, 1.0), (math.radians(62), 0, math.radians(-35))),
    ("Rim", (0.0, 2.2, 2.6), 240, (1.0, 0.88, 0.72), (math.radians(-58), 0, 0)),
):
    ld = bpy.data.lights.new(lname, "AREA")
    ld.energy = energy
    ld.color = col
    ld.size = 1.6
    lo = bpy.data.objects.new(lname, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = rot

cam_d = bpy.data.cameras.new("Cam")
cam_d.lens = 45
cam = bpy.data.objects.new("Cam", cam_d)
scene.collection.objects.link(cam)
cam.location = (0, -4.3, 1.15)
cam.rotation_euler = (math.radians(87), 0, 0)
scene.camera = cam

lib_path = ASSETS_DIR / "characters_library.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(lib_path))
print(f"[OK v2] Library karakter tersimpan: {lib_path}")

scene.render.filepath = str(QA_DIR / "character_lineup.png")
bpy.ops.render.render(write_still=True)
print(f"[OK v2] Preview lineup tersimpan: {QA_DIR / 'character_lineup.png'}")
