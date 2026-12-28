import os
import math
import glob
import bpy

# ==============================================================================
# KONFIGURASI PROYEK — BATCH 3 (S11–S15 | 60 FPS | EEVEE 5.2+)
# ==============================================================================
PROJECT_DIR = r"D:\Anim\video\hypnic-jerk"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
SHOTS_DIR = os.path.join(PROJECT_DIR, "shots")
QA_TMP_DIR = os.path.join(PROJECT_DIR, "qa", "tmp")

CHAR_BLEND = os.path.join(ASSETS_DIR, "characters_library.blend")
BED_BLEND = os.path.join(ASSETS_DIR, "bedroom_set.blend")
MECH_BLEND = os.path.join(ASSETS_DIR, "mechanism_library.blend")

FPS = 60
USE_VOLUME_HAZE = False

os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(QA_TMP_DIR, exist_ok=True)


def f_at(sec):
    return max(1, int(round(sec * FPS)))


def get_action_fcurves(action):
    if not action:
        return []
    if hasattr(action, "layers"):
        fcurves = []
        for layer in action.layers:
            for strip in getattr(layer, "strips", []):
                for cb in getattr(strip, "channelbags", []):
                    fcurves.extend(cb.fcurves)
        if fcurves:
            return fcurves
    if hasattr(action, "fcurves"):
        return list(action.fcurves)
    return []


def set_interpolation_at_frame(obj, frame, interp="CONSTANT"):
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in get_action_fcurves(obj.animation_data.action):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - frame) < 0.5:
                kp.interpolation = interp


def set_input_safe(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return


def reset_shot_scene(total_frames, bg_color=(0.015, 0.022, 0.042), bg_strength=0.28, exposure=0.06):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.frame_set(1)

    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue

    scene.eevee.taa_render_samples = 24
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = exposure

    world = bpy.data.worlds.new("World_Shot")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*bg_color, 1.0)
    bg.inputs["Strength"].default_value = bg_strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def append_collection(blend_path, col_name):
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        if col_name not in data_from.collections:
            raise RuntimeError(f"Collection '{col_name}' tidak ditemukan di {blend_path}")
        data_to.collections = [col_name]
    col = data_to.collections[0]
    bpy.context.scene.collection.children.link(col)
    return col


def remove_qa_cameras():
    for obj in list(bpy.data.objects):
        if obj.type == "CAMERA" and obj.name.startswith("QA_"):
            bpy.data.objects.remove(obj, do_unlink=True)


def make_camera(name, loc, target_loc, lens=34.0):
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens
    cam = bpy.data.objects.new(name, cam_d)
    cam.location = loc
    bpy.context.scene.collection.objects.link(cam)

    tgt = bpy.data.objects.new(f"{name}_Target", None)
    tgt.location = target_loc
    bpy.context.scene.collection.objects.link(tgt)

    trk = cam.constraints.new("TRACK_TO")
    trk.target = tgt
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"

    bpy.context.scene.camera = cam
    return cam, tgt


def add_area_light(name, loc, rot_deg, energy, size, color, hide_cam_gloss=True):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    if hide_cam_gloss:
        if hasattr(lo, "visible_camera"):
            lo.visible_camera = False
        if hasattr(lo, "visible_glossy"):
            lo.visible_glossy = False
    bpy.context.scene.collection.objects.link(lo)
    return lo


