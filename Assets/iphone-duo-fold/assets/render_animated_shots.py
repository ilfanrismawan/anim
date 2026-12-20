import bpy
import os
import json
import shutil
from mathutils import Vector

# ==========================================
# 1. PEMETAAN NARASI KE 20 SHOT ANIMASI (60 FPS)
# ==========================================
FPS = 60

SHOT_TIMELINE = [
    (1,  0.0,  3.5,  140.0, 0.0,   (0.24, -0.26, 0.16),  (0.18, -0.22, 0.14), (0, 0, 0.01), 50, "three_quarter", "push_in",     "wide",             "ieu ipon Duo. Layarnya bisa dibuka dan dilipat seperti buku."),
    (2,  3.5,  6.5,  0.0,   45.0,  (0.0, -0.24, 0.12),   (0.0, -0.16, 0.06),  (0, 0, 0.01), 65, "front_hero",    "dolly_track", "close_up",         "Coba liat bagian tengahnya, tempat layar ditekuk."),
    (3,  6.5,  9.5,  45.0,  110.0, (-0.14, -0.16, 0.08), (-0.10, -0.13, 0.05),(0, 0, 0.01), 75, "macro_hinge",   "orbit_right", "extreme_close_up", "Kenapa layarnya tidak pecah saat dilipat?"),
    (4,  9.5,  13.5, 110.0, 30.0,  (0.16, -0.18, -0.06), (0.20, -0.24, 0.10), (0, 0, 0.01), 45, "low_dramatic",  "tilt_up",     "medium",           "INNAMMAA SYUDUDUU!! Rahasianya ada di dua tempat! Eskoli inaskalay!!"),
    (5,  13.5, 17.5, 30.0,  85.0,  (0.0, -0.28, 0.24),   (0.0, -0.22, 0.16),  (0, 0, 0.0),  50, "top_down",      "pull_out",    "wide",             "1. engsel, dan 2. lapisan layarnya."),
    (6,  17.5, 21.5, 85.0,  60.0,  (0.08, -0.12, 0.04),  (-0.08, -0.12, 0.04),(0, 0, 0.01), 85, "macro_hinge",   "pan_left",    "extreme_close_up", "Engsel ini dibuat dari lebih dari seratus bagian kecil."),
    (7,  21.5, 25.5, 45.0,  0.0,   (0.0, -0.22, 0.08),   (0.0, -0.18, 0.05),  (0, 0, 0.01), 60, "front_hero",    "push_in",     "medium",           "Saat ponsel terbuka, engsel menahan bagian tengah layar tetap rata."),
    (8,  25.5, 29.5, 0.0,   165.0, (-0.18, -0.18, 0.10), (-0.14, -0.14, 0.07),(0, 0, 0.01), 65, "three_quarter", "orbit_right", "close_up",         "Saat ditutup, bagian-bagian ini ikut bergerak bersama."),
    (9,  29.5, 33.0, 140.0, 180.0, (0.12, -0.12, 0.03),  (0.09, -0.10, 0.02), (0, 0, 0.01), 85, "side_profile",  "push_in",     "extreme_close_up", "Ada juga magnet yang membantu ponsel menutup."),
    (10, 33.0, 37.5, 180.0, 180.0, (0.16, 0.14, 0.08),   (-0.16, 0.14, 0.08), (0, 0, 0.01), 70, "rear_detail",   "pan_left",    "close_up",         "Penutup engselnya dibuat dengan printer 3D, dari titanium daur ulang."),
    (11, 37.5, 41.0, 25.0,  25.0,  (-0.22, 0.0, 0.04),   (-0.15, -0.02, 0.03),(0, 0, 0.01), 75, "side_profile",  "dolly_track", "close_up",         "Sekarang, intip layarnya dari samping."),
    (12, 41.0, 44.5, 35.0,  55.0,  (-0.14, -0.05, 0.03), (-0.12, -0.04, 0.02),(0, 0, 0.01), 90, "macro_hinge",   "push_in",     "extreme_close_up", "Ternyata, layarnya bukan satu lembar. Ada banyak lapisan tipis."),
    (13, 44.5, 48.5, 40.0,  40.0,  (-0.13, -0.04, 0.01), (-0.13, -0.04, 0.05),(0, 0, 0.01), 85, "low_dramatic",  "tilt_up",     "close_up",         "Paling bawah ada pelat titanium. Paling atas ada lapisan pelindung."),
    (14, 48.5, 52.5, 50.0,  50.0,  (0.13, -0.05, 0.04),  (0.11, -0.04, 0.03), (0, 0, 0.01), 85, "three_quarter", "static_hold", "extreme_close_up", "Di atas dan di bawah panel layar, ada kaca yang sangat kuat."),
    (15, 52.5, 55.5, 45.0,  75.0,  (-0.12, -0.03, 0.02), (-0.10, -0.02, 0.02),(0, 0, 0.01), 95, "macro_hinge",   "push_in",     "extreme_close_up", "Di antara lapisan, ada lem khusus."),
    (16, 55.5, 59.5, 30.0,  110.0, (-0.15, -0.06, 0.04), (-0.18, -0.08, 0.06),(0, 0, 0.01), 80, "side_profile",  "pull_out",    "close_up",         "Lem ini membuat lapisan bisa bergeser sedikit saat layar dilipat."),
    (17, 59.5, 64.5, 20.0,  130.0, (-0.11, -0.08, 0.02), (-0.14, -0.06, 0.03),(0, 0, 0.01), 90, "macro_hinge",   "orbit_right", "extreme_close_up", "Lihat ujungnya. Tiap lapisan bergeser tidak sama jauh. Mirip halaman buku tebal yang ditekuk."),
    (18, 64.5, 68.5, 130.0, 40.0,  (0.15, -0.14, 0.06),  (0.18, -0.18, 0.09), (0, 0, 0.01), 70, "three_quarter", "pull_out",    "medium",           "Karena bisa bergeser, layar tidak terlalu tegang saat ditekuk."),
    (19, 68.5, 72.5, 90.0,  15.0,  (-0.16, -0.20, 0.12), (0.0, -0.24, 0.14),  (0, 0, 0.01), 55, "front_hero",    "pan_left",    "medium",           "Jadi, engsel dan lapisan yang bisa bergeser bekerja bersama."),
    (20, 72.5, 76.5, 15.0,  0.0,   (0.20, -0.24, 0.14),  (0.26, -0.32, 0.18), (0, 0, 0.01), 50, "three_quarter", "pull_out",    "wide",             "Itulah rahasia layar yang bisa dilipat. KEPROK ATUHH!!")
]

