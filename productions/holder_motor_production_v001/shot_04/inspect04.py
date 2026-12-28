import bpy
from mathutils import Vector
s=bpy.context.scene;s.frame_set(675)
for n in ['PHONE_Root','RIG_MountVibration','Body','MOUNT_ClampJaw','MOUNT_ClampJaw.001','CAM_SHOT_04','CAM_TARGET_SHOT_04']:
 o=bpy.data.objects.get(n); print(n,'loc',tuple(round(v,4) for v in o.matrix_world.translation),'rot',tuple(round(v,3) for v in o.matrix_world.to_euler()),'z',tuple(round(v,3) for v in o.matrix_world.to_3x3().col[2]),'y',tuple(round(v,3) for v in o.matrix_world.to_3x3().col[1]))
