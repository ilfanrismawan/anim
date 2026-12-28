import bpy
import math
import pathlib

PROJ = pathlib.Path(r"D:\Anim\video\anneliese-michel")
SHOTS_DIR = PROJ / "shots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)

SHOT_FRAMES = {
    "S01": 480,   "S02": 438,   "S03": 636,   "S04": 330,
    "S05": 444,   "S06": 336,   "S07": 336,   "S08": 328,
    "S09": 482,   "S10": 555,   "S11": 444,   "S12": 184,
    "S13": 623,   "S14": 366,   "S15": 697,   "S16": 815,
    "S17": 810,   "S18": 708,   "S19": 678,   "S20": 684,
    "S21": 546,   "S22": 381,   "S23": 831,   "S24": 481,
}

def reset_scene(frame_end, bg_color=(0.015, 0.015, 0.018), bg_strength=0.06):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            pass
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = frame_end
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_color, 1.0)
        bg.inputs[1].default_value = bg_strength
    return scene

def make_mat(name, color=(0.5, 0.5, 0.5), rough=0.45, metal=0.0,
             emit=None, emit_str=0.0, noise_scale=32.0, bump_str=0.12,
             wave_dir="X", wave_scale=12.0, ao_mix=0.35,
             trans=0.0, ior=1.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if trans > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = trans
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")

    # Ambient Occlusion in crevices so edges & joints look grounded
    if ao_mix > 0.0 and emit is None and trans == 0.0:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.25
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = ao_mix
        mix_ao.inputs[6].default_value = (*color, 1.0)
        nt.links.new(ao.outputs["Color"], mix_ao.inputs[7])
        nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    if bump_str > 0.0:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 8.0
        noise.inputs["Roughness"].default_value = 0.65

        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = wave_dir
        wave.inputs["Scale"].default_value = wave_scale
        wave.inputs["Distortion"].default_value = 4.5
        wave.inputs["Detail"].default_value = 5.0

        mix_h = nt.nodes.new("ShaderNodeMix")
        mix_h.data_type = "FLOAT"
        mix_h.inputs["Factor"].default_value = 0.45
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], mix_h.inputs[2])
        nt.links.new(wave.outputs["Fac"], mix_h.inputs[3])

        map_r = nt.nodes.new("ShaderNodeMapRange")
        map_r.inputs["From Min"].default_value = 0.2
        map_r.inputs["From Max"].default_value = 0.8
        map_r.inputs["To Min"].default_value = max(0.04, rough - 0.14)
        map_r.inputs["To Max"].default_value = min(0.96, rough + 0.16)
        nt.links.new(mix_h.outputs[0], map_r.inputs["Value"])
        nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.005
        nt.links.new(mix_h.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat

def smooth_obj(obj, bevel_w=0.0):
    if obj.type != "MESH":
        return
    if bevel_w > 0.0:
        bev = obj.modifiers.new(name="Bevel", type="BEVEL")
        bev.width = bevel_w
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(32)
    for p in obj.data.polygons:
        p.use_smooth = True

def add_box(name, loc, scale, mat, rot=(0, 0, 0), bevel_w=0.004):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    smooth_obj(obj, bevel_w=bevel_w)
    return obj

def add_cyl(name, loc, radius, depth, mat, rot=(0, 0, 0), verts=36, smooth=True, bevel_w=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    if smooth or bevel_w > 0.0:
        smooth_obj(obj, bevel_w=bevel_w)
    return obj

def add_sphere(name, loc, radius, mat, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, radius=radius, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    smooth_obj(obj)
    return obj

def add_ico(name, loc, radius, mat, scale=(1, 1, 1), rot=(0, 0, 0), subsurf=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    if subsurf:
        m = obj.modifiers.new(name="Subsurf", type="SUBSURF")
        m.levels = 1
        m.render_levels = 1
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

def add_text(name, body, loc, size, mat, rot=(math.radians(90), 0, 0), line_space=1.35):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.body = body
    obj.data.size = size
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.space_line = line_space
    obj.data.extrude = 0.001
    obj.data.materials.append(mat)
    return obj

def add_light(name, ltype, loc, energy, color=(1, 1, 1), rot=(0, 0, 0), size=0.65):
    ldata = bpy.data.lights.new(name=name, type=ltype)
    ldata.energy = energy
    ldata.color = color
    if ltype == "AREA":
        ldata.size = size
    elif ltype == "SPOT":
        ldata.spot_size = math.radians(56)
        ldata.spot_blend = 0.55
    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = loc
    lobj.rotation_euler = rot
    return lobj

def setup_camera(loc_a, loc_b, tgt_a, tgt_b, frame_end, lens=36.0):
    tgt = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(tgt)
    tgt.location = tgt_a
    tgt.keyframe_insert("location", frame=1)
    tgt.location = tgt_b
    tgt.keyframe_insert("location", frame=frame_end)

    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = lens
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = loc_a
    cam.keyframe_insert("location", frame=1)
    cam.location = loc_b
    cam.keyframe_insert("location", frame=frame_end)

    c = cam.constraints.new(type="TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, tgt

def build_room_base(wall_col=(0.075, 0.07, 0.064), floor_col=(0.075, 0.048, 0.028), trim_col=(0.055, 0.036, 0.02)):
    m_floor = make_mat("FloorWood", floor_col, rough=0.58, noise_scale=22.0, bump_str=0.16, wave_dir="Y", wave_scale=18.0)
    m_wall = make_mat("WallPlaster", wall_col, rough=0.84, noise_scale=55.0, bump_str=0.09, wave_dir="X", wave_scale=8.0)
    m_trim = make_mat("WainscotWood", trim_col, rough=0.48, noise_scale=24.0, bump_str=0.12, wave_dir="X", wave_scale=14.0)

    add_box("Floor", (0, 0, -0.05), (9, 9, 0.1), m_floor, bevel_w=0.0)
    # Plank seams across floor
    for py in (-1.2, -0.6, 0.0, 0.6, 1.2, 1.8):
        add_box(f"FloorSeam_{py}", (0, py, 0.001), (8.5, 0.008, 0.002), m_trim, bevel_w=0.0)

    add_box("BackWall", (0, 2.6, 2.2), (9, 0.14, 4.6), m_wall, bevel_w=0.0)
    add_box("LeftWall", (-2.6, 0, 2.2), (0.14, 9, 4.6), m_wall, bevel_w=0.0)

    # Wainscoting & vertical wall pilasters so background has architectural depth
    add_box("BaseboardBack", (0, 2.51, 0.07), (8.8, 0.04, 0.14), m_trim)
    add_box("DadoRailBack", (0, 2.51, 1.05), (8.8, 0.045, 0.05), m_trim)
    add_box("WainscotPanel", (0, 2.525, 0.54), (8.8, 0.02, 0.92), m_trim, bevel_w=0.0)
    for px in (-1.8, -0.9, 0.0, 0.9, 1.8):
        add_box(f"WallPilaster_{px}", (px, 2.515, 1.85), (0.06, 0.035, 1.55), m_trim)

def build_table(z_top=0.8, col=(0.16, 0.095, 0.052)):
    m_wood = make_mat("WoodTable", col, rough=0.48, noise_scale=18.0, bump_str=0.14, wave_dir="X", wave_scale=16.0)
    m_edge = make_mat("WoodTrim", (col[0]*0.72, col[1]*0.72, col[2]*0.72), rough=0.55, noise_scale=24.0, bump_str=0.1, wave_dir="X", wave_scale=14.0)
    add_box("TableTop", (0, 0, z_top - 0.025), (1.85, 1.05, 0.05), m_wood, bevel_w=0.006)
    add_box("TableApron", (0, 0, z_top - 0.075), (1.72, 0.92, 0.05), m_edge, bevel_w=0.004)
    for x in (-0.76, 0.76):
        for y in (-0.38, 0.38):
            add_box(f"Leg_{x}_{y}", (x, y, (z_top - 0.05) / 2), (0.07, 0.07, z_top - 0.05), m_edge, bevel_w=0.005)
    return m_wood

def build_cassette_deck(origin=(0, 0, 0.8), frame_end=480, spin_speed=22.0, stop_at_end=False):
    ox, oy, oz = origin
    m_body = make_mat("DeckBody", (0.06, 0.064, 0.072), rough=0.36, metal=0.42, noise_scale=65.0, bump_str=0.06, wave_dir="X", wave_scale=30.0)
    m_trim = make_mat("DeckTrim", (0.52, 0.54, 0.58), rough=0.22, metal=0.92, noise_scale=85.0, bump_str=0.04, wave_dir="X", wave_scale=45.0)
    m_tape = make_mat("TapeShell", (0.05, 0.045, 0.04), rough=0.28, noise_scale=55.0, bump_str=0.05)
    m_lbl = make_mat("TapeLbl", (0.88, 0.82, 0.66), rough=0.72, noise_scale=45.0, bump_str=0.06)
    m_red = make_mat("RecLED", (1.0, 0.04, 0.02), emit=(1.0, 0.08, 0.04), emit_str=12.0, ao_mix=0.0, bump_str=0.0)
    m_vu = make_mat("VUGlow", (1.0, 0.8, 0.35), emit=(1.0, 0.76, 0.32), emit_str=3.0, ao_mix=0.0, bump_str=0.0)
    m_dark_bar = make_mat("VUBarDark", (0.12, 0.1, 0.08), rough=0.4, bump_str=0.0)

    add_box("DeckCase", (ox, oy, oz + 0.055), (0.5, 0.34, 0.11), m_body, bevel_w=0.008)
    add_box("DeckPlate", (ox, oy + 0.01, oz + 0.115), (0.45, 0.23, 0.01), m_trim, bevel_w=0.003)
    # Cassette well & shell
    add_box("TapeWell", (ox - 0.03, oy + 0.02, oz + 0.122), (0.26, 0.17, 0.008), m_body, bevel_w=0.002)
    add_box("Cassette", (ox - 0.03, oy + 0.02, oz + 0.132), (0.24, 0.15, 0.02), m_tape, bevel_w=0.003)
    add_box("CassetteLbl", (ox - 0.03, oy + 0.055, oz + 0.143), (0.20, 0.045, 0.004), m_lbl, bevel_w=0.001)
    # 5 mechanical buttons with cap detail
    for i in range(5):
        bx = ox - 0.16 + i * 0.055
        add_box(f"Btn_{i}", (bx, oy - 0.125, oz + 0.118), (0.042, 0.038, 0.016), m_trim, bevel_w=0.003)
        add_box(f"BtnCap_{i}", (bx, oy - 0.125, oz + 0.127), (0.034, 0.028, 0.004), m_body, bevel_w=0.001)
    # VU meter with ticks + REC LED
    add_box("VUMeter", (ox + 0.155, oy + 0.03, oz + 0.123), (0.09, 0.058, 0.008), m_vu, bevel_w=0.002)
    for t in range(-2, 3):
        add_box(f"VUTick_{t}", (ox + 0.155 + t * 0.015, oy + 0.035, oz + 0.128), (0.003, 0.022, 0.002), m_dark_bar, bevel_w=0.0)
    add_cyl("RecLED", (ox + 0.155, oy - 0.048, oz + 0.125), 0.013, 0.012, m_red)

    for side, dx in (("L", -0.085), ("R", 0.025)):
        r = add_cyl(f"Reel_{side}", (ox + dx, oy + 0.01, oz + 0.145), 0.03, 0.01, m_trim, verts=12, smooth=False, bevel_w=0.002)
        r.rotation_euler = (0, 0, 0)
        r.keyframe_insert("rotation_euler", frame=1)
        if stop_at_end:
            mid = max(2, int(frame_end * 0.78))
            r.rotation_euler = (0, 0, spin_speed * 0.85)
            r.keyframe_insert("rotation_euler", frame=mid)
            r.rotation_euler = (0, 0, spin_speed * 0.9)
            r.keyframe_insert("rotation_euler", frame=frame_end)
        else:
            r.rotation_euler = (0, 0, spin_speed)
            r.keyframe_insert("rotation_euler", frame=frame_end)

def build_gavel(origin=(0, 0, 0.8), rot_z=0.35):
    ox, oy, oz = origin
    m_wood = make_mat("GavelWood", (0.24, 0.11, 0.048), rough=0.28, noise_scale=24.0, bump_str=0.11, wave_dir="X", wave_scale=18.0)
    m_brass = make_mat("GavelBrass", (0.85, 0.68, 0.28), rough=0.2, metal=0.92, noise_scale=60.0, bump_str=0.03)
    add_cyl("GavelHead", (ox, oy - 0.04, oz + 0.042), 0.036, 0.13, m_wood, (0, math.radians(90), rot_z), bevel_w=0.003)
    add_cyl("GavelBandL", (ox - math.cos(rot_z)*0.035, oy - 0.04 - math.sin(rot_z)*0.035, oz + 0.042), 0.038, 0.014, m_brass, (0, math.radians(90), rot_z))
    add_cyl("GavelBandR", (ox + math.cos(rot_z)*0.035, oy - 0.04 + math.sin(rot_z)*0.035, oz + 0.042), 0.038, 0.014, m_brass, (0, math.radians(90), rot_z))
    hx = ox + math.sin(rot_z) * 0.13
    hy = oy - 0.04 - math.cos(rot_z) * 0.13
    add_cyl("GavelHandle", (hx, hy, oz + 0.042), 0.014, 0.26, m_wood, (math.radians(90), 0, rot_z), bevel_w=0.002)

def build_human_silhouette(name_prefix, loc, height=1.35, mat=None, crouch=False):
    if mat is None:
        mat = make_mat("SilMat", (0.015, 0.015, 0.02), rough=0.92, bump_str=0.0)
    x, y, z = loc
    scale_z = 0.72 if crouch else 1.0
    torso_z = z + height * 0.34 * scale_z
    add_sphere(f"{name_prefix}_Torso", (x, y, torso_z), 0.15, mat, scale=(1.15, 0.58, 1.55 * scale_z))
    add_sphere(f"{name_prefix}_ArmL", (x - 0.21, y, torso_z + 0.02), 0.055, mat, scale=(0.8, 0.9, 3.2 * scale_z), rot=(0, 0.18, 0))
    add_sphere(f"{name_prefix}_ArmR", (x + 0.21, y, torso_z + 0.02), 0.055, mat, scale=(0.8, 0.9, 3.2 * scale_z), rot=(0, -0.18, 0))
    head_z = z + height * (0.56 if crouch else 0.68)
    head_tilt = (0.35, 0, 0) if crouch else (0, 0, 0)
    add_sphere(f"{name_prefix}_Head", (x, y - (0.03 if crouch else 0.0), head_z), 0.095, mat, scale=(0.88, 0.96, 1.08), rot=head_tilt)

def build_shot(sid, f_end):
    if sid == "S12":
        reset_scene(f_end, bg_color=(0.56, 0.76, 0.96), bg_strength=1.6)
    else:
        reset_scene(f_end, bg_color=(0.015, 0.015, 0.018), bg_strength=0.06)

    build_room_base()

    if sid == "S01":
        build_table(0.8)
        build_cassette_deck((0, 0, 0.8), f_end, spin_speed=24.0)
        m_curt = make_mat("Drape", (0.16, 0.14, 0.13), rough=0.85, noise_scale=35.0, bump_str=0.16, wave_dir="Y", wave_scale=22.0)
        for i in range(6):
            add_box(f"CurtFold_{i}", (-0.65 + i * 0.06, 2.46, 1.55), (0.045, 0.06, 2.3), m_curt)
        l = add_light("Key", "SPOT", (0.35, -0.75, 1.85), 120, (1.0, 0.78, 0.52), (math.radians(24), math.radians(10), 0))
        add_light("RimLeft", "AREA", (-1.1, -0.2, 1.45), 35, (0.55, 0.68, 0.92), (math.radians(60), 0, math.radians(-55)), size=0.8)
        for f, e in ((1, 120), (90, 35), (108, 120), (260, 48), (278, 120), (f_end, 95)):
            l.data.energy = e
            l.data.keyframe_insert("energy", frame=f)
        setup_camera((0.0, -0.82, 1.38), (0.04, -0.58, 1.24), (0, 0, 0.92), (0, 0, 0.92), f_end, lens=36)

    elif sid == "S02":
        build_table(0.8, (0.14, 0.085, 0.05))
        m_folder = make_mat("Folder", (0.58, 0.47, 0.32), rough=0.78, noise_scale=38.0, bump_str=0.12, wave_dir="X", wave_scale=12.0)
        m_paper = make_mat("Paper", (0.9, 0.87, 0.8), rough=0.82, noise_scale=55.0, bump_str=0.09, wave_dir="X", wave_scale=20.0)
        m_ink = make_mat("Ink", (0.05, 0.05, 0.05), rough=0.9, ao_mix=0.0, bump_str=0.0)
        m_pen = make_mat("PenMetal", (0.72, 0.72, 0.75), rough=0.22, metal=0.92, bump_str=0.03)
        add_box("ArchiveMap", (0, 0.02, 0.812), (0.45, 0.53, 0.022), m_folder, (0, 0, -0.06))
        add_box("MapTab", (-0.12, 0.295, 0.818), (0.14, 0.045, 0.014), m_folder, (0, 0, -0.06))
        add_box("PaperSlip", (0.04, 0.03, 0.826), (0.37, 0.45, 0.005), m_paper, (0, 0, 0.04))
        add_text("MapTxt", "KLINGENBERG\n1968", (0.02, 0.02, 0.831), 0.04, m_ink, (0, 0, 0.04))
        add_cyl("PenBody", (0.24, -0.14, 0.812), 0.007, 0.18, m_pen, (0, math.radians(90), 0.55))
        add_light("RainKey", "AREA", (-0.8, 1.2, 2.0), 135, (0.48, 0.65, 0.95), (math.radians(52), 0, math.radians(-20)), size=1.2)
        add_light("WarmFill", "POINT", (0.5, -0.6, 1.3), 28, (1.0, 0.82, 0.58))
        setup_camera((-0.2, -0.95, 1.52), (0.05, -0.62, 1.32), (0, 0, 0.82), (0, 0, 0.82), f_end, lens=36)

    elif sid == "S03":
        build_table(0.8)
        m_amber = make_mat("AmberGlass", (0.38, 0.15, 0.02), rough=0.14, trans=0.4, ior=1.51, bump_str=0.02)
        m_cap = make_mat("CapWhite", (0.9, 0.88, 0.84), rough=0.38, noise_scale=65.0, bump_str=0.05)
        m_lbl = make_mat("Label", (0.92, 0.9, 0.84), rough=0.72, noise_scale=45.0, bump_str=0.04)
        m_txt = make_mat("TxtDark", (0.04, 0.04, 0.04), rough=0.9, ao_mix=0.0, bump_str=0.0)
        m_eeg = make_mat("EEGPad", (0.07, 0.13, 0.11), rough=0.35, bump_str=0.05)
        m_trace = make_mat("EEGTrace", (0.2, 0.98, 0.65), emit=(0.2, 0.98, 0.65), emit_str=5.0, ao_mix=0.0, bump_str=0.0)
        for dx, title in ((-0.12, "DILANTIN"), (0.12, "TEGRETOL")):
            add_cyl(f"Bottle_{title}", (dx, 0.04, 0.885), 0.048, 0.17, m_amber)
            add_cyl(f"Neck_{title}", (dx, 0.04, 0.985), 0.035, 0.03, m_amber)
            add_cyl(f"Cap_{title}", (dx, 0.04, 1.015), 0.04, 0.035, m_cap)
            add_cyl(f"CapRing_{title}", (dx, 0.04, 0.998), 0.042, 0.006, m_lbl)
            add_cyl(f"Lbl_{title}", (dx, 0.04, 0.885), 0.05, 0.085, m_lbl)
            add_box(f"Tag_{title}", (dx, -0.012, 0.885), (0.084, 0.004, 0.046), m_lbl, bevel_w=0.001)
            add_text(f"Txt_{title}", title, (dx, -0.016, 0.885), 0.014, m_txt)
        add_box("EEGStrip", (0.0, -0.18, 0.808), (0.4, 0.12, 0.012), m_eeg, bevel_w=0.002)
        for i in range(15):
            px = -0.17 + i * 0.024
            py = -0.18 + (0.036 if i % 2 == 0 else -0.036)
            add_box(f"Spike_{i}", (px, py, 0.816), (0.02, 0.007, 0.005), m_trace, bevel_w=0.0)
        add_light("DeskLamp", "AREA", (0.0, -0.7, 1.6), 85, (1.0, 0.84, 0.62), (math.radians(35), 0, 0), size=0.85)
        setup_camera((0.0, -0.9, 1.18), (0.0, -0.65, 1.06), (0, -0.04, 0.9), (0, -0.04, 0.9), f_end, lens=38)

    elif sid == "S04":
        build_table(0.8)
        m_b1 = make_mat("BookBlue", (0.15, 0.22, 0.34), rough=0.7, noise_scale=38.0, bump_str=0.09)
        m_b2 = make_mat("BookRed", (0.35, 0.13, 0.11), rough=0.7, noise_scale=38.0, bump_str=0.09)
        m_page = make_mat("PageCream", (0.9, 0.88, 0.82), rough=0.78, noise_scale=50.0, bump_str=0.06)
        m_lamp = make_mat("LampMetal", (0.28, 0.28, 0.32), rough=0.28, metal=0.88, bump_str=0.04)
        m_bulb = make_mat("Bulb", (1.0, 0.86, 0.56), emit=(1.0, 0.82, 0.45), emit_str=7.0, ao_mix=0.0, bump_str=0.0)
        add_box("Book1", (-0.12, 0.0, 0.825), (0.24, 0.32, 0.045), m_b1, (0, 0, 0.15))
        add_box("Book1Pages", (-0.12, -0.005, 0.825), (0.225, 0.305, 0.036), m_page, (0, 0, 0.15))
        add_box("Book2", (-0.10, 0.02, 0.865), (0.21, 0.28, 0.035), m_b2, (0, 0, -0.08))
        add_cyl("LampBase", (0.2, 0.08, 0.815), 0.078, 0.03, m_lamp)
        add_cyl("LampStem", (0.2, 0.08, 1.02), 0.012, 0.4, m_lamp)
        add_cyl("LampShade", (0.14, 0.02, 1.22), 0.092, 0.125, m_lamp, (math.radians(20), math.radians(-25), 0))
        add_sphere("LampBulb", (0.14, 0.02, 1.17), 0.03, m_bulb)
        l_warm = add_light("StudyLamp", "POINT", (0.14, -0.05, 1.12), 75, (1.0, 0.78, 0.48))
        l_warm.data.keyframe_insert("energy", frame=1)
        l_warm.data.energy = 75
        l_warm.data.keyframe_insert("energy", frame=int(f_end * 0.35))
        l_warm.data.energy = 0.0
        l_warm.data.keyframe_insert("energy", frame=int(f_end * 0.45))
        add_light("MoonBlue", "AREA", (-1.4, 0.6, 2.0), 85, (0.35, 0.52, 0.88), (math.radians(52), 0, math.radians(-50)), size=1.4)
        setup_camera((0.08, -1.05, 1.32), (-0.08, -0.78, 1.22), (0.02, 0.05, 0.98), (0.02, 0.1, 1.02), f_end, lens=35)

    elif sid == "S05":
        # Vertical tall ornate mirror frame + eerie face silhouettes
        m_mirror = make_mat("MirrorGlass", (0.14, 0.18, 0.22), rough=0.16, metal=0.68, noise_scale=50.0, bump_str=0.1)
        m_frame = make_mat("MirrorFrame", (0.16, 0.09, 0.045), rough=0.45, noise_scale=24.0, bump_str=0.12)
        m_ghost = make_mat("GhostFace", (0.02, 0.02, 0.025), rough=0.92, bump_str=0.0)
        add_box("MirrorFrame", (0, 2.48, 1.52), (0.86, 0.06, 1.56), m_frame)
        add_box("MirrorPane", (0, 2.45, 1.52), (0.74, 0.03, 1.44), m_mirror)
        for fx, fy, fz, sc in ((-0.14, 2.43, 1.68, 0.78), (0.15, 2.43, 1.38, 0.66)):
            add_sphere(f"Face_{fx}", (fx, fy, fz), 0.11, m_ghost, scale=(0.86 * sc, 0.42 * sc, 1.16 * sc))
            add_sphere(f"EyeL_{fx}", (fx - 0.035 * sc, fy - 0.032, fz + 0.025 * sc), 0.018 * sc, m_ghost)
            add_sphere(f"EyeR_{fx}", (fx + 0.035 * sc, fy - 0.032, fz + 0.025 * sc), 0.018 * sc, m_ghost)
        add_light("EerieSide", "SPOT", (-1.1, 0.8, 2.1), 160, (0.48, 0.64, 0.96), (math.radians(52), 0, math.radians(-35)))
        setup_camera((0.0, -0.25, 1.48), (0.0, -0.78, 1.54), (0, 2.45, 1.52), (0, 2.45, 1.52), f_end, lens=35)

    elif sid == "S06":
        m_cross = make_mat("CrossWood", (0.19, 0.11, 0.055), rough=0.54, noise_scale=26.0, bump_str=0.12)
        m_door = make_mat("ChurchDoor", (0.13, 0.075, 0.042), rough=0.6, noise_scale=22.0, bump_str=0.14)
        m_iron = make_mat("IronTrim", (0.22, 0.22, 0.25), rough=0.38, metal=0.88, bump_str=0.05)
        add_box("DoorPanel", (0.45, 2.48, 1.45), (1.35, 0.08, 2.65), m_door, (0, 0, -0.18))
        add_box("DoorRecess", (0.45, 2.44, 1.45), (0.95, 0.02, 2.1), m_door, (0, 0, -0.18), bevel_w=0.01)
        add_box("CrossV", (-0.18, 2.38, 1.52), (0.10, 0.05, 0.95), m_cross)
        add_box("CrossH", (-0.18, 2.38, 1.68), (0.56, 0.05, 0.10), m_cross)
        add_box("HandleBar", (-0.05, 2.35, 1.15), (0.04, 0.05, 0.24), m_iron)
        add_light("ChurchBeam", "SPOT", (0.2, -0.5, 2.5), 195, (0.72, 0.8, 0.96), (math.radians(55), 0, math.radians(10)))
        setup_camera((0.0, 0.55, 1.32), (0.0, -0.85, 1.25), (0, 2.4, 1.48), (0, 2.4, 1.45), f_end, lens=32)

    elif sid == "S07":
        build_table(0.85, (0.11, 0.065, 0.038))
        m_coal = make_mat("CoalMat", (0.025, 0.025, 0.028), rough=0.88, noise_scale=60.0, bump_str=0.28)
        m_cloth = make_mat("TornCloth", (0.42, 0.4, 0.42), rough=0.88, noise_scale=50.0, bump_str=0.2)
        for idx, (cx, cy, r) in enumerate(((-0.18, -0.05, 0.048), (0.05, 0.06, 0.04), (0.18, -0.02, 0.052), (-0.05, 0.15, 0.036), (0.1, -0.14, 0.034))):
            add_ico(f"Coal_{idx}", (cx, cy, r * 0.65), r, m_coal, scale=(1.2, 0.85, 0.65), rot=(0.4, 0.5 * idx, 0.8))
        for j, (rx, ry, rotz) in enumerate(((-0.24, 0.12, 0.4), (0.22, 0.14, -0.5), (0.02, -0.22, 0.9))):
            add_box(f"ClothStrip_{j}", (rx, ry, 0.012), (0.18, 0.035, 0.012), m_cloth, (0, 0, rotz))
        add_light("LowKey", "AREA", (1.0, -0.8, 0.65), 70, (0.62, 0.72, 0.9), (math.radians(78), 0, math.radians(38)), size=0.9)
        setup_camera((0.0, -1.42, 0.38), (0.08, -0.98, 0.32), (0, 0.1, 0.22), (0, 0.05, 0.12), f_end, lens=30)

    elif sid == "S08":
        build_table(0.85, (0.11, 0.065, 0.038))
        m_sil = make_mat("CrouchSil", (0.018, 0.018, 0.022), rough=0.92, bump_str=0.0)
        build_human_silhouette("UnderSil", (0.05, 0.22, 0.0), height=0.88, mat=m_sil, crouch=True)
        add_light("UnderGlow", "AREA", (0.8, -0.9, 0.55), 60, (0.58, 0.68, 0.9), (math.radians(78), 0, math.radians(35)), size=0.85)
        setup_camera((-0.15, -1.55, 0.34), (0.12, -1.15, 0.3), (0, 0.15, 0.28), (0.02, 0.15, 0.25), f_end, lens=28)

    elif sid == "S09":
        build_table(0.8)
        m_amber = make_mat("Amber", (0.38, 0.15, 0.025), rough=0.16, trans=0.35, ior=1.5, bump_str=0.02)
        m_cap = make_mat("Cap", (0.88, 0.86, 0.8), rough=0.42, bump_str=0.04)
        for i in range(4):
            bx = -0.28 + i * 0.095
            add_cyl(f"EmptyBottle_{i}", (bx, 0.16, 0.87), 0.036, 0.14, m_amber)
            add_cyl(f"EmptyCap_{i}", (bx, 0.16, 0.955), 0.028, 0.025, m_cap)
        m_cal = make_mat("CalPaper", (0.9, 0.87, 0.8), rough=0.82, noise_scale=48.0, bump_str=0.07)
        m_red = make_mat("CalRed", (0.65, 0.08, 0.06), rough=0.68, bump_str=0.04)
        m_ink = make_mat("CalInk", (0.07, 0.06, 0.06), rough=0.9, ao_mix=0.0, bump_str=0.0)
        add_box("CalCard", (0.06, -0.05, 0.94), (0.28, 0.02, 0.28), m_cal, (math.radians(-10), 0, 0))
        add_box("CalTop", (0.06, -0.062, 1.045), (0.28, 0.008, 0.055), m_red, (math.radians(-10), 0, 0))
        add_text("CalTxt", "SEPT\n1975", (0.06, -0.065, 0.92), 0.05, m_ink, (math.radians(80), 0, 0))
        add_light("CandleWarm", "AREA", (0.0, -0.85, 1.35), 65, (1.0, 0.76, 0.45), (math.radians(65), 0, 0), size=0.9)
        setup_camera((-0.08, -0.95, 1.12), (0.04, -0.68, 1.02), (0.02, 0.0, 0.92), (0.05, -0.05, 0.93), f_end, lens=38)

    elif sid == "S10":
        build_table(0.8)
        m_book = make_mat("RitualBook", (0.08, 0.05, 0.05), rough=0.52, noise_scale=32.0, bump_str=0.11)
        m_gold = make_mat("GoldBright", (1.0, 0.86, 0.38), rough=0.2, metal=0.88, emit=(1.0, 0.82, 0.35), emit_str=0.85, ao_mix=0.0, bump_str=0.02)
        m_paper = make_mat("Letter", (0.9, 0.85, 0.72), rough=0.82, noise_scale=48.0, bump_str=0.07)
        m_seal = make_mat("WaxSeal", (0.68, 0.04, 0.03), rough=0.24, noise_scale=55.0, bump_str=0.09)
        m_ink = make_mat("Ink", (0.1, 0.09, 0.08), rough=0.9, ao_mix=0.0, bump_str=0.0)
        add_box("RitualeBook", (0.0, 0.18, 0.835), (0.35, 0.26, 0.065), m_book)
        add_text("RitualeTxt", "RITUALE\nROMANUM", (0.0, 0.18, 0.872), 0.032, m_gold, (0, 0, 0))
        add_box("PermitLetter", (0.0, -0.14, 0.806), (0.33, 0.28, 0.008), m_paper)
        add_text("PermitTxt", "WURZBURG\nSEPT 1975", (0.0, -0.10, 0.812), 0.025, m_ink, (0, 0, 0))
        add_cyl("WaxSeal", (0.08, -0.22, 0.814), 0.028, 0.008, m_seal)
        add_light("ParishKey", "SPOT", (0.0, -0.5, 2.0), 120, (1.0, 0.82, 0.54), (math.radians(15), 0, 0))
        setup_camera((0.0, -0.92, 1.62), (0.0, -0.62, 1.42), (0, 0.02, 0.82), (0, 0.02, 0.82), f_end, lens=36)

    elif sid == "S11":
        build_table(0.8)
        build_cassette_deck((0.0, -0.06, 0.8), f_end, spin_speed=32.0)
        m_tape = make_mat("StackTape", (0.18, 0.14, 0.12), rough=0.48, noise_scale=38.0, bump_str=0.08)
        for i in range(7):
            add_box(f"TapeStack_{i}", (-0.12, 0.24, 0.815 + i * 0.025), (0.2, 0.13, 0.022), m_tape, (0, 0, 0.05 * (i % 3 - 1)))
        add_light("RedRim", "POINT", (0.35, -0.3, 1.15), 30, (1.0, 0.15, 0.1))
        add_light("TopKey", "AREA", (0.0, -0.5, 1.8), 85, (0.95, 0.86, 0.72), (math.radians(20), 0, 0), size=0.9)
        setup_camera((0.0, -0.95, 1.38), (0.04, -0.68, 1.24), (0, 0.04, 0.92), (0, 0.0, 0.92), f_end, lens=36)

    elif sid == "S12":
        m_frame = make_mat("WinFrame", (0.95, 0.93, 0.89), rough=0.38, bump_str=0.04)
        m_curt = make_mat("Curtain", (0.95, 0.91, 0.85), rough=0.82, noise_scale=38.0, bump_str=0.12)
        m_sun = make_mat("SunGlow", (1.0, 0.96, 0.8), emit=(1.0, 0.95, 0.82), emit_str=3.5, ao_mix=0.0, bump_str=0.0)
        m_pot = make_mat("PotClay", (0.65, 0.34, 0.19), rough=0.7, noise_scale=32.0, bump_str=0.11)
        m_leaf = make_mat("LeafGreen", (0.24, 0.62, 0.26), rough=0.42, bump_str=0.05)
        add_box("WindowGlow", (0, 2.45, 1.45), (1.1, 0.05, 1.6), m_sun)
        add_box("WinSill", (0, 2.36, 0.62), (1.28, 0.22, 0.08), m_frame)
        add_box("WinTop", (0, 2.38, 2.28), (1.28, 0.14, 0.08), m_frame)
        add_box("WinBarV", (0, 2.4, 1.45), (0.05, 0.07, 1.65), m_frame)
        add_box("WinBarH", (0, 2.4, 1.45), (1.15, 0.07, 0.05), m_frame)
        add_box("CurtainL", (-0.62, 2.32, 1.45), (0.28, 0.06, 1.85), m_curt)
        add_box("CurtainR", (0.62, 2.32, 1.45), (0.28, 0.06, 1.85), m_curt)
        add_cyl("PlantPot", (-0.36, 2.32, 0.74), 0.09, 0.16, m_pot)
        for k, (lx, lz) in enumerate(((-0.42, 0.88), (-0.32, 0.92), (-0.37, 0.96))):
            add_sphere(f"Leaf_{k}", (lx, 2.32, lz), 0.065, m_leaf, scale=(1.3, 0.4, 0.7), rot=(0, 0.3 * k, 0.4))
        add_light("MorningSun", "SUN", (0, 0, 3), 4.5, (1.0, 0.95, 0.85), (math.radians(40), 0, 0))
        setup_camera((0, -0.95, 1.42), (0, -0.45, 1.45), (0, 2.4, 1.45), (0, 2.4, 1.45), f_end, lens=34)

    elif sid == "S13":
        build_table(0.8)
        build_cassette_deck((0, -0.05, 0.8), f_end, spin_speed=40.0)
        m_red = make_mat("WaveRed", (1.0, 0.1, 0.08), emit=(1.0, 0.12, 0.08), emit_str=6.5, ao_mix=0.0, bump_str=0.0)
        m_blu = make_mat("WaveBlu", (0.35, 0.75, 1.0), emit=(0.35, 0.75, 1.0), emit_str=5.8, ao_mix=0.0, bump_str=0.0)
        for i in range(13):
            x = -0.24 + i * 0.04
            b1 = add_box(f"WR_{i}", (x, 0.14, 1.18), (0.012, 0.012, 0.06), m_red, bevel_w=0.002)
            b2 = add_box(f"WB_{i}", (x + 0.01, 0.19, 1.18), (0.012, 0.012, 0.06), m_blu, bevel_w=0.002)
            for f in range(1, f_end + 1, 20):
                t_sec = f / 60.0
                h1 = 0.04 + 0.19 * abs(math.sin(t_sec * 3.8 + i * 0.65))
                h2 = 0.04 + 0.17 * abs(math.cos(t_sec * 3.1 + i * 0.85))
                b1.scale = (0.012, 0.012, h1)
                b1.keyframe_insert("scale", frame=f)
                b2.scale = (0.012, 0.012, h2)
                b2.keyframe_insert("scale", frame=f)
        add_light("Key", "AREA", (0, -0.8, 1.8), 60, (0.7, 0.78, 0.95), (math.radians(30), 0, 0), size=0.9)
        setup_camera((0, -0.92, 1.25), (0.06, -0.72, 1.22), (0, 0.06, 1.08), (0, 0.06, 1.1), f_end, lens=38)

    elif sid == "S14":
        build_table(0.8)
        m_scroll = make_mat("ScrollPaper", (0.88, 0.81, 0.65), rough=0.82, noise_scale=50.0, bump_str=0.1, wave_dir="X", wave_scale=18.0)
        m_ink = make_mat("AncientInk", (0.08, 0.06, 0.05), rough=0.9, ao_mix=0.0, bump_str=0.0)
        add_box("ScriptSheet", (0.0, 0.02, 0.81), (0.45, 0.55, 0.008), m_scroll, (0, 0, -0.05))
        add_text("LatinTxt", "LATIN • GREEK", (0.0, 0.12, 0.816), 0.03, m_ink, (0, 0, -0.05))
        add_text("AramaicTxt", "ARAMAIC ARCHIVE", (0.0, -0.06, 0.816), 0.026, m_ink, (0, 0, -0.05))
        add_light("SpotAncient", "SPOT", (0.0, -0.4, 1.9), 115, (1.0, 0.82, 0.55), (math.radians(15), 0, 0))
        setup_camera((0.0, -0.92, 1.56), (0.0, -0.62, 1.38), (0, 0.02, 0.82), (0, 0.02, 0.82), f_end, lens=36)

    elif sid == "S15":
        build_table(0.8)
        build_cassette_deck((0, -0.1, 0.8), f_end, spin_speed=45.0)
        m_sil = make_mat("SilWall", (0.015, 0.015, 0.02), rough=0.92, bump_str=0.0)
        for idx, (sx, z_base) in enumerate(((-0.36, 0.85), (0.0, 0.78), (0.36, 0.86))):
            build_human_silhouette(f"Restrainer_{idx}", (sx, 1.75, z_base), height=1.22, mat=m_sil, crouch=False)
        add_light("BackRim", "SPOT", (0, 2.3, 1.9), 240, (1.0, 0.58, 0.35), (math.radians(-65), 0, 0))
        add_light("DeckKey", "POINT", (0, -0.5, 1.25), 35, (1.0, 0.78, 0.5))
        cam, tgt = setup_camera((0, -0.82, 1.18), (0, -0.95, 1.38), (0, -0.1, 0.92), (0, 1.75, 1.32), f_end, lens=34)
        for f in range(10, 80, 10):
            cam.location.x = 0.032 if (f // 10) % 2 == 0 else -0.032
            cam.keyframe_insert("location", frame=f)

    elif sid == "S16":
        build_table(0.75, (0.13, 0.085, 0.058))
        m_glass = make_mat("WaterGlass", (0.82, 0.92, 0.98), rough=0.05, trans=0.82, ior=1.5, ao_mix=0.0, bump_str=0.01)
        m_plate = make_mat("Plate", (0.9, 0.88, 0.84), rough=0.22, bump_str=0.02)
        m_rim = make_mat("PlateRim", (0.74, 0.72, 0.68), rough=0.28, bump_str=0.02)
        add_cyl("PlateBase", (-0.06, -0.02, 0.76), 0.125, 0.012, m_plate)
        add_cyl("PlateCenter", (-0.06, -0.02, 0.767), 0.09, 0.006, m_rim)
        add_cyl("Glass", (0.13, 0.06, 0.825), 0.038, 0.14, m_glass)
        l = add_light("FadeLight", "AREA", (-0.5, -0.6, 1.7), 80, (0.78, 0.82, 0.88), (math.radians(32), 0, math.radians(-18)), size=1.0)
        l.data.keyframe_insert("energy", frame=1)
        l.data.energy = 16
        l.data.keyframe_insert("energy", frame=f_end)
        setup_camera((-0.12, -0.88, 1.18), (0.06, -0.64, 1.02), (0.02, 0, 0.8), (0.04, 0.02, 0.8), f_end, lens=38)

    elif sid == "S17":
        m_bed = make_mat("BedSheet", (0.65, 0.67, 0.72), rough=0.84, noise_scale=42.0, bump_str=0.12)
        m_pil = make_mat("Pillow", (0.84, 0.84, 0.86), rough=0.8, noise_scale=42.0, bump_str=0.09)
        m_wood = make_mat("BedWood", (0.14, 0.09, 0.05), rough=0.6, noise_scale=22.0, bump_str=0.12)
        add_box("Mattress", (0, 0.4, 0.42), (1.1, 1.9, 0.28), m_bed, bevel_w=0.02)
        add_box("Pillow", (0, 1.1, 0.61), (0.62, 0.34, 0.12), m_pil, (0.08, 0, 0.04), bevel_w=0.025)
        add_box("Headboard", (0, 1.38, 0.75), (1.16, 0.08, 0.9), m_wood)
        m_cal = make_mat("CalBg", (0.9, 0.89, 0.85), rough=0.8, bump_str=0.04)
        m_red = make_mat("CalRed", (0.65, 0.08, 0.07), rough=0.68, bump_str=0.04)
        m_ink = make_mat("CalInk", (0.07, 0.07, 0.07), rough=0.9, ao_mix=0.0, bump_str=0.0)
        add_box("WallCal", (0, 2.48, 1.65), (0.48, 0.02, 0.56), m_cal)
        add_box("WallCalTop", (0, 2.465, 1.87), (0.48, 0.01, 0.11), m_red)
        add_text("DateTxt", "1 JULI\n1976", (0, 2.45, 1.58), 0.08, m_ink)
        add_light("PaleMorning", "AREA", (-1.4, 0.2, 2.0), 90, (0.75, 0.8, 0.88), (math.radians(58), 0, math.radians(-60)), size=1.5)
        setup_camera((-0.38, -1.15, 1.2), (0.0, -0.5, 1.58), (0, 0.65, 0.75), (0, 2.4, 1.62), f_end, lens=34)

    elif sid == "S18":
        build_table(0.8, (0.15, 0.085, 0.042))
        m_folder = make_mat("CourtFile", (0.64, 0.54, 0.38), rough=0.76, noise_scale=40.0, bump_str=0.09)
        m_ink = make_mat("Ink", (0.06, 0.06, 0.06), rough=0.9, ao_mix=0.0, bump_str=0.0)
        add_box("CourtFolder", (0.0, 0.14, 0.812), (0.42, 0.28, 0.02), m_folder)
        add_text("CourtTxt", "ASCHAFFENBURG\n1978", (0.0, 0.14, 0.824), 0.028, m_ink, (0, 0, 0), line_space=1.45)
        build_gavel((-0.08, -0.14, 0.8), rot_z=0.35)
        add_box("SoundBlock", (0.16, -0.02, 0.812), (0.14, 0.14, 0.024), make_mat("BlockWood", (0.2, 0.1, 0.045), rough=0.32, bump_str=0.1))
        add_light("CourtSpot", "SPOT", (0, -0.5, 2.1), 120, (1.0, 0.88, 0.72), (math.radians(15), 0, 0))
        setup_camera((0.0, -1.02, 1.62), (0.0, -0.64, 1.38), (0, 0.0, 0.82), (0, 0.0, 0.82), f_end, lens=36)

    elif sid == "S19":
        build_table(0.8, (0.19, 0.21, 0.24))
        m_screen = make_mat("EEGScreen", (0.03, 0.09, 0.08), rough=0.22, bump_str=0.03)
        m_line = make_mat("EEGLine", (0.15, 0.98, 0.72), emit=(0.15, 0.98, 0.72), emit_str=5.8, ao_mix=0.0, bump_str=0.0)
        m_doc = make_mat("MedDoc", (0.9, 0.91, 0.93), rough=0.78, bump_str=0.05)
        add_box("EEGPad", (0.0, 0.04, 0.812), (0.44, 0.28, 0.016), m_screen)
        for i in range(11):
            add_box(f"EEG_{i}", (-0.18 + i * 0.036, 0.04 + (0.048 if i % 2 == 0 else -0.042), 0.824), (0.032, 0.008, 0.006), m_line, bevel_w=0.0)
        add_box("MedSheet", (0.0, -0.18, 0.806), (0.36, 0.14, 0.006), m_doc)
        add_light("Clinical", "AREA", (0, -0.3, 2.2), 95, (0.82, 0.92, 1.0), (math.radians(15), 0, 0), size=1.4)
        setup_camera((0.0, -0.92, 1.45), (0.04, -0.68, 1.28), (0, -0.04, 0.82), (0, -0.04, 0.82), f_end, lens=36)

    elif sid == "S20":
        build_table(0.8, (0.2, 0.22, 0.25))
        m_iv = make_mat("IVMetal", (0.78, 0.82, 0.86), rough=0.2, metal=0.92, bump_str=0.03)
        m_bag = make_mat("IVBag", (0.75, 0.9, 1.0), rough=0.12, trans=0.65, ior=1.34, ao_mix=0.0, bump_str=0.01)
        m_band = make_mat("IVBand", (0.2, 0.55, 0.85), rough=0.4, bump_str=0.02)
        add_cyl("IVBase", (0.0, 0.4, 0.02), 0.22, 0.04, m_iv)
        add_cyl("IVPole", (0.0, 0.4, 1.05), 0.016, 2.05, m_iv)
        add_box("IVHook", (-0.09, 0.4, 2.02), (0.18, 0.016, 0.016), m_iv)
        add_box("IVBag", (-0.15, 0.4, 1.82), (0.11, 0.04, 0.22), m_bag, bevel_w=0.01)
        add_box("IVBand", (-0.15, 0.398, 1.84), (0.112, 0.042, 0.035), m_band)
        add_cyl("IVTube", (-0.15, 0.4, 1.24), 0.006, 0.95, m_bag)
        add_light("WardLight", "AREA", (-0.4, -0.5, 2.2), 100, (0.82, 0.92, 1.0), (math.radians(25), 0, math.radians(-15)), size=1.3)
        setup_camera((-0.08, -0.95, 1.48), (0.06, -0.78, 1.56), (-0.05, 0.4, 1.45), (-0.05, 0.4, 1.55), f_end, lens=35)

    elif sid == "S21":
        build_table(0.8, (0.15, 0.085, 0.042))
        build_cassette_deck((0.05, 0.05, 0.8), f_end, spin_speed=36.0)
        m_mic = make_mat("MicMetal", (0.42, 0.44, 0.48), rough=0.22, metal=0.92, bump_str=0.04)
        add_cyl("MicBase", (-0.14, -0.18, 0.81), 0.045, 0.02, m_mic)
        add_cyl("MicStand", (-0.14, -0.18, 0.93), 0.009, 0.22, m_mic)
        add_sphere("MicHead", (-0.12, -0.16, 1.05), 0.032, m_mic, scale=(0.95, 1.25, 0.95))
        add_light("EvidenceSpot", "SPOT", (0, -0.5, 2.0), 120, (1.0, 0.86, 0.65), (math.radians(18), 0, 0))
        setup_camera((-0.28, -0.92, 1.32), (0.22, -0.78, 1.24), (0, -0.02, 0.92), (0, -0.02, 0.92), f_end, lens=36)

    elif sid == "S22":
        build_table(0.8)
        build_cassette_deck((0, -0.05, 0.8), f_end, spin_speed=30.0)
        m_red = make_mat("WaveRed", (1.0, 0.1, 0.08), emit=(1.0, 0.12, 0.08), emit_str=5.8, ao_mix=0.0, bump_str=0.0)
        for i in range(11):
            x = -0.22 + i * 0.044
            b1 = add_box(f"WR_{i}", (x, 0.16, 1.16), (0.013, 0.013, 0.05), m_red, bevel_w=0.002)
            for f in range(1, f_end + 1, 20):
                t_sec = f / 60.0
                h1 = 0.04 + 0.18 * abs(math.sin(t_sec * 3.0 + i * 0.75))
                b1.scale = (0.013, 0.013, h1)
                b1.keyframe_insert("scale", frame=f)
        add_light("Key", "SPOT", (0.2, -0.6, 1.9), 100, (0.95, 0.78, 0.58), (math.radians(20), 0, 0))
        setup_camera((0, -0.92, 1.28), (0.04, -0.72, 1.24), (0, 0.04, 1.04), (0, 0.04, 1.06), f_end, lens=36)

    elif sid == "S23":
        build_table(0.8, (0.15, 0.085, 0.042))
        m_folder = make_mat("VerdictFile", (0.6, 0.5, 0.35), rough=0.76, noise_scale=38.0, bump_str=0.09)
        m_ink = make_mat("Ink", (0.06, 0.06, 0.06), rough=0.9, ao_mix=0.0, bump_str=0.0)
        add_box("VerdictDoc", (0.0, 0.14, 0.812), (0.42, 0.28, 0.02), m_folder)
        add_text("VerdictTxt", "VERDICT 1978\nDOCTOR FIRST", (0.0, 0.14, 0.824), 0.026, m_ink, (0, 0, 0), line_space=1.45)
        build_gavel((0.0, -0.14, 0.8), rot_z=-0.25)
        add_light("CourtKey", "SPOT", (0, -0.5, 2.1), 120, (1.0, 0.86, 0.68), (math.radians(15), 0, 0))
        setup_camera((0.0, -1.02, 1.62), (0.0, -0.64, 1.38), (0, 0.0, 0.82), (0, 0.0, 0.82), f_end, lens=36)

    elif sid == "S24":
        build_table(0.8, (0.15, 0.09, 0.05))
        build_cassette_deck((0.0, 0.08, 0.8), f_end, spin_speed=20.0, stop_at_end=True)
        build_gavel((0.0, -0.22, 0.8), rot_z=-0.3)
        l = add_light("RimKey", "SPOT", (0.3, -0.7, 1.9), 115, (1.0, 0.78, 0.52), (math.radians(22), math.radians(10), 0))
        l.data.keyframe_insert("energy", frame=1)
        l.data.energy = 115
        l.data.keyframe_insert("energy", frame=int(f_end * 0.8))
        l.data.energy = 8
        l.data.keyframe_insert("energy", frame=f_end)
        setup_camera((0.22, -0.95, 1.45), (0.0, -0.78, 1.32), (0, -0.02, 0.88), (0, 0.04, 0.9), f_end, lens=36)

    out_path = SHOTS_DIR / f"shot_{sid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))
    print(f"[OK v4] {out_path.name} ({f_end} frames @ 60fps)")

for sid, f_end in SHOT_FRAMES.items():
    build_shot(sid, f_end)

print("SELESAI v4: Semua 24 file .blend siap untuk QA contact sheet.")