def point_camera_at(cam_obj, target_point=(0, 0, 0.01)):
    direction = Vector(target_point) - cam_obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()

def set_bezier_interpolation(obj):
    if not obj or not obj.animation_data or not obj.animation_data.action:
        return
    action = obj.animation_data.action
    if hasattr(action, "fcurves"):
        for fc in action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
    elif hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = 'BEZIER'

def setup_render_engine():
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'

    available_engines = [item.identifier for item in scene.render.bl_rna.properties['engine'].enum_items]
    scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in available_engines else 'BLENDER_EEVEE'
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 16  # Dioptimalkan untuk render cepat 60fps

def encode_pngs_to_mp4_via_vse(frame_dir, mp4_output_path):
    """Menggabungkan urutan PNG menjadi MP4 menggunakan API strips/sequences Blender 5.x."""
    files = sorted([f for f in os.listdir(frame_dir) if f.endswith(".png")])
    if not files:
        return False

    vse_scene = bpy.data.scenes.new(name="VSE_Encoder")
    vse_scene.render.fps = FPS
    vse_scene.render.resolution_x = 1920
    vse_scene.render.resolution_y = 1080
    vse_scene.render.resolution_percentage = 100
    vse_scene.frame_start = 1
    vse_scene.frame_end = len(files)

    if hasattr(vse_scene.render.image_settings, "media_type"):
        vse_scene.render.image_settings.media_type = 'VIDEO'
    vse_scene.render.ffmpeg.format = 'MPEG4'
    vse_scene.render.ffmpeg.codec = 'H264'
    vse_scene.render.ffmpeg.constant_rate_factor = 'HIGH'
    vse_scene.render.filepath = mp4_output_path

    vse_scene.sequence_editor_create()
    seq_ed = vse_scene.sequence_editor
    # Kompatibilitas Blender 5.x (strips) vs versi lama (sequences)
    collection_target = seq_ed.strips if hasattr(seq_ed, "strips") else seq_ed.sequences

    strip = collection_target.new_image(
        name="ShotSeq",
        filepath=os.path.join(frame_dir, files[0]),
        channel=1,
        frame_start=1
    )
    for f in files[1:]:
        strip.elements.append(f)

    bpy.ops.render.render(animation=True, scene=vse_scene.name)
    bpy.data.scenes.remove(vse_scene)
    return True

