import bpy,time
bpy.ops.wm.open_mainfile(filepath=r"D:\Anim\video\desa-anu-batu-ginyal\story_mukbang\scenes\mukbang.blend")
sc=bpy.context.scene
def u(l):
    sc.frame_set(301); t=time.time()
    for f in range(302,307): sc.frame_set(f)
    print("PROF",l,round((time.time()-t)/5,3),flush=True)
u("semua")
O=bpy.data.objects
an=[o for o in O if o.animation_data and o.animation_data.action]
print("PROF animasi objek",len(an),"total",len(O))
from collections import Counter
print("PROF mod",Counter((m.type,getattr(m,'render_levels',0),getattr(m,'levels',0)) for o in O for m in o.modifiers))
big=sorted(((len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons),o.name) for o in O if o.type=="MESH" and not o.hide_render),reverse=True)[:14]
print("PROF poli",big)
def off(names,l):
    s=[]
    for o in O:
        if names(o):
            for c in list(o.users_collection): c.objects.unlink(o)
    u(l)
off(lambda o:o.name.startswith(("JULEK","ASEP")),"tanpa teman")
off(lambda o:o.name.startswith("ABL_Hair"),"tanpa rambut")
off(lambda o:o.name.startswith(("PB_","P1","B2","K","L")) ,"tanpa bank")
off(lambda o:o.name.startswith("DA_"),"tanpa desa")