def add_point_light(name, loc, energy, color, radius=0.14):
    ld = bpy.data.lights.new(name, type="POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    bpy.context.scene.collection.objects.link(lo)
    return lo


def make_clay_mat(name, color, roughness=0.68, bump_str=0.04, emission_col=None, emission_str=0.0):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if emission_col is not None:
        set_input_safe(bsdf, ["Emission Color", "Emission"], (*emission_col, 1.0))
        set_input_safe(bsdf, ["Emission Strength"], emission_str)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 32.0
    noise.inputs["Detail"].default_value = 5.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def find_obj(prefix):
    if prefix in bpy.data.objects:
        return bpy.data.objects[prefix]
    for o in bpy.data.objects:
        if o.name.startswith(prefix):
            return o
    raise RuntimeError(f"Objek '{prefix}' tidak ditemukan")


def duplicate_hierarchy(root_obj, col, new_loc, name_suffix, scale=(1.0, 1.0, 1.0)):
    new_root = root_obj.copy()
    new_root.name = f"{root_obj.name}_{name_suffix}"
    new_root.location = new_loc
    new_root.scale = scale
    col.objects.link(new_root)

    def copy_children(src_parent, dst_parent):
        for ch in src_parent.children:
            nc = ch.copy()
            if ch.data:
                nc.data = ch.data.copy()
            nc.name = f"{ch.name}_{name_suffix}"
            nc.parent = dst_parent
            col.objects.link(nc)
            copy_children(ch, nc)

    copy_children(root_obj, new_root)
    return new_root


def pose_character_lying_on_bed():
    root = find_obj("Character_Root")
    root.location = (-0.15, -0.05, 0.68)
    root.rotation_euler = (math.radians(-90.0), 0.0, 0.0)

    blanket = find_obj("Bed_Blanket")
    blanket.location = (-0.15, 0.25, 0.72)
    blanket.scale = (1.36, 1.32, 0.24)

    cuff = find_obj("Bed_Blanket_Cuff")
    cuff.location = (-0.15, 0.88, 0.74)
    cuff.scale = (1.37, 0.24, 0.24)
    return root, blanket, cuff


def pose_character_sitting_on_bed_edge():
    root = find_obj("Character_Root")
    root.location = (-0.15, -0.22, 0.02)
    root.rotation_euler = (0.0, 0.0, 0.0)

    mat_pants = bpy.data.materials.get("Mat_Clay_Pants")
    col_body = root.users_collection[0]

    for side, sx in (("L", 1.0), ("R", -1.0)):
        leg = find_obj(f"Leg_{side}")
        foot = find_obj(f"Foot_{side}")
        leg.location = (sx * 0.11, -0.215, 0.30)
        leg.scale = (1.0, 1.0, 0.78)
        leg.rotation_euler = (math.radians(-4.0), 0.0, 0.0)
        foot.location = (sx * 0.11, -0.26, 0.055)

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=0.074, depth=0.25,
            location=(sx * 0.11, -0.105, 0.545),
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        thigh = bpy.context.active_object
        thigh.name = f"Thigh_Sit_{side}"
        if mat_pants:
            thigh.data.materials.append(mat_pants)
        sub = thigh.modifiers.new("Subsurf", "SUBSURF")
        sub.levels = 2; sub.render_levels = 2
        for p in thigh.data.polygons:
            p.use_smooth = True
        for c in list(thigh.users_collection):
            c.objects.unlink(thigh)
        col_body.objects.link(thigh)
        thigh.parent = root

        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=24, ring_count=16, radius=0.075,
            location=(sx * 0.11, -0.215, 0.545),
        )
        knee = bpy.context.active_object
        knee.name = f"Knee_Sit_{side}"
        if mat_pants:
            knee.data.materials.append(mat_pants)
        for p in knee.data.polygons:
            p.use_smooth = True
        for c in list(knee.users_collection):
            c.objects.unlink(knee)
        col_body.objects.link(knee)
        knee.parent = root

        ua = find_obj(f"UpperArm_{side}")
        fa = find_obj(f"Forearm_{side}")
        hd = find_obj(f"Hand_{side}")
        ua.location = (sx * 0.22, -0.01, 0.89)
        ua.rotation_euler = (math.radians(10.0), math.radians(sx * -10.0), 0.0)
        fa.location = (sx * 0.245, -0.07, 0.72)
        fa.rotation_euler = (math.radians(22.0), math.radians(sx * -4.0), 0.0)
        hd.location = (sx * 0.245, -0.125, 0.61)

    return root


