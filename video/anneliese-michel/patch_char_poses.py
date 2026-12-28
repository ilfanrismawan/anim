import bpy, math, pathlib

PROJ = pathlib.Path(r"D:\Anim\video\anneliese-michel")
SHOTS_DIR = PROJ / "shots"

# 1. S08: Buat Anneliese duduk/meringkuk di lantai kolong meja (bukan berdiri kecil)
p08 = SHOTS_DIR / "shot_S08.blend"
bpy.ops.wm.open_mainfile(filepath=str(p08))
root = bpy.data.objects.get("Char_Anneliese_Root")
if root:
    root.scale = (0.85, 0.85, 0.85)
    root.location = (0.04, 0.25, -0.58)  # turunkan pinggul ke lantai (pose duduk/meringkuk)
    root.rotation_euler = (math.radians(18), 0, math.radians(12))
    # Sembunyikan kaki bawah agar tidak menembus lantai
    for o in bpy.data.objects:
        if any(k in o.name for k in ("Shin_", "Shoe_")):
            o.scale = (0.001, 0.001, 0.001)
bpy.ops.wm.save_as_mainfile(filepath=str(p08))
print("[FIXED] shot_S08.blend")

# 2. S15: Geser sedikit Pastor & Ayah agar lengan tidak clipping
p15 = SHOTS_DIR / "shot_S15.blend"
bpy.ops.wm.open_mainfile(filepath=str(p15))
p_root = bpy.data.objects.get("Char_Pastor_Root")
a_root = bpy.data.objects.get("Char_Ayah_Root")
if p_root: p_root.location.x = -0.48
if a_root: a_root.location.x = 0.48
bpy.ops.wm.save_as_mainfile(filepath=str(p15))
print("[FIXED] shot_S15.blend")

# 3. S18: Angkat kamera sedikit + tambah rim light agar Hakim terlihat jelas di belakang meja
p18 = SHOTS_DIR / "shot_S18.blend"
bpy.ops.wm.open_mainfile(filepath=str(p18))
h_root = bpy.data.objects.get("Char_Hakim_Root")
if h_root:
    h_root.location = (0.0, 0.62, -0.05)
tgt = bpy.data.objects.get("CamTarget")
if tgt:
    tgt.animation_data_clear()
    tgt.location = (0.0, 0.15, 1.05)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.0, 0.20, 1.08)
    tgt.keyframe_insert("location", frame=bpy.context.scene.frame_end)
cam = bpy.context.scene.camera
if cam:
    cam.animation_data_clear()
    cam.location = (0.0, -1.22, 1.48)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.0, -0.92, 1.38)
    cam.keyframe_insert("location", frame=bpy.context.scene.frame_end)
# Tambah cahaya lembut di wajah & bahu Hakim
ld = bpy.data.lights.new("JudgeKey", "AREA")
ld.energy = 65
ld.color = (1.0, 0.9, 0.78)
ld.size = 0.9
lo = bpy.data.objects.new("JudgeKey", ld)
bpy.context.collection.objects.link(lo)
lo.location = (0.35, -0.2, 1.85)
lo.rotation_euler = (math.radians(52), 0, math.radians(15))
bpy.ops.wm.save_as_mainfile(filepath=str(p18))
print("[FIXED] shot_S18.blend")
