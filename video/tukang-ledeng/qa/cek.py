"""Cek aset: blender -b --factory-startup -P qa/cek.py"""
import bpy, glob, os
for f in sorted(glob.glob("D:/Anim/video/tukang-ledeng/assets/*.blend")):
    bpy.ops.wm.open_mainfile(filepath=f); s = bpy.context.scene
    hil = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    tanpa = [o.name for o in bpy.data.objects if o.type == "MESH" and not any(o.data.materials)]
    luar = sorted({i.filepath for i in bpy.data.images if i.source == "FILE" and "tukang-ledeng" not in i.filepath})
    seg = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("@@", os.path.basename(f), f"{os.path.getsize(f)/1e6:.1f}MB fps={s.render.fps} {s.render.resolution_x}x{s.render.resolution_y} {s.render.engine} poligon={seg} hilang={hil} tanpa_material={tanpa} luar={luar} pustaka={len(bpy.data.libraries)}")
    # hijau hanya untuk cangkir: warna dasar bahan yang hijaunya jelas dominan
    hj = set()
    for m in bpy.data.materials:
        if not m.users or not m.node_tree: continue
        for n in m.node_tree.nodes:
            for i in n.inputs:
                if i.type == "RGBA" and not i.is_linked:
                    r, g, b, _ = i.default_value
                    if g > .05 and g > 1.18 * max(r, b): hj.add(m.name)
    print("@@   hijau:", sorted(hj), "| koleksi:", len(bpy.data.collections))
