import bpy
from mathutils import Vector
ob=bpy.data.objects['Body']; mesh=ob.data
for idx,mat in enumerate(mesh.materials):
 ps=[p for p in mesh.polygons if p.material_index==idx]
 if not ps: continue
 centers=[sum((ob.matrix_world@mesh.vertices[v].co for v in p.vertices),Vector())/len(p.vertices) for p in ps]
 mins=[min(c[i] for c in centers) for i in range(3)]; maxs=[max(c[i] for c in centers) for i in range(3)]
 print(idx,mat.name,len(ps),'center_bounds',tuple(round(x,5) for x in mins),tuple(round(x,5) for x in maxs))
