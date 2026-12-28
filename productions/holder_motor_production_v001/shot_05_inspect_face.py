import bpy
from mathutils import Vector
s=bpy.context.scene;s.frame_set(732); o=bpy.data.objects['Body']; me=o.data
for p in me.polygons:
 if p.material_index==1:
  print('FACE',p.index,'verts',[(tuple(round(v,5) for v in (o.matrix_world@me.vertices[i].co))) for i in p.vertices],'normal',tuple(round(v,3) for v in (o.matrix_world.to_3x3()@p.normal)))
