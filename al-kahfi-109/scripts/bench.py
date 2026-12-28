import sys,os,time
here=os.path.dirname(os.path.abspath(__file__))
sys.argv=sys.argv[:1]+["--","--samples","16"]
exec(compile(open(os.path.join(here,"scene_v2.py"),encoding="utf-8").read(),os.path.join(here,"scene_v2.py"),"exec"),{"__file__":os.path.join(here,"scene_v2.py"),"__name__":"x"})
import bpy
S=bpy.context.scene; q=os.path.join(os.path.dirname(here),"qa","bench"); os.makedirs(q,exist_ok=True)
def go(n,f):
    t=time.time(); S.frame_set(f); a=time.time()-t; S.render.filepath=os.path.join(q,n+".png"); bpy.ops.render.render(write_still=True); print(f"BENCH {n} set={a:.1f} total={time.time()-t:.1f}",flush=True)
go("warm",199); go("base",200)
S.eevee.taa_render_samples=8; go("s8",201)
S.render.image_settings.compression=0; go("s8_nocomp",202)
S.eevee.use_raytracing=False; go("s8_nort",203); S.eevee.use_raytracing=True
S.render.use_persistent_data=True; go("persist1",204); go("persist2",205)
