import os
import math
import glob
import bpy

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


def reset_shot_scene(total_frames, bg_color=(0.015, 0.022, 0.042), bg_strength=0.25, exposure=0.05):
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


def make_animatable_stat_mat(name):
    """Shader 2-state untuk figur S04: transisi mulus dari abu-abu redup ke oranye menyala."""
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.62

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.name = "State_Mix"
    mix_col.data_type = "RGBA"
    mix_col.inputs["Factor"].default_value = 0.0
    mix_col.inputs["A"].default_value = (0.28, 0.31, 0.38, 1.0)
    mix_col.inputs["B"].default_value = (0.98, 0.58, 0.20, 1.0)

    set_input_safe(bsdf, ["Emission Color", "Emission"], (1.0, 0.54, 0.14, 1.0))
    set_input_safe(bsdf, ["Emission Strength"], 0.0)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 36.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, mix_col, bsdf


def find_obj(prefix):
    if prefix in bpy.data.objects:
        return bpy.data.objects[prefix]
    for o in bpy.data.objects:
        if o.name.startswith(prefix):
            return o
    raise RuntimeError(f"Objek '{prefix}' tidak ditemukan")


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
    """Pose duduk mulus dengan bola sambungan lutut clay (tanpa batas lingkaran gelap)."""
    root = find_obj("Character_Root")
    root.location = (-0.15, -0.22, 0.02)
    root.rotation_euler = (0.0, 0.0, 0.0)

    mat_pants = bpy.data.materials.get("Mat_Clay_Pants")
    col_body = root.users_collection[0]

    for side, sx in (("L", 1.0), ("R", -1.0)):
        leg = find_obj(f"Leg_{side}")
        foot = find_obj(f"Foot_{side}")
        # Betis rapi di bawah lutut
        leg.location = (sx * 0.11, -0.215, 0.30)
        leg.scale = (1.0, 1.0, 0.78)
        leg.rotation_euler = (math.radians(-4.0), 0.0, 0.0)
        foot.location = (sx * 0.11, -0.26, 0.055)

        # Paha horizontal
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

        # Bola lutut organik penyatu paha & betis (menghilangkan seam gelap)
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

        # Tangan rileks di samping paha
        ua = find_obj(f"UpperArm_{side}")
        fa = find_obj(f"Forearm_{side}")
        hd = find_obj(f"Hand_{side}")
        ua.location = (sx * 0.22, -0.01, 0.89)
        ua.rotation_euler = (math.radians(10.0), math.radians(sx * -10.0), 0.0)
        fa.location = (sx * 0.245, -0.07, 0.72)
        fa.rotation_euler = (math.radians(22.0), math.radians(sx * -4.0), 0.0)
        hd.location = (sx * 0.245, -0.125, 0.61)

    return root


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
    print(f"[OK] {shot_id} polished ({total_frames}f @60fps) -> {blend_path}")


