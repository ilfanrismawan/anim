import bpy
bpy.ops.wm.open_mainfile(filepath=r"D:\Anim\video\desa-anu-batu-ginyal\story_mukbang\scenes\mukbang.blend")
sc=bpy.context.scene; P={}
obs=[o for o in bpy.data.objects if o.type in("MESH","EMPTY","CURVE") and o.name.startswith(("P","B","K","H"))]
cuts={round(b*60/168*60)+1 for b in (6,15,21,27,30,33)}
for f in range(1,901):
    sc.frame_set(f); w={}
    for o in obs:
        t=o.matrix_world.translation; s=o.matrix_world.to_scale().x
        w[o.name]=(t.copy(),s,o.parent.name if o.parent else None)
        if o.name in P and o.parent is None or (o.name in P and o.type=="EMPTY"):
            d=(t-P[o.name][0]).length
            if d>.09 and max(s,P[o.name][1])>.05: print("LOMPAT",f,o.name,round(d,3),"skala",round(P[o.name][1],2),round(s,2),"CUT" if f in cuts else "")
    P=w
