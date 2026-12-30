"""Kunci bentuk halus (subdivision) benda yang bentuknya tidak berubah, supaya Blender tidak menghitungnya ulang tiap frame.
Hanya di memori saat render; file .blend tidak disimpan. Benda bertulang, bershape-key animasi, atau modifier beranimasi dilewati."""
import bpy
AMAN = {"SUBSURF", "BEVEL", "SOLIDIFY", "WELD", "TRIANGULATE", "WEIGHTED_NORMAL", "EDGE_SPLIT"}
def beranimasi(id_, awalan=""):
    a = id_ and id_.animation_data
    if not a: return False
    if a.nla_tracks or any(d.data_path.startswith(awalan) for d in a.drivers): return True
    k = a.action
    return bool(k) and any(c.data_path.startswith(awalan) for l in k.layers for t in l.strips for b in t.channelbags for c in b.fcurves)
def kunci(s):
    calon, lewat = [], 0
    for o in s.objects:
        if o.type != "MESH" or not any(m.type == "SUBSURF" for m in o.modifiers): continue
        if any(m.type not in AMAN or m.show_render != m.show_viewport or (m.type == "SUBSURF" and m.levels != m.render_levels) for m in o.modifiers) \
           or beranimasi(o, "modifiers") or beranimasi(o.data) or beranimasi(o.data.shape_keys) or o.library: lewat += 1
        else: calon.append((o, o.hide_viewport))
    for o, _ in calon: o.hide_viewport = False                       # benda tersembunyi tidak dihitung Blender, jadi dibuka sebentar
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); baru = []
    for o, _ in calon:
        m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        if len(m.polygons) > len(o.data.polygons): baru.append((o, m))
        else: bpy.data.meshes.remove(m); lewat += 1                  # tidak ikut terhitung (mis. koleksi dimatikan): biarkan apa adanya
    for o, h in calon: o.hide_viewport = h
    for o, m in baru: o.modifiers.clear(); o.data = m
    print("KUNCI BENTUK", len(baru), "benda, dilewati", lewat, flush=True)
