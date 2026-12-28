import bpy,time
bpy.ops.wm.open_mainfile(filepath=r"D:\Anim\video\desa-anu-batu-ginyal\story_mukbang\scenes\mukbang.blend")
sc=bpy.context.scene; e=sc.eevee; O=bpy.data.objects
e.taa_render_samples=20
print("PROF set",[(p,getattr(e,p)) for p in dir(e) if any(k in p for k in("shadow","ray","gi_","volum","blur","fast"))], sc.render.use_simplify, sc.render.motion_blur_shutter, getattr(sc.render,'motion_blur_position',0))
print("PROF lampu",[(o.name,o.data.type,round(o.data.energy,1),o.data.use_shadow) for o in O if o.type=="LIGHT" and not o.hide_render][:40])
fr=[300]
def r(l,n=2):
    t=[]
    for i in range(n):
        fr[0]+=1; sc.frame_set(fr[0]); sc.render.filepath=f"D:/Anim/video/desa-anu-batu-ginyal/story_mukbang/qa/p_{l}.png"
        a=time.time(); bpy.ops.render.render(write_still=True); t.append(round(time.time()-a,1))
    print("PROF",l,t,flush=True)
r("dasar",3)
for o in O:
    if o.type=="LIGHT" and o.data.animation_data: o.data.use_shadow=False
r("efek_tanpa_bayangan")
sc.render.use_motion_blur=False; r("tanpa_blur"); sc.render.use_motion_blur=True
e.taa_render_samples=12; r("12sampel"); e.taa_render_samples=20
for o in O:
    if o.type=="LIGHT" and o.name=="Isi": o.data.use_shadow=False
r("isi_tanpa_bayangan")
