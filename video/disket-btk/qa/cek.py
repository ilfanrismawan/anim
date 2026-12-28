import bpy, glob, os
for f in sorted(glob.glob("D:/Anim/video/disket-btk/assets/*.blend")):
    bpy.ops.wm.open_mainfile(filepath=f); s = bpy.context.scene
    hil = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    print("@@", os.path.basename(f), f"{os.path.getsize(f)/1e6:.1f}MB", s.render.fps, f"{s.render.resolution_x}x{s.render.resolution_y}", "gambar hilang:", hil, "pustaka luar:", len(bpy.data.libraries))
