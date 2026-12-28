import bpy
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
hands=[o for o in s.objects if o.name.startswith('SHOT03_HAND_') and o.type=='MESH']
targets=[o for o in s.objects if o.type=='MESH' and not o.name.startswith('SHOT03_HAND_') and o.name not in {'Plane'}]
print('HAND_COUNT',len(hands),'TARGETS',[(o.name) for o in targets if any(k in o.name.lower() for k in ['phone','body','mount','handle','screen'])][:30])
for f in [397,405,412,420,436,450,472,490,510,530,545,560,580,600,618]:
 s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); collisions=[]
 hb=[(o,BVHTree.FromObject(o,dg,epsilon=0.00001)) for o in hands]
 for t in targets:
  if t.name.startswith(('SHOT03_Map','PHONE_')) or t.name in ('Body',):
   tb=BVHTree.FromObject(t,dg,epsilon=0.00001)
   for h,hbvh in hb:
    if tb and hbvh:
     n=len(tb.overlap(hbvh))
     if n: collisions.append((h.name,t.name,n))
 print('FRAME',f,'COLLISIONS',collisions[:20], 'N',len(collisions))