def render_all_animated_shots():
    assets_dir = os.path.dirname(bpy.data.filepath)
    project_root = os.path.dirname(assets_dir)
    clips_dir = os.path.join(project_root, "previews", "animated_clips")
    os.makedirs(clips_dir, exist_ok=True)

    setup_render_engine()
    scene = bpy.context.scene
    master_ctrl = bpy.data.objects.get("CTRL_Master_Fold")

    col_name = "05_Production_Cameras"
    cam_col = bpy.data.collections.get(col_name) or bpy.data.collections.new(col_name)
    if col_name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(cam_col)

    plan_shots = []
    captions_list = []

    for item in SHOT_TIMELINE:
        shot_num, s_sec, e_sec, f_start, f_end, loc_start, loc_end, target, lens, ang, mov, sz, text = item
        shot_id = f"SHOT_{shot_num:02d}"
        cam_name = f"CAM_{shot_id}"

        f_in = int(round(s_sec * FPS)) + 1
        f_out = int(round(e_sec * FPS))
        expected_frames = (f_out - f_in) + 1
        dur_sec = round(e_sec - s_sec, 2)

        mp4_path = os.path.join(clips_dir, f"{shot_id}.mp4")
        temp_frame_dir = os.path.join(clips_dir, f"_tmp_{shot_id}")
        os.makedirs(temp_frame_dir, exist_ok=True)

        # Smart Resume: Cek apakah MP4 sudah ada atau PNG sudah lengkap
        existing_pngs = [f for f in os.listdir(temp_frame_dir) if f.endswith(".png")]

        if os.path.exists(mp4_path):
            print(f"[SKIP] {shot_id}.mp4 sudah selesai sebelumnya.")
        else:
            if len(existing_pngs) >= expected_frames:
                print(f"[RESUME] {shot_id} sudah memiliki {len(existing_pngs)} frame PNG lengkap, langsung encode ke MP4...")
            else:
                cam_obj = bpy.data.objects.get(cam_name)
                if not cam_obj:
                    cam_data = bpy.data.cameras.new(cam_name)
                    cam_obj = bpy.data.objects.new(cam_name, cam_data)
                    cam_col.objects.link(cam_obj)
                cam_obj.data.lens = lens

                cam_obj.animation_data_clear()
                if master_ctrl:
                    master_ctrl.animation_data_clear()

                scene.frame_set(f_in)
                cam_obj.location = loc_start
                point_camera_at(cam_obj, target)
                cam_obj.keyframe_insert(data_path="location", frame=f_in)
                cam_obj.keyframe_insert(data_path="rotation_euler", frame=f_in)

                if master_ctrl:
                    master_ctrl["Fold_Angle"] = float(f_start)
                    master_ctrl.keyframe_insert(data_path='["Fold_Angle"]', frame=f_in)

                scene.frame_set(f_out)
                cam_obj.location = loc_end
                point_camera_at(cam_obj, target)
                cam_obj.keyframe_insert(data_path="location", frame=f_out)
                cam_obj.keyframe_insert(data_path="rotation_euler", frame=f_out)

                if master_ctrl:
                    master_ctrl["Fold_Angle"] = float(f_end)
                    master_ctrl.keyframe_insert(data_path='["Fold_Angle"]', frame=f_out)

                set_bezier_interpolation(cam_obj)
                set_bezier_interpolation(master_ctrl)

                scene.camera = cam_obj
                scene.frame_start = f_in
                scene.frame_end = f_out
                scene.render.filepath = os.path.join(temp_frame_dir, "frame_")

                print(f"\n[1/2 RENDERING FRAMES] {shot_id} ({s_sec}s - {e_sec}s | Frames {f_in}-{f_out})")
                bpy.ops.render.render(animation=True)

            print(f"[2/2 ENCODING MP4] {shot_id} -> {mp4_path}")
            encoded = encode_pngs_to_mp4_via_vse(temp_frame_dir, mp4_path)

            if encoded and os.path.exists(mp4_path):
                shutil.rmtree(temp_frame_dir, ignore_errors=True)

        plan_shots.append({
            "id": shot_id,
            "shot_id": shot_id,
            "start_frame": f_in,
            "end_frame": f_out,
            "duration_sec": dur_sec,
            "angle_family": ang,
            "camera_move": mov,
            "shot_size": sz,
            "new_information": text,
            "lens_mm": lens,
            "render_file": f"previews/animated_clips/{shot_id}.mp4"
        })
        captions_list.append({
            "shot_id": shot_id,
            "start": s_sec,
            "end": e_sec,
            "text": text
        })

    with open(os.path.join(project_root, "shot_plan.json"), "w", encoding="utf-8") as f:
        json.dump({"project": "iphone-duo-fold", "fps": FPS, "width": 1920, "height": 1080, "shots": plan_shots}, f, indent=2)

    with open(os.path.join(project_root, "captions.json"), "w", encoding="utf-8") as f:
        json.dump({"captions": captions_list}, f, indent=2)

    print("\n=== SELURUH 20 KLIP VIDEO ANIMASI (.MP4) 60 FPS SELESAI DIRENDER! ===")

render_all_animated_shots()