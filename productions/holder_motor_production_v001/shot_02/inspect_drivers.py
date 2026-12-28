import bpy, json
for n in bpy.context.scene.objects:
 if n.name in {'RIG_MountVibration','RIG_HandlebarRoot','PHONE_Root'}:
  print('RIG',n.name,'loc',tuple(n.location),'rot',tuple(n.rotation_euler),'anim',bool(n.animation_data))
  if n.animation_data:
   print('DRIVERS',[(d.data_path,d.driver.expression,[v.name for v in d.driver.variables]) for d in n.animation_data.drivers])
   if n.animation_data.action: print('ACTION',n.animation_data.action.name,[(fc.data_path,fc.array_index,[(k.co[0],k.co[1]) for k in fc.keyframe_points[:3]]) for fc in n.animation_data.action.fcurves])
