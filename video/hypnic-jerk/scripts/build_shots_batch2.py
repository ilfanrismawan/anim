import os
import math
import glob
import bpy

# ==============================================================================
# KONFIGURASI PROYEK — BATCH 2 (S06–S10 | 60 FPS | EEVEE 5.2+)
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


def add_point_light(name, loc, energy, color, radius=0.15):
    ld = bpy.data.lights.new(name, type="POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    bpy.context.scene.collection.objects.link(lo)
    return lo


def make_clay_mat(name, color, roughness=0.68, bump_str=0.04, emission_col=None, emission_str=0.0, metallic=0.0):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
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


def make_two_state_emissive_mat(name, col_a, col_b, em_a, em_b, str_a, str_b, roughness=0.58):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness

    mix_base = nt.nodes.new("ShaderNodeMix")
    mix_base.data_type = "RGBA"
    mix_base.inputs["Factor"].default_value = 0.0
    mix_base.inputs["A"].default_value = (*col_a, 1.0)
    mix_base.inputs["B"].default_value = (*col_b, 1.0)

    mix_em = nt.nodes.new("ShaderNodeMix")
    mix_em.data_type = "RGBA"
    mix_em.inputs["Factor"].default_value = 0.0
    mix_em.inputs["A"].default_value = (*em_a, 1.0)
    mix_em.inputs["B"].default_value = (*em_b, 1.0)

    set_input_safe(bsdf, ["Emission Strength"], str_a)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 38.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(mix_base.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(mix_em.outputs["Result"], bsdf.inputs["Emission Color"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, mix_base, mix_em, bsdf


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


def build_control_room_enclosure(col, center_x=0.0, accent_color=(0.20, 0.65, 1.0), accent_str=1.2):
    """Ruang kontrol otak berdimensi (anti-flat): dinding panel, rib vertikal, lantai, layar status."""
    mat_floor = make_clay_mat("Mat_CR_Floor", (0.08, 0.10, 0.14), roughness=0.72, bump_str=0.025)
    mat_wall = make_clay_mat("Mat_CR_Wall", (0.10, 0.12, 0.17), roughness=0.76, bump_str=0.02)
    mat_rib = make_clay_mat("Mat_CR_Rib", (0.16, 0.19, 0.25), roughness=0.58, bump_str=0.02, metallic=0.25)
    mat_strip = make_clay_mat("Mat_CR_Accent", accent_color, roughness=0.35, bump_str=0.0, emission_col=accent_color, emission_str=accent_str)

    # Floor
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(center_x, 0.0, 0.0))
    o = bpy.context.active_object; o.name = "CR_Floor"; o.data.materials.append(mat_floor); col.objects.link(o)

    # Back Wall + Side angled walls
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(center_x, 1.45, 1.5))
    o = bpy.context.active_object; o.name = "CR_BackWall"; o.scale = (4.8, 0.12, 3.2); o.data.materials.append(mat_wall); col.objects.link(o)

    for sx, ang in ((-1.85, 25), (1.85, -25)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(center_x + sx, 0.55, 1.5), rotation=(0, 0, math.radians(ang)))
        o = bpy.context.active_object; o.name = f"CR_SideWall_{sx:.1f}"; o.scale = (0.12, 2.6, 3.2); o.data.materials.append(mat_wall); col.objects.link(o)

    # Architectural vertical ribs + glowing telemetry strips
    for rx in (-1.2, -0.6, 0.0, 0.6, 1.2):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(center_x + rx, 1.36, 1.5))
        o = bpy.context.active_object; o.name = f"CR_Rib_{rx:.1f}"; o.scale = (0.09, 0.10, 3.0); o.data.materials.append(mat_rib); col.objects.link(o)

    # Horizontal glowing monitor bars on back wall
    for bz in (0.75, 1.38):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(center_x, 1.37, bz))
        o = bpy.context.active_object; o.name = f"CR_LightStrip_{bz:.2f}"; o.scale = (2.8, 0.03, 0.045); o.data.materials.append(mat_strip); col.objects.link(o)

    return mat_strip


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
# SHOT S06 (338f): Nama Medis Hypnic Jerk — Portal Push-In ke Interior Otak
# ==============================================================================
def build_S06():
    total_f = 338
    reset_shot_scene(total_f, bg_color=(0.015, 0.022, 0.042), bg_strength=0.25, exposure=0.08)
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    append_collection(MECH_BLEND, "Mech_Brain_ControlRoom")
    remove_qa_cameras()

    # Sub-set 1 (0 - 2.35s): Karakter tenang rebahan di kasur, kamera push-in ke pelipis
    root, blanket, cuff = pose_character_lying_on_bed()
    for eye in (find_obj("Eye_L"), find_obj("Eye_R")):
        eye.scale = (0.024, 0.018, 0.005)  # Mata terpejam tenang

    # Sub-set 2 (2.40 - 5.64s): Ruang Kontrol Otak (Mode Tenang) di X = +18.0
    col_cr = bpy.data.collections.new("SubSet_BrainCalm")
    bpy.context.scene.collection.children.link(col_cr)
    build_control_room_enclosure(col_cr, center_x=18.0, accent_color=(0.20, 0.72, 1.0), accent_str=1.3)

    brain_root = find_obj("BrainControl_Root")
    brain_root.location = (18.0, 0.0, 0.0)
    brain_root.scale = (1.35, 1.35, 1.35)

    # Redupkan alarm merah jadi mode standby tenang di S06
    mat_alarm_off = make_clay_mat("Mat_Alarm_Standby", (0.35, 0.14, 0.14), roughness=0.35, bump_str=0.01)
    alarm_obj = find_obj("Alarm_Beacon")
    alarm_obj.data.materials.clear()
    alarm_obj.data.materials.append(mat_alarm_off)

    # Otak mengambang/bernapas halus
    brain_root.keyframe_insert("location", frame=f_at(2.4))
    brain_root.location = (18.0, 0.0, 0.04)
    brain_root.keyframe_insert("location", frame=f_at(4.0))
    brain_root.location = (18.0, 0.0, 0.0)
    brain_root.keyframe_insert("location", frame=total_f)

    add_area_light("CR_Key_Calm", (16.4, -2.2, 2.4), (58, 0, -28), 165.0, 1.6, (0.88, 0.94, 1.0))
    add_area_light("CR_Rim_Cyan", (19.6, 0.8, 2.2), (118, 0, 52), 140.0, 1.4, (0.30, 0.76, 1.0))

    # Kamera: Push-in ke pelipis -> CONSTANT cut masuk ke ruang otak + slow reveal orbit
    cam, tgt = make_camera("Cam_S06", (0.42, 0.25, 1.48), (-0.15, 1.25, 0.82), lens=34.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    cam.location = (0.04, 0.96, 1.02)
    tgt.location = (-0.15, 1.28, 0.84)
    cam.keyframe_insert("location", frame=f_at(2.35))
    tgt.keyframe_insert("location", frame=f_at(2.35))

    set_interpolation_at_frame(cam, f_at(2.35), "CONSTANT")
    set_interpolation_at_frame(tgt, f_at(2.35), "CONSTANT")

    f_cut = f_at(2.40)
    cam.location = (17.2, -2.55, 1.32)
    tgt.location = (18.0, 0.0, 0.85)
    cam.keyframe_insert("location", frame=f_cut)
    tgt.keyframe_insert("location", frame=f_cut)

    cam.location = (18.7, -2.15, 1.22)
    tgt.location = (18.0, 0.0, 0.88)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S06", total_f)


# ==============================================================================
# SHOT S07 (420f): X-Ray Reveal Otot Badan Lemes (Oranye Tegang -> Biru Rileks)
# ==============================================================================
def build_S07():
    total_f = 420
    reset_shot_scene(total_f, bg_color=(0.012, 0.020, 0.040), bg_strength=0.30, exposure=0.08)
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    col_xr = bpy.data.collections.new("Stage_XRay_Muscles")
    bpy.context.scene.collection.children.link(col_xr)

    # Backdrop lab anatomi stylized (berdimensi, anti-flat)
    mat_bg_wall = make_clay_mat("Mat_XR_Wall", (0.05, 0.07, 0.12), roughness=0.82, bump_str=0.02)
    mat_bg_ring = make_clay_mat("Mat_XR_Ring", (0.14, 0.24, 0.42), roughness=0.55, bump_str=0.01, emission_col=(0.18, 0.45, 0.85), emission_str=0.55)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 1.8, 1.0))
    w = bpy.context.active_object; w.name = "XR_BackWall"; w.scale = (5.0, 0.1, 4.5); w.data.materials.append(mat_bg_wall); col_xr.objects.link(w)

    # Cincin horizon medis di belakang karakter (memberi rasa skala & kedalaman)
    for idx, rz in enumerate((0.25, 0.65, 1.05, 1.45)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.95, minor_radius=0.012, location=(0.0, 0.35, rz))
        rg = bpy.context.active_object; rg.name = f"XR_Ring_{idx}"; rg.data.materials.append(mat_bg_ring); col_xr.objects.link(rg)

    # Karakter berdiri di tengah (siluet gelap lembut + zona otot menyala berubah warna)
    root = find_obj("Character_Root")
    root.location = (0.0, 0.0, 0.0)

    mat_shell = make_clay_mat("Mat_XR_Shell", (0.10, 0.14, 0.22), roughness=0.65, bump_str=0.03)
    # Material otot zona atas (bahu/torso/lengan) & bawah (kaki) berubah bertahap Oranye -> Biru Rileks
    mat_upper, mix_ub, mix_ue, bsdf_u = make_two_state_emissive_mat(
        "Mat_Muscle_Upper",
        (0.95, 0.44, 0.14), (0.18, 0.56, 0.94),
        (1.0, 0.40, 0.10), (0.15, 0.55, 0.98),
        1.25, 0.85,
    )
    mat_lower, mix_lb, mix_le, bsdf_l = make_two_state_emissive_mat(
        "Mat_Muscle_Lower",
        (0.95, 0.44, 0.14), (0.18, 0.56, 0.94),
        (1.0, 0.40, 0.10), (0.15, 0.55, 0.98),
        1.25, 0.85,
    )

    upper_names = {"Torso_Clay", "Shirt_Hem", "Shoulder_L", "Shoulder_R", "UpperArm_L", "UpperArm_R", "Forearm_L", "Forearm_R"}
    lower_names = {"Pelvis_Clay", "Leg_L", "Leg_R"}

    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.name.startswith("XR_"):
            continue
        obj.data.materials.clear()
        if obj.name in upper_names:
            obj.data.materials.append(mat_upper)
        elif obj.name in lower_names:
            obj.data.materials.append(mat_lower)
        else:
            obj.data.materials.append(mat_shell)

    # Mata merem tenang
    for eye in (find_obj("Eye_L"), find_obj("Eye_R")):
        eye.scale = (0.024, 0.018, 0.005)

    # Animasi transisi warna otot bergelombang dari atas ke bawah (1.2s -> 6.0s)
    for mix_b, mix_e, bsdf, t0, t1 in (
        (mix_ub, mix_ue, bsdf_u, 1.2, 3.8),
        (mix_lb, mix_le, bsdf_l, 3.0, 5.8),
    ):
        for mn in (mix_b, mix_e):
            mn.inputs["Factor"].default_value = 0.0
            mn.inputs["Factor"].keyframe_insert("default_value", frame=1)
            mn.inputs["Factor"].keyframe_insert("default_value", frame=f_at(t0))
            mn.inputs["Factor"].default_value = 1.0
            mn.inputs["Factor"].keyframe_insert("default_value", frame=f_at(t1))
        bsdf.inputs["Emission Strength"].default_value = 1.25
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=1)
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f_at(t0))
        bsdf.inputs["Emission Strength"].default_value = 0.85
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f_at(t1))

    # Bahu & lengan sedikit melorot lemas seiring otot rileks
    for side in ("L", "R"):
        for part in (f"Shoulder_{side}", f"UpperArm_{side}", f"Forearm_{side}", f"Hand_{side}"):
            pobj = find_obj(part)
            pobj.keyframe_insert("location", frame=1)
            pobj.keyframe_insert("location", frame=f_at(1.5))
            pobj.location.z -= 0.045
            pobj.keyframe_insert("location", frame=f_at(5.5))

    add_area_light("XR_Key", (-1.5, -2.4, 2.2), (62, 0, -28), 110.0, 1.6, (0.78, 0.88, 1.0))
    add_area_light("XR_Rim", (1.6, 1.2, 2.0), (118, 0, 52), 140.0, 1.4, (0.35, 0.72, 1.0))

    # Tracking shot menyusuri tubuh dari bahu turun ke kaki, lalu pullback sedikit memperlihatkan seluruh tubuh biru rileks
    cam, tgt = make_camera("Cam_S07", (0.25, -2.05, 1.28), (0.0, 0.0, 1.05), lens=38.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    cam.location = (-0.18, -2.10, 0.65)
    tgt.location = (0.0, 0.0, 0.52)
    cam.keyframe_insert("location", frame=f_at(4.8))
    tgt.keyframe_insert("location", frame=f_at(4.8))

    cam.location = (0.0, -2.75, 0.92)
    tgt.location = (0.0, 0.0, 0.78)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S07", total_f)


# ==============================================================================
# SHOT S08 (342f): Macro Jantung Stylized — Detak Melambat Tenang
# ==============================================================================
def build_S08():
    total_f = 342
    reset_shot_scene(total_f, bg_color=(0.025, 0.012, 0.018), bg_strength=0.30, exposure=0.08)
    append_collection(MECH_BLEND, "Mech_Heart_Clay")
    remove_qa_cameras()

    col_chest = bpy.data.collections.new("Stage_Chest_Interior")
    bpy.context.scene.collection.children.link(col_chest)

    # Latar interior dada stylized dengan lengkungan tulang rusuk clay (anti-flat)
    mat_bg = make_clay_mat("Mat_Chest_Bg", (0.14, 0.04, 0.06), roughness=0.80, bump_str=0.03)
    mat_rib = make_clay_mat("Mat_Chest_Rib", (0.76, 0.70, 0.64), roughness=0.68, bump_str=0.03)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 1.5, 0.8))
    w = bpy.context.active_object; w.name = "Chest_BackWall"; w.scale = (5.0, 0.1, 4.5); w.data.materials.append(mat_bg); col_chest.objects.link(w)

    for i, rz in enumerate((0.28, 0.56, 0.84, 1.12, 1.40)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.036, location=(0.0, 0.45, rz))
        rb = bpy.context.active_object; rb.name = f"Chest_Rib_{i}"
        rb.scale = (1.15, 0.85, 1.0)
        rb.data.materials.append(mat_rib); col_chest.objects.link(rb)

    # Jantung di tengah frame (scale besar agar terbaca heroik di macro)
    heart = find_obj("Heart_Root")
    heart.location = (0.0, -0.05, -0.10)
    base_sc = 1.85
    heart.scale = (base_sc, base_sc, base_sc)

    # Animasi detak jantung: awal cepat (0.55s/beat) -> perlahan melambat (1.3s/beat)
    beat_times = [0.40, 0.95, 1.65, 2.55, 3.70, 5.05]
    heart.keyframe_insert("scale", frame=1)
    for bt in beat_times:
        f_pre = max(2, f_at(bt - 0.12))
        f_peak = f_at(bt)
        f_post = min(total_f, f_at(bt + 0.18))
        heart.scale = (base_sc, base_sc, base_sc)
        heart.keyframe_insert("scale", frame=f_pre)
        heart.scale = (base_sc * 1.14, base_sc * 1.14, base_sc * 1.12)
        heart.keyframe_insert("scale", frame=f_peak)
        heart.scale = (base_sc, base_sc, base_sc)
        heart.keyframe_insert("scale", frame=f_post)

    # Macro lighting lembut (energi terkontrol anti-blowout)
    add_area_light("S08_Key_Warm", (-1.1, -1.8, 1.6), (65, 0, -28), 65.0, 1.2, (1.0, 0.86, 0.82))
    add_area_light("S08_Rim_Cool", (1.2, 0.9, 1.4), (118, 0, 48), 85.0, 1.0, (0.45, 0.65, 1.0))

    # Subtle breathing push-in macro
    cam, tgt = make_camera("Cam_S08", (0.12, -1.95, 0.92), (0.0, -0.05, 0.86), lens=44.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.08, -1.58, 0.88)
    cam.keyframe_insert("location", frame=total_f)

    save_and_preview("S08", total_f)