# ==============================================================================
# SHOT S01 POLISHED: Tidur -> Jatuh dari Gedung Tinggi (Anti-Black-Void)
# ==============================================================================
def build_S01():
    total_f = 372
    reset_shot_scene(total_f, bg_color=(0.020, 0.032, 0.062), bg_strength=0.45, exposure=0.08)
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    append_collection(MECH_BLEND, "Prop_Building_Ledge")
    remove_qa_cameras()

    root, blanket, cuff = pose_character_lying_on_bed()
    eye_l, eye_r = find_obj("Eye_L"), find_obj("Eye_R")
    for eye in (eye_l, eye_r):
        eye.scale = (0.024, 0.018, 0.026)
        eye.keyframe_insert("scale", frame=1)
        eye.scale = (0.024, 0.018, 0.005)
        eye.keyframe_insert("scale", frame=f_at(1.8))

    # Sub-Set Skyline Kota Malam di X = +18.0 (padat dengan banyak gedung & langit malam)
    col_city = bpy.data.collections.new("SubSet_CityRooftop")
    bpy.context.scene.collection.children.link(col_city)

    bld_root = find_obj("BuildingLedge_Root")
    bld_root.location = (18.0, 0.8, 0.0)
    bld_root.scale = (2.6, 2.4, 3.6)

    # Gedung-gedung skyline belakang & bawah (menghilangkan kesan ruang hitam kosong)
    skyline = [
        ((14.6, 2.6, -2.5), "BgL1", (2.4, 2.0, 4.8)),
        ((21.4, 2.8, -3.0), "BgR1", (2.5, 2.0, 4.5)),
        ((17.8, 5.2, -3.8), "BgMid1", (3.2, 2.2, 5.6)),
        ((13.0, 5.8, -4.5), "BgL2", (2.8, 2.2, 5.2)),
        ((22.8, 6.0, -4.5), "BgR2", (2.8, 2.2, 5.2)),
        ((15.8, -1.2, -6.5), "LowL", (2.2, 2.0, 4.5)),
        ((20.4, -1.0, -6.8), "LowR", (2.2, 2.0, 4.5)),
    ]
    for loc, suf, sc in skyline:
        duplicate_hierarchy(bld_root, col_city, loc, suf, scale=sc)

    # Backdrop langit malam lembut + bulan sabit jauh
    mat_sky = make_clay_mat("Mat_City_NightSky", (0.04, 0.07, 0.14), roughness=0.95, bump_str=0.0, emission_col=(0.05, 0.09, 0.19), emission_str=0.45)
    bpy.ops.mesh.primitive_plane_add(size=28.0, location=(18.0, 10.5, 1.5), rotation=(math.radians(90), 0, 0))
    sky = bpy.context.active_object; sky.name = "City_Sky_Backdrop"; sky.data.materials.append(mat_sky); col_city.objects.link(sky)

    # Karakter jatuh dinamis dari tepi atap (tetap dekat kamera agar ukuran terbaca besar!)
    fall_char = duplicate_hierarchy(root, col_city, (18.0, -0.30, 3.35), "Fall", scale=(1.0, 1.0, 1.0))
    fall_char.rotation_euler = (math.radians(-16.0), math.radians(8.0), math.radians(10.0))
    fall_char.keyframe_insert("location", frame=f_at(3.0))
    fall_char.keyframe_insert("rotation_euler", frame=f_at(3.0))

    fall_char.location = (18.05, -1.55, 0.65)
    fall_char.rotation_euler = (math.radians(-85.0), math.radians(-22.0), math.radians(24.0))
    fall_char.keyframe_insert("location", frame=total_f)
    fall_char.keyframe_insert("rotation_euler", frame=total_f)

    add_area_light("City_Key_Cool", (15.8, -3.2, 4.8), (62, 0, -28), 280.0, 2.6, (0.58, 0.78, 1.0))
    add_area_light("City_Rim_Warm", (20.4, 0.5, 2.2), (82, 0, 118), 210.0, 2.2, (1.0, 0.80, 0.48))

    # Kamera: 0-2.95s di kasur -> 3.00s CUT ke rooftop & ikut turun mengikuti karakter jatuh
    cam, tgt = make_camera("Cam_S01", (0.28, 0.42, 1.52), (-0.15, 1.24, 0.78), lens=34.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    cam.location = (0.14, 0.68, 1.32)
    tgt.location = (-0.15, 1.28, 0.80)
    cam.keyframe_insert("location", frame=f_at(2.95))
    tgt.keyframe_insert("location", frame=f_at(2.95))

    f_cut = f_at(3.00)
    set_interpolation_at_frame(cam, f_at(2.95), "CONSTANT")
    set_interpolation_at_frame(tgt, f_at(2.95), "CONSTANT")

    cam.location = (18.9, -2.6, 4.5)
    tgt.location = (18.0, -0.30, 3.6)
    cam.keyframe_insert("location", frame=f_cut)
    tgt.keyframe_insert("location", frame=f_cut)

    # Kamera ikut menukik mengikuti karakter sehingga karakter tidak mengecil & kota terlihat luas di belakang
    cam.location = (19.2, -3.7, 2.65)
    tgt.location = (18.05, -1.45, 1.05)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S01", total_f)


# ==============================================================================
# SHOT S02 POLISHED: Sentakan Kaki Jelas + Anti-Moon-Halo + Gerak Cemas Dinamis
# ==============================================================================
def build_S02():
    total_f = 305
    reset_shot_scene(total_f, bg_color=(0.015, 0.022, 0.042), bg_strength=0.25, exposure=0.08)
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    root, blanket, cuff = pose_character_lying_on_bed()
    head = find_obj("Head_Pivot")
    eye_l, eye_r = find_obj("Eye_L"), find_obj("Eye_R")
    brow_l, brow_r = find_obj("Brow_L"), find_obj("Brow_R")
    mouth = find_obj("Mouth_Clay")

    # Tambah tonjolan kaki di balik selimut yang menyentak keras di 0.35s - 1.15s
    blanket.keyframe_insert("location", frame=1)
    blanket.keyframe_insert("rotation_euler", frame=1)
    blanket.keyframe_insert("scale", frame=1)

    blanket.location = (-0.15, 0.16, 0.96)
    blanket.rotation_euler = (math.radians(-22.0), math.radians(5.0), 0.0)
    blanket.scale = (1.36, 1.32, 0.32)
    blanket.keyframe_insert("location", frame=f_at(0.65))
    blanket.keyframe_insert("rotation_euler", frame=f_at(0.65))
    blanket.keyframe_insert("scale", frame=f_at(0.65))

    blanket.location = (-0.15, 0.25, 0.72)
    blanket.rotation_euler = (0.0, 0.0, 0.0)
    blanket.scale = (1.36, 1.32, 0.24)
    blanket.keyframe_insert("location", frame=f_at(1.35))
    blanket.keyframe_insert("rotation_euler", frame=f_at(1.35))
    blanket.keyframe_insert("scale", frame=f_at(1.35))

    # Terlonjak bangun
    root.keyframe_insert("location", frame=1)
    root.keyframe_insert("rotation_euler", frame=1)
    root.keyframe_insert("location", frame=f_at(0.65))
    root.keyframe_insert("rotation_euler", frame=f_at(0.65))

    root.location = (-0.15, 0.24, 0.35)
    root.rotation_euler = (math.radians(-18.0), 0.0, 0.0)
    root.keyframe_insert("location", frame=f_at(1.40))
    root.keyframe_insert("rotation_euler", frame=f_at(1.40))

    # Napas deg-degan + kepala gelisah melirik di 50%-100% agar 3 frame akhir hidup
    for idx, t in enumerate((1.9, 2.4, 2.9, 3.5, 4.1, 4.7, 5.05)):
        dz = 0.032 if idx % 2 == 0 else 0.0
        root.location = (-0.15, 0.24, 0.35 + dz)
        root.keyframe_insert("location", frame=min(total_f, f_at(t)))

    head.rotation_euler = (0.0, 0.0, 0.0)
    head.keyframe_insert("rotation_euler", frame=f_at(1.4))
    head.rotation_euler = (math.radians(-6.0), 0.0, math.radians(16.0))
    head.keyframe_insert("rotation_euler", frame=f_at(2.7))
    head.rotation_euler = (math.radians(-4.0), 0.0, math.radians(-14.0))
    head.keyframe_insert("rotation_euler", frame=f_at(4.0))
    head.rotation_euler = (0.0, 0.0, math.radians(4.0))
    head.keyframe_insert("rotation_euler", frame=total_f)

    for eye in (eye_l, eye_r):
        eye.scale = (0.024, 0.018, 0.005)
        eye.keyframe_insert("scale", frame=1)
        eye.keyframe_insert("scale", frame=f_at(0.65))
        eye.scale = (0.032, 0.022, 0.034)
        eye.keyframe_insert("scale", frame=f_at(1.05))

    brow_l.keyframe_insert("location", frame=f_at(0.65))
    brow_r.keyframe_insert("location", frame=f_at(0.65))
    brow_l.location.z += 0.028
    brow_r.location.z += 0.028
    brow_l.rotation_euler = (0.0, math.radians(108.0), 0.0)
    brow_r.rotation_euler = (0.0, math.radians(72.0), 0.0)
    brow_l.keyframe_insert("location", frame=f_at(1.1))
    brow_r.keyframe_insert("location", frame=f_at(1.1))
    brow_l.keyframe_insert("rotation_euler", frame=f_at(1.1))
    brow_r.keyframe_insert("rotation_euler", frame=f_at(1.1))

    mouth.scale = (0.034, 0.015, 0.012)
    mouth.keyframe_insert("scale", frame=f_at(0.65))
    mouth.scale = (0.038, 0.018, 0.034)
    mouth.keyframe_insert("scale", frame=f_at(1.1))

    add_area_light("S02_Face_Fill", (-0.55, -0.8, 1.55), (68, 0, -25), 34.0, 0.9, (0.95, 0.88, 0.82))

    # Geser kamera ke kanan (X = +0.58) supaya Poster Moon TIDAK nempel di atas kepala!
    cam, tgt = make_camera("Cam_S02", (0.72, -1.05, 0.98), (-0.15, 0.12, 0.78), lens=34.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    cam.location = (0.68, -0.95, 1.08)
    tgt.location = (-0.15, 0.15, 0.90)
    cam.keyframe_insert("location", frame=f_at(0.85))
    tgt.keyframe_insert("location", frame=f_at(0.85))

    # Whip-tilt 3/4 dari kanan ke wajah kaget (poster geser bersih ke kiri atas)
    cam.location = (0.62, -0.68, 1.58)
    tgt.location = (-0.15, 0.58, 1.46)
    cam.keyframe_insert("location", frame=f_at(1.65))
    tgt.keyframe_insert("location", frame=f_at(1.65))

    cam.location = (0.48, -0.52, 1.62)
    tgt.location = (-0.15, 0.62, 1.48)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S02", total_f)


# ==============================================================================
# SHOT S03 POLISHED: Pose Duduk Seamless (Lutut Clay Menyatu)
# ==============================================================================
def build_S03():
    total_f = 323
    reset_shot_scene(total_f, bg_color=(0.015, 0.022, 0.042), bg_strength=0.25, exposure=0.08)
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    root = pose_character_sitting_on_bed_edge()
    head = find_obj("Head_Pivot")

    head.rotation_euler = (0.0, 0.0, 0.0)
    head.keyframe_insert("rotation_euler", frame=1)
    head.rotation_euler = (0.0, 0.0, math.radians(28.0))
    head.keyframe_insert("rotation_euler", frame=f_at(1.6))
    head.rotation_euler = (0.0, 0.0, math.radians(-26.0))
    head.keyframe_insert("rotation_euler", frame=f_at(3.4))
    head.rotation_euler = (math.radians(4.0), 0.0, 0.0)
    head.keyframe_insert("rotation_euler", frame=total_f)

    add_area_light("S03_Char_Key", (0.85, -1.35, 1.75), (65, 0, 28), 42.0, 1.1, (1.0, 0.90, 0.78))

    cam, tgt = make_camera("Cam_S03", (-0.95, -2.15, 1.38), (-0.05, 0.15, 0.95), lens=32.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    cam.location = (0.85, -2.25, 1.42)
    tgt.location = (-0.05, 0.25, 0.98)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S03", total_f)


# ==============================================================================
# SHOT S04 POLISHED: Bebas White Blowout + Staggered 10 Figur + Menyala Bertahap
# ==============================================================================
def build_S04():
    total_f = 344
    reset_shot_scene(total_f, bg_color=(0.022, 0.028, 0.044), bg_strength=0.35, exposure=0.10)
    append_collection(CHAR_BLEND, "Char_MiniStat_Clay")
    remove_qa_cameras()

    col_stage = bpy.data.collections.new("Stage_Stats_70pct")
    bpy.context.scene.collection.children.link(col_stage)

    mat_floor = make_clay_mat("Mat_Stage_Floor", (0.08, 0.10, 0.14), roughness=0.82, bump_str=0.02)
    mat_plinth = make_clay_mat("Mat_Stage_Plinth", (0.14, 0.17, 0.23), roughness=0.72, bump_str=0.025)
    mat_wall = make_clay_mat("Mat_Stage_Wall", (0.07, 0.09, 0.14), roughness=0.88, bump_str=0.02)
    mat_dim = make_clay_mat("Mat_Mini_Dim", (0.28, 0.31, 0.38), roughness=0.72, bump_str=0.04)

    bpy.ops.mesh.primitive_plane_add(size=16.0, location=(0.0, 0.0, 0.0))
    fl = bpy.context.active_object; fl.name = "Stage_Floor"; fl.data.materials.append(mat_floor); col_stage.objects.link(fl)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.35, 0.08))
    pl = bpy.context.active_object; pl.name = "Stage_Plinth"; pl.scale = (2.25, 1.55, 0.16)
    pl.data.materials.append(mat_plinth); col_stage.objects.link(pl)

    # Undakan baris belakang lebih tinggi agar 10 figur terpisah jelas
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.68, 0.28))
    step = bpy.context.active_object; step.name = "Stage_Step2"; step.scale = (2.15, 0.68, 0.24)
    step.data.materials.append(mat_plinth); col_stage.objects.link(step)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 2.5, 1.8))
    wl = bpy.context.active_object; wl.name = "Stage_Backdrop"; wl.scale = (7.0, 0.1, 4.4)
    wl.data.materials.append(mat_wall); col_stage.objects.link(wl)
    for px in (-1.2, -0.6, 0.0, 0.6, 1.2):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, 2.42, 1.8))
        pil = bpy.context.active_object; pil.name = f"Stage_Rib_{px:.1f}"; pil.scale = (0.05, 0.05, 4.2)
        pil.data.materials.append(mat_plinth); col_stage.objects.link(pil)

    src_mini = find_obj("MiniStat_Root")
    src_mini.location = (0.0, 12.0, -6.0)

    # 10 figur zig-zag (staggered) agar 100% terpisah & mudah dihitung 7 dari 10!
    coords = []
    # Baris belakang (5 figur di atas undakan, digeser sedikit +0.08 X)
    for col_i in range(5):
        coords.append((-0.64 + col_i * 0.36, 0.68, 0.40))
    # Baris depan (5 figur di depan, digeser -0.08 X)
    for col_i in range(5):
        coords.append((-0.80 + col_i * 0.36, -0.06, 0.16))

    for i, (mx, my, mz) in enumerate(coords):
        fig = duplicate_hierarchy(src_mini, col_stage, (mx, my, mz), f"{i:02d}", scale=(0.64, 0.64, 0.64))
        is_lit = i < 7

        if is_lit:
            m_anim, mix_node, bsdf_node = make_animatable_stat_mat(f"Mat_Mini_Lit_{i:02d}")
            for ch in fig.children:
                ch.data.materials.clear()
                ch.data.materials.append(m_anim)

            t_pop = 0.85 + i * 0.44
            f0 = f_at(t_pop)
            f1 = f_at(t_pop + 0.18)
            f2 = f_at(t_pop + 0.36)

            # Mulai redup & diam -> lalu menyala oranye hangat + lompat satu per satu
            mix_node.inputs["Factor"].default_value = 0.0
            mix_node.inputs["Factor"].keyframe_insert("default_value", frame=1)
            mix_node.inputs["Factor"].keyframe_insert("default_value", frame=f0)
            mix_node.inputs["Factor"].default_value = 1.0
            mix_node.inputs["Factor"].keyframe_insert("default_value", frame=f1)

            bsdf_node.inputs["Emission Strength"].default_value = 0.0
            bsdf_node.inputs["Emission Strength"].keyframe_insert("default_value", frame=1)
            bsdf_node.inputs["Emission Strength"].keyframe_insert("default_value", frame=f0)
            bsdf_node.inputs["Emission Strength"].default_value = 0.85
            bsdf_node.inputs["Emission Strength"].keyframe_insert("default_value", frame=f1)

            fig.location = (mx, my, mz)
            fig.scale = (0.62, 0.62, 0.62)
            fig.keyframe_insert("location", frame=1)
            fig.keyframe_insert("scale", frame=1)
            fig.keyframe_insert("location", frame=f0)
            fig.keyframe_insert("scale", frame=f0)

            fig.location = (mx, my, mz + 0.15)
            fig.scale = (0.74, 0.74, 0.74)
            fig.keyframe_insert("location", frame=f1)
            fig.keyframe_insert("scale", frame=f1)

            fig.location = (mx, my, mz + 0.02)
            fig.scale = (0.70, 0.70, 0.70)
            fig.keyframe_insert("location", frame=f2)
            fig.keyframe_insert("scale", frame=f2)
        else:
            for ch in fig.children:
                ch.data.materials.clear()
                ch.data.materials.append(mat_dim)

    # Semua Area Light dimatikan visible_camera/visible_glossy & Rim ditempatkan tinggi di luar FOV!
    add_area_light("S04_Key", (-1.9, -2.6, 3.0), (54, 0, -32), 200.0, 1.8, (1.0, 0.94, 0.86), hide_cam_gloss=True)
    add_area_light("S04_Fill", (2.1, -2.3, 2.0), (65, 0, 38), 70.0, 2.2, (0.72, 0.84, 1.0), hide_cam_gloss=True)
    add_area_light("S04_Rim", (0.0, 1.4, 3.6), (145, 0, 0), 150.0, 1.4, (0.60, 0.78, 1.0), hide_cam_gloss=True)

    # Sudut kamera sedikit lebih tinggi (High-Angle) supaya 2 baris zig-zag terpisah sempurna
    cam, tgt = make_camera("Cam_S04", (0.0, -3.55, 2.05), (0.0, 0.28, 0.48), lens=38.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.0, -3.05, 1.85)
    cam.keyframe_insert("location", frame=total_f)

    save_and_preview("S04", total_f)


