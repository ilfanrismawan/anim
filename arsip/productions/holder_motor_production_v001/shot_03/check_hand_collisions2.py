import bpy
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
hands=[o for o in s.objects if o.name.startswith('SHOT03_HAND_') and o.type=='MESH']
targets=[o for o in s.objects if o.type=='MESH' and (o.name=='Body' or o.name.startswith(('HANDLEBAR_','MOUNT_')))]
print('HAND',len(hands),'TARGETS',len(targets))
for f in [397,412,436,450,472,490,510,530,545,560,580,600,618]:
 s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); hits=[]
 tb=[(o,BVHTree.FromObject(o,dg,epsilon=0.00002)) for o in targets]
 for h in hands:
  hv=BVHTree.FromObject(h,dg,epsilon=0.00002)
  for t,tv in tb:
   n=len(tv.overlap(hv))
   if n: hits.append((h.name,t.name,n))
 print(f, len(hits), hits[:5])
