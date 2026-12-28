import bpy\nfrom mathutils import Vector
s=bpy.context.scene;s.frame_set(436)
for n in ['SHOT03_MapScreen','PHONE_GenericMapScreen','SHOT03_MapRoute','SHOT03_MapRoad_00','SHOT03_MapDestination']:
 o=bpy.data.objects.get(n)
 if not o: print('MISSING',n);continue
 bb=[o.matrix_world@v.co for v in o.data.vertices] if o.type=='MESH' else [o.matrix_world@Vector(p.co[:3]) for sp in o.data.splines for p in sp.points]
 print('LOCAL_Z',[round(v.co.z,5) for v in o.data.vertices[:3]] if o.type=='MESH' else '')\n print(n,'type',o.type,'hide',o.hide_render,'loc',tuple(o.matrix_world.translation),'z',[round(min(p.z for p in bb),5),round(max(p.z for p in bb),5)],'mat',[m.name for m in o.data.materials], 'bevel',getattr(o.data,'bevel_depth',None))

