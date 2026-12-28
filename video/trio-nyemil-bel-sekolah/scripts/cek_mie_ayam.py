"""Periksa isi CHR_MieAyam.blend (hanya baca)."""
import bpy
F = "D:/Anim/video/ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/CHR_MieAyam.blend"
bpy.ops.wm.open_mainfile(filepath=F)
from mathutils import Vector as V
print("QA scene", [(s.name, s.render.fps, s.frame_start, s.frame_end) for s in bpy.data.scenes], "lib", [l.filepath for l in bpy.data.libraries], "img", [(i.name, i.filepath, bool(i.packed_file), i.has_data) for i in bpy.data.images])
for c in bpy.data.collections:
    P = [o.matrix_world @ V(b) for o in c.all_objects if o.type == "MESH" for b in o.bound_box]
    if P: print("QA col", c.name, len(c.all_objects), [round(min(p[i] for p in P), 3) for i in range(3)], [round(max(p[i] for p in P), 3) for i in range(3)], "anak", [x.name for x in c.children])
for o in bpy.data.objects:
    k = {a: (round(o[a], 3) if isinstance(o[a], float) else o[a]) for a in o.keys() if isinstance(o[a], (int, float, str))}
    if k or o.type in ("ARMATURE", "EMPTY") or (o.type == "MESH" and o.data.shape_keys):
        print("QA obj", o.name, o.type, o.parent and o.parent.name, [round(x, 3) for x in o.matrix_world.translation], k, [x.name for x in o.data.shape_keys.key_blocks] if o.type == "MESH" and o.data.shape_keys else "", [b.name for b in o.data.bones] if o.type == "ARMATURE" else "")
print("QA mesh", [o.name for o in bpy.data.objects if o.type not in ("EMPTY", "ARMATURE")])
bad = [f"{i.name}:{f.data_path}" for i in list(bpy.data.objects) + [m.data for m in bpy.data.objects if m.data] if i.animation_data for f in i.animation_data.drivers if not f.driver.is_valid]
print("QA driver rusak", bad, "aksi", [a.name for a in bpy.data.actions])
