"""Buka ulang tiap .blend: gambar ter-pack, driver sah, kontrol root. blender -b --factory-startup -P scripts/validasi.py"""
from pathlib import Path
import bpy
bad = 0
for p in sorted((Path(__file__).resolve().parents[1] / "assets").rglob("*.blend")):
    bpy.ops.wm.open_mainfile(filepath=str(p))
    bpy.context.view_layer.update()
    e = [f"gambar tidak ter-pack: {i.name}" for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
    n = 0
    own = list(bpy.data.objects) + list(bpy.data.lights) + [m.node_tree for m in bpy.data.materials if m.node_tree] + list(bpy.data.shape_keys)
    for o in own:
        for f in (o.animation_data.drivers if o.animation_data else []):
            n += 1
            if not f.driver.is_valid or not f.driver.is_simple_expression and f.driver.type == "SCRIPTED":
                e.append(f"driver {o.name} {f.data_path}: {f.driver.expression}")
    dg = bpy.context.evaluated_depsgraph_get()
    tri = sum(len(i.object.data.polygons) for i in dg.object_instances if i.object.type == "MESH")
    e += [f"library luar: {l.filepath}" for l in bpy.data.libraries]
    bad += len(e)
    print("CEK", p.name, f"{p.stat().st_size / 1e6:.2f}MB driver={n} face={tri} koleksi={[c.name for c in bpy.data.collections]}", "OK" if not e else e[:6])
    for r in bpy.data.objects:
        if r.name.endswith("_Root"):
            print("   ", r.name, [k for k in r.keys() if isinstance(r[k], float)])
raise SystemExit(1 if bad else 0)
