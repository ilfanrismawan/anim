"""Salinan scene untuk render penuh: modifier dibekukan jadi mesh pada tingkat detail RENDER (gambar sama, hitungan per frame jauh lebih ringan).
blender -b --factory-startup -P scripts/bekukan.py -- <folder tujuan> S01 S02 ...      File di scenes/ tidak diubah."""
import bpy, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index("--")+1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True)
def bekukan():
    """Lewat objek tiruan yang selalu terlihat: objek tersembunyi (ekspresi lain) tidak dihitung modifier-nya oleh Blender."""
    S = bpy.context.scene; col = bpy.data.collections.new("TMP"); S.collection.children.link(col); M = [o for o in bpy.data.objects if o.type == "MESH" and o.modifiers]; T = []; cache = {}
    for o in M:
        assert not (o.animation_data and any("modifiers" in d.data_path for d in o.animation_data.drivers)), o.name
        t = o.copy(); t.animation_data_clear(); t.hide_viewport = t.hide_render = False; col.objects.link(t); t.hide_set(False); T.append(t)
        for m in t.modifiers:
            if m.type == "SUBSURF": m.levels = m.render_levels
            m.show_viewport = m.show_render
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); baru = [bpy.data.meshes.new_from_object(t.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg) for t in T]
    for o, t, m in zip(M, T, baru):
        slot = [(s.link, s.material) for s in o.material_slots]; o.modifiers.clear(); o.data = m
        for s, (l, x) in zip(o.material_slots, slot): s.link = l; s.material = x
    for t in T: bpy.data.objects.remove(t, do_unlink=True)
    bpy.data.collections.remove(col); bpy.data.orphans_purge(do_recursive=True); return len(M)
for sid in a[1:]:
    t = time.time(); bpy.ops.wm.open_mainfile(filepath=str(R/"scenes"/f"shot_{sid}.blend")); S = bpy.context.scene; S.frame_set(1); n = bekukan(); S.render.use_persistent_data = True; S.render.use_simplify = False; p = out/f"shot_{sid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(p), copy=True, compress=True); sisa = sum(len(o.modifiers) for o in bpy.data.objects); print(f"BEKU {sid} {n} objek, sisa modifier {sisa}, {p.stat().st_size/1e6:.1f} MB {time.time()-t:.0f}s", flush=True)
