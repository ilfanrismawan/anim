import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
s=bpy.context.scene;s.frame_set(733); cam=s.camera; deps=bpy.context.evaluated_depsgraph_get(); body=bpy.data.objects['Body'].evaluated_get(deps)
print('CAM',cam.matrix_world)
for p in [(-.04,.15,.202),(.04,.15,.202),(-.04,.318,.202),(.04,.318,.202),(-.02,.298,.204),(0,.235,.202)]:
 q=world_to_camera_view(s,cam,Vector(p)); print(p,tuple(round(v,3) for v in q))
print('res',s.render.resolution_x,s.render.resolution_y,'lens',cam.data.lens,'sensor',cam.data.sensor_fit,cam.data.sensor_width,cam.data.sensor_height)
