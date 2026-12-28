import bpy
import math
import pathlib

PROJ = pathlib.Path(r"D:\Anim\video\anneliese-michel")
SHOTS_DIR = PROJ / "shots"

def get_or_create_mat(name, color, rough=0.4, metal=0.0, emit=None, emit_str=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat

def fix_s08():
    bpy.ops.wm.open_mainfile(filepath=str(SHOTS_DIR / "shot_S08.blend"))
    m_gold = get_or_create_mat("Gold", (1.0, 0.84, 0.35), rough=0.22, metal=0.85, emit=(1.0, 0.8, 0.3), emit_str=0.8)
    txt = bpy.data.objects.get("RitualeTxt")
    if txt:
        txt.data.materials.clear()
        txt.data.materials.append(m_gold)
        txt.location.z = 0.872
    bpy.ops.wm.save_as_mainfile(filepath=str(SHOTS_DIR / "shot_S08.blend"))
    print("[POLISHED] shot_S08.blend")

def fix_s15():
    bpy.ops.wm.open_mainfile(filepath=str(SHOTS_DIR / "shot_S15.blend"))
    sb = bpy.data.objects.get("SoundBlock")
    if sb:
        # Geser tatakan sedikit ke kanan-belakang agar tidak tumpang tindih dengan kepala palu
        sb.location = (0.14, -0.02, 0.812)
    bpy.ops.wm.save_as_mainfile(filepath=str(SHOTS_DIR / "shot_S15.blend"))
    print("[POLISHED] shot_S15.blend")

def fix_s17():
    bpy.ops.wm.open_mainfile(filepath=str(SHOTS_DIR / "shot_S17.blend"))
    m_mic = get_or_create_mat("MicMetal", (0.36, 0.38, 0.42), rough=0.25, metal=0.88)
    head = bpy.data.objects.get("MicHead")
    if head:
        bpy.data.objects.remove(head, do_unlink=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.032, location=(-0.12, -0.16, 1.05))
    nh = bpy.context.active_object
    nh.name = "MicHead"
    nh.scale = (0.95, 1.25, 0.95)
    nh.data.materials.append(m_mic)
    for p in nh.data.polygons:
        p.use_smooth = True
    bpy.ops.wm.save_as_mainfile(filepath=str(SHOTS_DIR / "shot_S17.blend"))
    print("[POLISHED] shot_S17.blend")

fix_s08()
fix_s15()
fix_s17()
