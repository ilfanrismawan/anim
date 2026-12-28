import bpy
from mathutils import Vector
s=bpy.context.scene
s.frame_set(436)
for n in ['PHONE_Root','Body','SHOT03_MapScreen','SHOT03_MapRoad_00','SHOT03_HAND_Control','SHOT03_HAND_Finger1_A']:
 o=bpy.data.objects.get(n)
 if not o: print('MISS',n); continue
 print(n,'loc',tuple(round(x,4) for x in o.location),'world',tuple(round(x,4) for x in o.matrix_world.translation),'parent',o.parent.name if o.parent else None)
 if o.type=='MESH':
  vs=[o.matrix_world@v.co for v in o.data.vertices]
  print('bounds',[(round(min(v[i] for v in vs),4),round(max(v[i] for v in vs),4)) for i in range(3)],'local',[(round(min(v.co[i] for v in o.data.vertices),4),round(max(v.co[i] for v in o.data.vertices),4)) for i in range(3)])
