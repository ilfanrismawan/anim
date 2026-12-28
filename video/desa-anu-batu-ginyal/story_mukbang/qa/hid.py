import bpy
bpy.ops.wm.open_mainfile(filepath=r"D:\Anim\video\desa-anu-batu-ginyal\story_mukbang\scenes\mukbang.blend")
sc=bpy.context.scene;p=None;T=[]
for f in range(1,901):
    sc.frame_set(f); n=frozenset(o.name for o in sc.objects if not o.hide_render)
    if p is not None and n!=p: T.append((f,len(n-p),len(p-n),sorted(n^p)[0]))
    p=n
print("HID",len(T),T)
