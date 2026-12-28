import bpy
from mathutils import Vector
p=r'D:\Anim\arsip\productions\holder_motor_production_v001\shot_08\shot_08_full_60fps_1080.blend'; bpy.ops.wm.open_mainfile(filepath=p)
for o in bpy.context.scene.objects:
 if o.type in {'MESH','CURVE','EMPTY'} and (o.name.startswith('S06_') or 'CAM_SHOT_08'==o.name):
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); bb=[o.matrix_world @ Vector(c) for c in o.bound_box] if o.type=='MESH' else []
  if bb:
   mn=[min(v[i] for v in bb) for i in range(3)]; mx=[max(v[i] for v in bb) for i in range(3)]
  else: mn=mx=[]
  print(o.name,o.type,'loc',tuple(round(x,4) for x in o.location),'dim',tuple(round(x,4) for x in o.dimensions),'bounds',tuple(round(x,4) for x in mn),tuple(round(x,4) for x in mx),'hide',o.hide_render)
