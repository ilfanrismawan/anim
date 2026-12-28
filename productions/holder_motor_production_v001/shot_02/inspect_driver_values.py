import bpy
obj=bpy.data.objects.get('RIG_MountVibration')
for d in obj.animation_data.drivers:
 print('DRIVER',d.data_path,d.driver.expression)
 for v in d.driver.variables:
  for t in v.targets:
   print('VAR',v.name,t.id_type,t.id.name if t.id else None,t.data_path,getattr(t.id,'path_resolve',None) if t.id else None)
   if t.id and t.data_path:
    try: print('VALUE',t.id.path_resolve(t.data_path))
    except Exception as e: print('ERR',e)