# ==============================================================================
# SHOT S09 (341f): Ruang Kontrol Otak Panik — Indikator Merah Berkedip
# ==============================================================================
def build_S09():
    total_f = 341
    reset_shot_scene(total_f, bg_color=(0.015, 0.018, 0.032), bg_strength=0.25, exposure=0.06)
    append_collection(MECH_BLEND, "Mech_Brain_ControlRoom")
    remove_qa_cameras()

    col_cr = bpy.data.collections.new("Stage_BrainPanic")
    bpy.context.scene.collection.children.link(col_cr)
    mat_strip = build_control_room_enclosure(col_cr, center_x=0.0, accent_color=(0.20, 0.72, 1.0), accent_str=1.0)

    brain_root = find_obj("BrainControl_Root")
    brain_root.location = (0.0, 0.0, 0.0)
    brain_root.scale = (1.35, 1.35, 1.35)

    # Ganti material alarm beacon ke 2-state animatable (standby -> merah berkedip!)
    mat_al, mix_ab, mix_ae, bsdf_al = make_two_state_emissive_mat(
        "Mat_Alarm_Anim",
        (0.32, 0.14, 0.14), (1.0, 0.05, 0.04),
        (0.2, 0.05, 0.05), (1.0, 0.05, 0.03),
        0.1, 3.2, roughness=0.22,
    )
    alarm_obj = find_obj("Alarm_Beacon")
    alarm_obj.data.materials.clear()
    alarm_obj.data.materials.append(mat_al)

    # Cahaya alarm merah lokal (dikontrol <= 60W agar tidak blowout)
    red_pt = add_point_light("Light_Panic_Red", (0.0, -0.35, 0.82), 0.0, (1.0, 0.08, 0.06), radius=0.18)

    # 0 - 1.5s tenang -> 1.6s mulai berkedip panik merah + otak bergetar
    for mn in (mix_ab, mix_ae):
        mn.inputs["Factor"].default_value = 0.0
        mn.inputs["Factor"].keyframe_insert("default_value", frame=1)
        mn.inputs["Factor"].keyframe_insert("default_value", frame=f_at(1.5))

    bsdf_al.inputs["Emission Strength"].default_value = 0.1
    bsdf_al.inputs["Emission Strength"].keyframe_insert("default_value", frame=1)
    bsdf_al.inputs["Emission Strength"].keyframe_insert("default_value", frame=f_at(1.5))

    red_pt.data.energy = 0.0
    red_pt.data.keyframe_insert("energy", frame=1)
    red_pt.data.keyframe_insert("energy", frame=f_at(1.5))

    # Kedipan alarm makin cepat dari 1.6s ke 5.6s
    flash_times = [1.8, 2.2, 2.6, 3.0, 3.35, 3.7, 4.0, 4.3, 4.6, 4.9, 5.2, 5.5]
    for i, ft in enumerate(flash_times):
        fr = min(total_f, f_at(ft))
        on = (i % 2 == 0)
        val = 1.0 if on else 0.15
        for mn in (mix_ab, mix_ae):
            mn.inputs["Factor"].default_value = val
            mn.inputs["Factor"].keyframe_insert("default_value", frame=fr)
        bsdf_al.inputs["Emission Strength"].default_value = 3.2 if on else 0.4
        bsdf_al.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr)
        red_pt.data.energy = 52.0 if on else 6.0
        red_pt.data.keyframe_insert("energy", frame=fr)

    # Otak bergetar cemas mulai 2.0s
    brain_root.keyframe_insert("location", frame=1)
    brain_root.keyframe_insert("location", frame=f_at(1.8))
    for i in range(20):
        t = 2.0 + i * 0.18
        if t > 5.6:
            break
        dx = 0.032 if i % 2 == 0 else -0.032
        brain_root.location = (dx, 0.0, 0.015 if i % 3 == 0 else 0.0)
        brain_root.keyframe_insert("location", frame=min(total_f, f_at(t)))

    add_area_light("S09_Key", (-1.5, -2.2, 2.3), (58, 0, -28), 115.0, 1.5, (0.85, 0.90, 1.0))
    add_area_light("S09_Rim", (1.6, 1.0, 2.0), (120, 0, 50), 110.0, 1.4, (0.45, 0.68, 1.0))

    # Dolly-in tegang ke konsol & otak
    cam, tgt = make_camera("Cam_S09", (0.28, -2.65, 1.28), (0.0, -0.05, 0.85), lens=36.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.12, -1.78, 1.10)
    cam.keyframe_insert("location", frame=total_f)

    save_and_preview("S09", total_f)


