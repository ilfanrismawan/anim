import bpy
from collections import defaultdict
from mathutils import Vector
s=bpy.context.scene;s.frame_set(732)
for name in ['Body','Cameras']:
 o=bpy.data.objects[name]; me=o.data; buckets=defaultdict(list)
 for poly in me.polygons:
  for vi in poly.vertices: buckets[poly.material_index].append(o.matrix_world@me.vertices[vi].co)
 print('\nOBJECT',name,'scale',tuple(round(x,4) for x in o.matrix_world.to_scale()),'bounds',end=' ')
 v=[o.matrix_world@vert.co for vert in me.vertices]; print([(round(min(p[i] for p in v),4),round(max(p[i] for p in v),4)) for i in range(3)])
 for i,pts in buckets.items():
  if pts: print('MAT',i, me.materials[i].name if i<len(me.materials) and me.materials[i] else None,'polycount',sum(1 for p in me.polygons if p.material_index==i),'bounds',[(round(min(p[j] for p in pts),4),round(max(p[j] for p in pts),4)) for j in range(3)])
