import bpy
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene; cam=s.camera
for f in (436,560):
 s.frame_set(f); b=bpy.data.objects['Body']; pts=[b.matrix_world@v.co for v in b.data.vertices]; q=[world_to_camera_view(s,cam,p) for p in pts]
 print('FRAME',f,'CAM',tuple(round(v,3) for v in cam.matrix_world.translation),'CAMROT',tuple(round(v,3) for v in cam.rotation_euler),'BODYWORLD',tuple(round(v,3) for v in b.matrix_world.translation),'NDC_BOUNDS',tuple(round(min(getattr(p,k) for p in q),3) for k in ('x','y')),tuple(round(max(getattr(p,k) for p in q),3) for k in ('x','y')))
