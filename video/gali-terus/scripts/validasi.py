"""Cek semua .blend aset: driver valid, gambar ter-pack, kontrol bergerak, nama tidak bentrok, dan MAKAM/TIKET benar-benar tertutup di reveal=0."""
import sys, bpy
from pathlib import Path
A = Path(r"D:\Anim\video\gali-terus\assets"); err = []; nama = {}
for p in sorted(A.glob("*.blend")):
    bpy.ops.wm.open_mainfile(filepath=str(p)); up = bpy.context.view_layer.update; O = bpy.data.objects; nd = 0
    for b in [*O, *bpy.data.lights, *[m.node_tree for m in bpy.data.materials if m.node_tree]]:
        for f in (b.animation_data.drivers if b.animation_data else ()):
            nd += 1
            if not f.driver.is_valid or not f.driver.variables: err.append(f"{p.name}: driver {b.name} {f.data_path}")
    for i in bpy.data.images:
        if i.source == "FILE" and i.users and not i.packed_file: err.append(f"{p.name}: gambar {i.name} tidak ter-pack")
    for o in O:
        if o.name in nama: err.append(f"nama bentrok {o.name}: {nama[o.name]} / {p.name}")
        nama[o.name] = p.name
        if o.type == "EMPTY" and "reveal" in o:
            def snap(v):
                o["reveal"] = v; o.update_tag(); up(); return {x.name: (tuple(round(q, 4) for r in x.matrix_world for q in r), x.hide_render) for x in O}
            a, b = snap(0.), snap(1.); n = sum(a[k] != b[k] for k in a); print(f"  {o.name}: {n} objek berubah")
            if not n: err.append(f"{o.name}: reveal tidak menggerakkan apa pun")
            if o.name == "MAKAM_Root":
                snap(0.); t = max((x.matrix_world @ __import__("mathutils").Vector(c)).z for x in O if x.type == "MESH" and x.name.startswith("MKM_") for c in x.bound_box); print("  puncak nisan saat tertutup z =", round(t, 2)); t > -.08 and err.append("nisan masih di atas tanah")
            if o.name == "TIKET_Root":
                snap(0.); y = (O["TKT_Depan"].matrix_world.to_3x3() @ __import__("mathutils").Vector((0, 0, 1))).y; y < 0 and err.append("tiket menghadap depan saat tertutup")
            snap(0.)
    print(p.name, len(O), "objek", nd, "driver")
print("GAGAL" if err else "LULUS SEMUA"); [print(" -", e) for e in err]; sys.exit(bool(err))