# ==============================================================================
# SHOT S05 POLISHED: Anti-Moon-Halo + Framing Telinga Aman
# ==============================================================================
def build_S05():
    total_f = 166
    reset_shot_scene(total_f, bg_color=(0.015, 0.022, 0.042), bg_strength=0.25, exposure=0.10)
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    root = pose_character_sitting_on_bed_edge()
    head = find_obj("Head_Pivot")
    brow_l, brow_r = find_obj("Brow_L"), find_obj("Brow_R")

    head.rotation_euler = (0.0, 0.0, 0.0)
    head.keyframe_insert("rotation_euler", frame=1)
    head.rotation_euler = (math.radians(-4.0), math.radians(10.0), math.radians(-6.0))
    head.keyframe_insert("rotation_euler", frame=f_at(0.65))
    head.keyframe_insert("rotation_euler", frame=total_f)

    brow_l.keyframe_insert("location", frame=1)
    brow_r.keyframe_insert("location", frame=1)
    brow_l.location.z += 0.030
    brow_l.rotation_euler = (0.0, math.radians(102.0), 0.0)
    brow_r.location.z -= 0.008
    brow_l.keyframe_insert("location", frame=f_at(0.55))
    brow_l.keyframe_insert("rotation_euler", frame=f_at(0.55))
    brow_r.keyframe_insert("location", frame=f_at(0.55))

    add_area_light("S05_Key", (0.65, -1.25, 1.65), (65, 0, 24), 48.0, 0.9, (1.0, 0.92, 0.84))

    # Geser sedikit ke kanan agar Poster Moon geser keluar dari atas rambut + framing akhir tidak memotong telinga
    cam, tgt = make_camera("Cam_S05", (0.26, -1.62, 1.42), (-0.15, -0.22, 1.32), lens=38.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.12, -1.08, 1.38)
    cam.keyframe_insert("location", frame=f_at(1.2))
    cam.location = (0.10, -1.04, 1.38)
    cam.keyframe_insert("location", frame=total_f)

    save_and_preview("S05", total_f)


def main():
    for old_png in glob.glob(os.path.join(QA_TMP_DIR, "*.png")):
        os.remove(old_png)

    build_S01()
    build_S02()
    build_S03()
    build_S04()
    build_S05()
    print("[ALL DONE] Batch 1 POLISHED (S01-S05) selesai!")


if __name__ == "__main__":
    main()
