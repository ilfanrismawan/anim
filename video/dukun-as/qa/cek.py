"""Cek aset: blender -b --factory-startup -P qa/cek.py"""
import bpy, glob, os
for f in sorted(glob.glob("D:/Anim/video/dukun-as/assets/*.blend")):
    bpy.ops.wm.open_mainfile(filepath=f); s = bpy.context.scene
    hil = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    tanpa = [o.name for o in bpy.data.objects if o.type == "MESH" and not any(o.data.materials)]
    luar = sorted({i.filepath for i in bpy.data.images if i.source == "FILE" and "dukun-as" not in i.filepath})
    lilin = len([o for o in bpy.data.objects if o.name.startswith("L42_") and "Lilin_Api" in o.name])
    seg = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("@@", os.path.basename(f), f"{os.path.getsize(f)/1e6:.1f}MB fps={s.render.fps} {s.render.resolution_x}x{s.render.resolution_y} {s.render.engine} poligon={seg} hilang={hil} tanpa_material={tanpa} luar={luar} pustaka={len(bpy.data.libraries)} lilin={lilin}")
