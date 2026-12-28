import bpy,bmesh
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
hands=[o for o in s.objects if o.name.startswith('SHOT03_HAND_') and o.type=='MESH']
targets=[o for o in s.objects if o.type=='MESH' and (o.name=='Body' or o.name.startswith(('HANDLEBAR_','MOUNT_')))]
def worldbvh(o,dg):
 ev=o.evaluated_get(dg); me=ev.to_mesh(); bm=bmesh.new(); bm.from_mesh(me); bm.transform(ev.matrix_world); tree=BVHTree.FromBMesh(bm,epsilon=0.00001); bm.free(); ev.to_mesh_clear(); return tree
for f in [397,412,436,450,472,490,500,505,510,515,520,525,530,545,560,580,600,618]:
 s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); hits=[]; tb=[(o,worldbvh(o,dg)) for o in targets]
 for h in hands:
  hv=worldbvh(h,dg)
  for t,tv in tb:
   n=len(tv.overlap(hv))
   if n: hits.append((h.name,t.name,n))
 print(f,len(hits),hits[:8])


