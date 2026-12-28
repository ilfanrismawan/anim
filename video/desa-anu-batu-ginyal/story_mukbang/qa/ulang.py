import bpy,sys
sc=bpy.context.scene; sc.eevee.taa_render_samples=16; sc.render.use_overwrite=True; sc.render.use_placeholder=False
for f in map(int,sys.argv[-1].split(",")):
    sc.frame_set(f); sc.render.filepath=f"D:/Anim/video/desa-anu-batu-ginyal/story_mukbang/qa/ulang_{f:04d}.png"; bpy.ops.render.render(write_still=True)
