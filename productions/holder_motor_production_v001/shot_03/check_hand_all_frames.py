import bpy
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
hands=[o for o in s.objects if o.name.startswith('SHOT03_HAND_') and o.type=='MESH']
targets=[o for o in s.objects if o.type=='MESH' and (o.name=='Body' or o.name.startswith(('HANDLEBAR_','MOUNT_')))]
def aggregate(objects,dg):
 verts=[]; faces=[]
 for o in objects:
  ev=o.evaluated_get(dg); me=ev.to_mesh(); off=len(verts); verts.extend([ev.matrix_world@v.co for v in me.vertices]); faces.extend([tuple(off+i for i in p.vertices) for p in me.polygons if len(p.vertices)>=3]); ev.to_mesh_clear()
 return BVHTree.FromPolygons(verts,faces,all_triangles=False,epsilon=0.000005)
bad=[]
for f in range(s.frame_start,s.frame_end+1):
 s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); h=aggregate(hands,dg); t=aggregate(targets,dg); n=len(h.overlap(t))
 if n: bad.append((f,n))
print('FULL_FRAME_COLLISION_SCAN',s.frame_start,s.frame_end,'bad_frames',len(bad),'details',bad[:30])
