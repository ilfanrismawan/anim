import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=r'D:\Anim\arsip\productions\holder_motor_production_v001\shot_11\shot_11_full_60fps_1080.blend')
for o in bpy.context.scene.objects:
 if o.type=='MESH' and 'anatomical hand' in o.name or o.name.startswith('S11 | rounded') or o.name.startswith('S11 | left hand motion') or o.name.startswith('S11 | right hand motion') or o.name.startswith('S11 | balanced'):
  if o.type=='MESH':
   pts=[o.matrix_world @ Vector(c) for c in o.bound_box]
   b=tuple(tuple(round(fn(p[i] for p in pts),3) for i in range(3)) for fn in (min,max))
   print(o.name,'bbox',b,'dims',tuple(round(v,3) for v in o.dimensions),'loc',tuple(round(v,3) for v in o.location),'parent',o.parent.name if o.parent else None)
  else: print(o.name,'loc',tuple(round(v,3) for v in o.location))
