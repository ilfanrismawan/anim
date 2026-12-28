import bpy
s=bpy.context.scene
s.frame_set(618)
for o in s.objects:
 if o.type=='MESH' and (o.name=='Body' or o.name.startswith(('MOUNT_','PHONE_','HANDLEBAR_'))):
  pts=[o.matrix_world@v.co for v in o.data.vertices]
  b=[(round(min(p[i] for p in pts),4),round(max(p[i] for p in pts),4)) for i in range(3)] if pts else []
  print(o.name,'loc',tuple(round(x,4) for x in o.matrix_world.translation),'bounds',b)
