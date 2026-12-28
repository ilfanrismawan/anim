import bpy
s=bpy.context.scene
for f in [733,765,790,850,924]:
 s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
 for n in ['PHONE_Root','CAM_SHOT_05','CAM_TARGET_SHOT_05']:
  o=bpy.data.objects[n].evaluated_get(dg); print(f,n,'world',tuple(round(v,4) for v in o.matrix_world.translation),'rot',tuple(round(v,2) for v in o.matrix_world.to_euler()),'scale',tuple(round(v,3) for v in o.matrix_world.to_scale()))
 cam=bpy.data.objects['CAM_SHOT_05'].evaluated_get(dg); print('view',tuple(round(v,3) for v in -cam.matrix_world.to_3x3().col[2]))
