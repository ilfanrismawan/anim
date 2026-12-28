import bpy
seen={}
for o in bpy.context.scene.objects:
 if o.name.startswith(('MOUNT_','DETAIL_','HANDLEBAR_')):
  print(o.name,[(m.name,tuple(round(v,3) for v in m.diffuse_color)) for m in getattr(o.data,'materials',[])])