def render_5_qa_frames(shot_id, total_frames):
    scene = bpy.context.scene
    orig_samples = scene.eevee.taa_render_samples
    orig_pct = scene.render.resolution_percentage

    scene.eevee.taa_render_samples = 8
    scene.render.resolution_percentage = 35

    pcts = [0.0, 0.25, 0.50, 0.75, 1.0]
    frames = [max(1, min(total_frames, int(round(1 + p * (total_frames - 1))))) for p in pcts]

    for idx, fr in enumerate(frames):
        scene.frame_set(fr)
        out_png = os.path.join(QA_TMP_DIR, f"{shot_id}_{idx}.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)

    scene.eevee.taa_render_samples = orig_samples
    scene.render.resolution_percentage = orig_pct


def save_and_preview(shot_id, total_frames):
    blend_path = os.path.join(SHOTS_DIR, f"shot_{shot_id}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    render_5_qa_frames(shot_id, total_frames)
    print(f"[OK] {shot_id} saved ({total_frames}f @60fps) -> {blend_path}")


# ==============================================================================
# SHOT S11 (262f): Metafora Jatuh dari Pohon/Ketinggian
# ==============================================================================
def build_S11():
    total_f = 262
    reset_shot_scene(total_f, bg_color=(0.018, 0.030, 0.056), bg_strength=0.42, exposure=0.08)
    append_collection(MECH_BLEND, "Prop_Tree_Branch")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    col_forest = bpy.data.collections.new("Stage_NightForest")
    bpy.context.scene.collection.children.link(col_forest)

    # Pohon utama tinggi di kiri
    tree_root = find_obj("TreeBranch_Root")
    tree_root.location = (-0.55, 0.30, 0.0)
    tree_root.scale = (2.8, 2.8, 3.6)

    # Tambah pepohonan latar belakang & lantai hutan (anti-black-void)
    duplicate_hierarchy(tree_root, col_forest, (-3.2, 3.8, -1.8), "BgL", scale=(3.0, 3.0, 4.2))
    duplicate_hierarchy(tree_root, col_forest, (2.6, 4.2, -2.0), "BgR", scale=(3.2, 3.0, 4.0))
    duplicate_hierarchy(tree_root, col_forest, (0.2, 6.2, -2.5), "BgMid", scale=(3.6, 3.0, 4.5))

    mat_ground = make_clay_mat("Mat_Forest_Ground", (0.06, 0.11, 0.08), roughness=0.90, bump_str=0.05)
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 2.0, -1.2))
    gr = bpy.context.active_object; gr.name = "Forest_Ground"; gr.data.materials.append(mat_ground); col_forest.objects.link(gr)

    # Karakter berdiri goyah di atas dahan (Z ~ 2.45) lalu terpeleset jatuh!
    char_root = find_obj("Character_Root")
    char_root.location = (0.35, 0.25, 2.42)
    char_root.rotation_euler = (0.0, math.radians(-8.0), 0.0)
    char_root.keyframe_insert("location", frame=1)
    char_root.keyframe_insert("rotation_euler", frame=1)

    # Goyah di dahan
    char_root.location = (0.48, 0.15, 2.38)
    char_root.rotation_euler = (math.radians(-18.0), math.radians(-16.0), math.radians(10.0))
    char_root.keyframe_insert("location", frame=f_at(1.2))
    char_root.keyframe_insert("rotation_euler", frame=f_at(1.2))

    # Terpeleset jatuh bebas ke bawah
    char_root.location = (0.65, -0.55, 0.15)
    char_root.rotation_euler = (math.radians(-78.0), math.radians(-32.0), math.radians(24.0))
    char_root.keyframe_insert("location", frame=total_f)
    char_root.keyframe_insert("rotation_euler", frame=total_f)

    # Ekspresi kaget saat terpeleset
    brow_l, brow_r = find_obj("Brow_L"), find_obj("Brow_R")
    brow_l.location.z += 0.025; brow_r.location.z += 0.025
    brow_l.rotation_euler = (0.0, math.radians(108.0), 0.0)
    brow_r.rotation_euler = (0.0, math.radians(72.0), 0.0)

    add_area_light("S11_Moon_Key", (-2.2, -3.0, 5.2), (55, 0, -32), 260.0, 2.5, (0.58, 0.78, 1.0))
    add_area_light("S11_Rim_Warm", (2.6, 1.2, 3.2), (95, 0, 125), 140.0, 2.0, (0.95, 0.84, 0.65))

    # High-angle bird's-eye pullback mengikuti karakter jatuh dari dahan
    cam, tgt = make_camera("Cam_S11", (0.75, -2.55, 4.15), (0.30, 0.25, 2.85), lens=34.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    cam.location = (1.15, -3.45, 3.45)
    tgt.location = (0.55, -0.35, 0.85)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S11", total_f)


# ==============================================================================
# SHOT S12 (414f): Signal-Follow Impuls Listrik Turun Tulang Belakang -> Kaki Nyentak
# ==============================================================================
def build_S12():
    total_f = 414
    reset_shot_scene(total_f, bg_color=(0.012, 0.018, 0.036), bg_strength=0.28, exposure=0.08)
    append_collection(MECH_BLEND, "Mech_Spine_NervePath")
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    # Geser Bedroom + Karakter ke Sub-Set B (X = +18.0) untuk cut refleks kaki
    for col_name in ("Set_Bedroom_Master", "Char_Protagonist_Clay"):
        col_ref = bpy.data.collections.get(col_name)
        if col_ref:
            for obj in col_ref.all_objects:
                if obj.parent is None:
                    obj.location.x += 18.0

    # Sub-Set A (0.0 - 4.15s): Tulang Belakang + Jalur Saraf Listrik di X = 0
    col_nv = bpy.data.collections.new("SubSet_NerveSignal")
    bpy.context.scene.collection.children.link(col_nv)

    mat_wall = make_clay_mat("Mat_Nerve_Bg", (0.05, 0.07, 0.13), roughness=0.82, bump_str=0.02)
    mat_ring = make_clay_mat("Mat_Nerve_Ring", (0.14, 0.28, 0.52), roughness=0.55, bump_str=0.01, emission_col=(0.18, 0.45, 0.90), emission_str=0.45)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 1.4, 1.5))
    w = bpy.context.active_object; w.name = "Nerve_BgWall"; w.scale = (5.0, 0.1, 5.5); w.data.materials.append(mat_wall); col_nv.objects.link(w)
    for idx, rz in enumerate((0.4, 1.1, 1.8, 2.5)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.012, location=(0.0, 0.25, rz))
        rg = bpy.context.active_object; rg.name = f"Nerve_Ring_{idx}"; rg.data.materials.append(mat_ring); col_nv.objects.link(rg)

    spine_root = find_obj("SpineNerve_Root")
    spine_root.location = (0.0, 0.0, 0.0)
    spine_root.scale = (2.4, 2.4, 2.8)

    # Animasi bola impuls listrik melesat cepat dari atas (batang otak) ke bawah (saraf kaki)
    orb = find_obj("Nerve_Impulse_Orb")
    orb.location = (0.0, -0.09, 0.96)
    orb.keyframe_insert("location", frame=1)
    orb.location = (0.0, -0.09, 0.05)
    orb.keyframe_insert("location", frame=f_at(4.15))

    # Point light kuning ikut turun bersama bola impuls listrik!
    spark_pt = add_point_light("Light_Spark_Follow", (0.0, -0.35, 2.68), 65.0, (1.0, 0.85, 0.22), radius=0.14)
    spark_pt.keyframe_insert("location", frame=1)
    spark_pt.location = (0.0, -0.35, 0.14)
    spark_pt.keyframe_insert("location", frame=f_at(4.15))

    add_area_light("S12_Key", (-1.5, -2.2, 2.4), (62, 0, -28), 115.0, 1.6, (0.78, 0.88, 1.0))
    add_area_light("S12_Rim", (1.6, 1.0, 2.2), (118, 0, 50), 125.0, 1.4, (0.32, 0.65, 1.0))

    # Sub-Set B (4.20 - 6.89s): Kaki karakter di kasur (X = +18.0) langsung menyentak refleks!
    root = find_obj("Character_Root")
    root.location = (18.0 - 0.15, -0.05, 0.68)
    root.rotation_euler = (math.radians(-90.0), 0.0, 0.0)
    blanket = find_obj("Bed_Blanket")
    blanket.location = (18.0 - 0.15, 0.25, 0.72)
    blanket.scale = (1.36, 1.32, 0.24)
    cuff = find_obj("Bed_Blanket_Cuff")
    cuff.location = (18.0 - 0.15, 0.88, 0.74)
    cuff.scale = (1.37, 0.24, 0.24)

    # Sentakan refleks kaki & selimut pada f_at(4.55)
    blanket.keyframe_insert("location", frame=f_at(4.20))
    blanket.keyframe_insert("rotation_euler", frame=f_at(4.20))
    blanket.location = (18.0 - 0.15, 0.18, 0.96)
    blanket.rotation_euler = (math.radians(-20.0), math.radians(6.0), 0.0)
    blanket.keyframe_insert("location", frame=f_at(4.65))
    blanket.keyframe_insert("rotation_euler", frame=f_at(4.65))
    blanket.location = (18.0 - 0.15, 0.25, 0.72)
    blanket.rotation_euler = (0.0, 0.0, 0.0)
    blanket.keyframe_insert("location", frame=f_at(5.35))
    blanket.keyframe_insert("rotation_euler", frame=f_at(5.35))

    # Kamera: Signal-Follow dari atas ke bawah -> CONSTANT cut ke kaki menyentak di kasur
    cam, tgt = make_camera("Cam_S12", (0.28, -2.15, 2.75), (0.0, 0.0, 2.60), lens=38.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    cam.location = (-0.22, -2.05, 0.45)
    tgt.location = (0.0, 0.0, 0.25)
    cam.keyframe_insert("location", frame=f_at(4.15))
    tgt.keyframe_insert("location", frame=f_at(4.15))

    set_interpolation_at_frame(cam, f_at(4.15), "CONSTANT")
    set_interpolation_at_frame(tgt, f_at(4.15), "CONSTANT")

    f_cut = f_at(4.20)
    cam.location = (18.68, -1.05, 1.02)
    tgt.location = (17.85, 0.25, 0.78)
    cam.keyframe_insert("location", frame=f_cut)
    tgt.keyframe_insert("location", frame=f_cut)

    cam.location = (18.52, -0.92, 1.12)
    tgt.location = (17.85, 0.30, 0.85)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S12", total_f)


# ==============================================================================
# SHOT S13 (404f): 3 Pemicu di Nakas — Rack-Focus (Jam 03:00 -> Kopi -> HP Notif)
# ==============================================================================
def build_S13():
    total_f = 404
    reset_shot_scene(total_f, bg_color=(0.015, 0.022, 0.042), bg_strength=0.25, exposure=0.08)
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    remove_qa_cameras()

    # Macro Rack-Focus: Jam 03:00 (0.0-2.3s) -> Gelas Kopi (2.3-4.5s) -> HP Notif (4.5-6.74s)
    cam, tgt = make_camera("Cam_S13", (0.62, 0.92, 0.82), (0.73, 1.38, 0.68), lens=50.0)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 2.8
    cam.data.dof.focus_object = tgt  # Fokus selalu mengunci tajam ke target prop!

    # 1. Jam 03:00 (kurang tidur)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)
    cam.location = (0.66, 0.98, 0.80)
    tgt.location = (0.73, 1.38, 0.68)
    cam.keyframe_insert("location", frame=f_at(2.1))
    tgt.keyframe_insert("location", frame=f_at(2.1))

    # 2. Gelas Kopi (kebanyakan ngopi)
    cam.location = (0.76, 0.82, 0.84)
    tgt.location = (0.80, 1.21, 0.68)
    cam.keyframe_insert("location", frame=f_at(3.4))
    tgt.keyframe_insert("location", frame=f_at(3.4))
    cam.keyframe_insert("location", frame=f_at(4.3))
    tgt.keyframe_insert("location", frame=f_at(4.3))

    # 3. HP Penuh Notifikasi (stres berat)
    cam.location = (1.03, 0.88, 0.94)
    tgt.location = (1.03, 1.22, 0.64)
    cam.keyframe_insert("location", frame=f_at(5.5))
    tgt.keyframe_insert("location", frame=f_at(5.5))
    cam.location = (1.03, 0.96, 0.88)
    cam.keyframe_insert("location", frame=total_f)

    save_and_preview("S13", total_f)


# ==============================================================================
# SHOT S14 (276f): Tersenyum Lega — "Cuma alarm palsu, sama sekali teu bahaya"
# ==============================================================================
def build_S14():
    total_f = 276
    reset_shot_scene(total_f, bg_color=(0.015, 0.022, 0.042), bg_strength=0.25, exposure=0.10)
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    root = pose_character_sitting_on_bed_edge()
    head = find_obj("Head_Pivot")
    mouth = find_obj("Mouth_Clay")
    brow_l, brow_r = find_obj("Brow_L"), find_obj("Brow_R")

    # Ekspresi lega & senyum hangat (mulut sedikit melebar, alis rileks, anggukan lembut)
    mouth.scale = (0.046, 0.015, 0.015)
    brow_l.rotation_euler = (0.0, math.radians(86.0), 0.0)
    brow_r.rotation_euler = (0.0, math.radians(94.0), 0.0)

    head.rotation_euler = (0.0, 0.0, math.radians(-8.0))
    head.keyframe_insert("rotation_euler", frame=1)
    head.rotation_euler = (math.radians(8.0), 0.0, 0.0)  # Mengangguk lega
    head.keyframe_insert("rotation_euler", frame=f_at(2.0))
    head.rotation_euler = (math.radians(-2.0), math.radians(4.0), math.radians(6.0))
    head.keyframe_insert("rotation_euler", frame=total_f)

    add_area_light("S14_Warm_Key", (0.75, -1.25, 1.65), (65, 0, 24), 48.0, 1.0, (1.0, 0.88, 0.74))

    # Gentle Medium Close-Up Orbit
    cam, tgt = make_camera("Cam_S14", (0.45, -1.65, 1.38), (-0.15, -0.20, 1.24), lens=36.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.28, -1.52, 1.36)
    cam.keyframe_insert("location", frame=total_f)

    save_and_preview("S14", total_f)


# ==============================================================================
# SHOT S15 (358f): Ending Tuntas — Tidur Nyenyak, Lampu Meredup, Slow Pullback
# ==============================================================================
def build_S15():
    total_f = 358
    reset_shot_scene(total_f, bg_color=(0.012, 0.018, 0.036), bg_strength=0.22, exposure=0.06)
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    root, blanket, cuff = pose_character_lying_on_bed()
    for eye in (find_obj("Eye_L"), find_obj("Eye_R")):
        eye.scale = (0.024, 0.018, 0.005)  # Tidur nyenyak

    # Napas tidur pelan & tenang pada selimut
    blanket.keyframe_insert("location", frame=1)
    blanket.location.z += 0.018
    blanket.keyframe_insert("location", frame=f_at(2.8))
    blanket.location.z -= 0.018
    blanket.keyframe_insert("location", frame=total_f)

    # Lampu nakas meredup hangat di paruh akhir (f_at(3.2) -> total_f)
    lamp_light = bpy.data.objects.get("Light_Nightstand_Warm")
    if lamp_light and lamp_light.data:
        lamp_light.data.energy = 42.0
        lamp_light.data.keyframe_insert("energy", frame=1)
        lamp_light.data.keyframe_insert("energy", frame=f_at(3.0))
        lamp_light.data.energy = 10.0
        lamp_light.data.keyframe_insert("energy", frame=total_f)

    # Slow Warm Pullback menutup cerita
    cam, tgt = make_camera("Cam_S15", (0.28, -0.55, 1.38), (-0.15, 0.85, 0.80), lens=32.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    cam.location = (0.45, -2.35, 1.52)
    tgt.location = (0.0, 0.65, 0.95)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S15", total_f)


def main():
    for old_png in glob.glob(os.path.join(QA_TMP_DIR, "*.png")):
        os.remove(old_png)

    build_S11()
    build_S12()
    build_S13()
    build_S14()
    build_S15()
    print("[ALL DONE] Batch 3 (S11-S15) .blend & 5-frame QA raw PNG selesai!")


if __name__ == "__main__":
    main()