# ==============================================================================
# SHOT S10 (109f): KLIMAKS "INNAMAA SYUDUDUU!!" — Bullet-Time Alarm -> Shocked Cut
# ==============================================================================
def build_S10():
    total_f = 109
    reset_shot_scene(total_f, bg_color=(0.025, 0.008, 0.012), bg_strength=0.25, exposure=0.08)
    append_collection(MECH_BLEND, "Mech_Brain_ControlRoom")
    append_collection(BED_BLEND, "Set_Bedroom_Master")
    append_collection(CHAR_BLEND, "Char_Protagonist_Clay")
    remove_qa_cameras()

    # Geser Bedroom + Karakter ke Sub-Set X = +18.0 (tanpa hide_render)
    for col_name in ("Set_Bedroom_Master", "Char_Protagonist_Clay"):
        col_ref = bpy.data.collections.get(col_name)
        if col_ref:
            # Geser root objects (yang tidak punya parent)
            for obj in col_ref.all_objects:
                if obj.parent is None:
                    obj.location.x += 18.0

    # 1. Sub-Set A (f1 - f62): Ruang Kontrol Otak — FULL RED ALERT + Bullet-Time Orbit
    col_cr = bpy.data.collections.new("SubSet_S10_Alarm")
    bpy.context.scene.collection.children.link(col_cr)
    build_control_room_enclosure(col_cr, center_x=0.0, accent_color=(1.0, 0.12, 0.08), accent_str=2.2)

    brain_root = find_obj("BrainControl_Root")
    brain_root.location = (0.0, 0.0, 0.0)
    brain_root.scale = (1.42, 1.42, 1.42)

    # Getaran cepat otak di puncak klimaks
    for f in range(1, 63, 4):
        dx = 0.045 if (f // 4) % 2 == 0 else -0.045
        dz = 0.025 if (f // 4) % 3 == 0 else 0.0
        brain_root.location = (dx, 0.0, dz)
        brain_root.keyframe_insert("location", frame=f)

    # Cahaya merah dramatis (terkontrol, anti-blowout)
    add_point_light("S10_Red_Siren", (0.0, -0.35, 0.85), 85.0, (1.0, 0.08, 0.06), radius=0.20)
    add_area_light("S10_Key", (-1.4, -2.0, 2.2), (58, 0, -28), 95.0, 1.4, (1.0, 0.78, 0.72))
    add_area_light("S10_Rim_Red", (1.5, 1.0, 2.0), (120, 0, 50), 140.0, 1.4, (1.0, 0.18, 0.14))

    # 2. Sub-Set B (f63 - f109): Extreme Close-Up Karakter Kaget Maksimal di Kamar (X = +18.0)
    root = find_obj("Character_Root")
    root.location = (18.0 - 0.15, 0.20, 0.35)
    root.rotation_euler = (math.radians(-12.0), 0.0, 0.0)

    for eye in (find_obj("Eye_L"), find_obj("Eye_R")):
        eye.scale = (0.036, 0.024, 0.038)  # Mata melotot maksimal!

    brow_l, brow_r = find_obj("Brow_L"), find_obj("Brow_R")
    brow_l.location.z += 0.038
    brow_r.location.z += 0.038
    brow_l.rotation_euler = (0.0, math.radians(114.0), 0.0)
    brow_r.rotation_euler = (0.0, math.radians(66.0), 0.0)

    mouth = find_obj("Mouth_Clay")
    mouth.scale = (0.044, 0.020, 0.042)  # Mulut O lebar kaget!

    # Lampu aksen merah lembut di wajah saat klimaks
    add_area_light("S10_Face_Key", (18.4, -1.0, 1.65), (65, 0, 20), 48.0, 0.9, (1.0, 0.90, 0.85))
    add_area_light("S10_Face_RedRim", (17.1, 0.3, 1.65), (80, 0, -65), 70.0, 0.8, (1.0, 0.18, 0.14))

    # Kamera: Bullet-Time Orbit (f1-f62) -> CONSTANT Smash-Cut ke Shocked Face (f63-f109)
    cam, tgt = make_camera("Cam_S10", (-1.15, -1.65, 1.18), (0.0, -0.05, 0.88), lens=36.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)

    # Mid-orbit point + micro shake
    cam.location = (0.05, -1.85, 1.05)
    tgt.location = (0.02, -0.05, 0.86)
    cam.keyframe_insert("location", frame=30)
    tgt.keyframe_insert("location", frame=30)

    cam.location = (1.15, -1.52, 1.15)
    tgt.location = (0.0, -0.05, 0.90)
    cam.keyframe_insert("location", frame=62)
    tgt.keyframe_insert("location", frame=62)

    set_interpolation_at_frame(cam, 62, "CONSTANT")
    set_interpolation_at_frame(tgt, 62, "CONSTANT")

    # Smash-Cut ke Shocked Face di f63 + rapid dramatic punch-in ke f109
    cam.location = (18.18, -0.68, 1.56)
    tgt.location = (17.85, 0.45, 1.50)
    cam.keyframe_insert("location", frame=63)
    tgt.keyframe_insert("location", frame=63)

    cam.location = (18.08, -0.45, 1.55)
    tgt.location = (17.85, 0.45, 1.52)
    cam.keyframe_insert("location", frame=total_f)
    tgt.keyframe_insert("location", frame=total_f)

    save_and_preview("S10", total_f)


def main():
    for old_png in glob.glob(os.path.join(QA_TMP_DIR, "*.png")):
        os.remove(old_png)

    build_S06()
    build_S07()
    build_S08()
    build_S09()
    build_S10()
    print("[ALL DONE] Batch 2 (S06-S10) .blend & 5-frame QA raw PNG selesai!")


if __name__ == "__main__":
    main()
