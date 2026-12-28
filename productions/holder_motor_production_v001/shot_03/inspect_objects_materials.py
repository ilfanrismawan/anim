import bpy
for name in ['Body','PHONE_GenericMapScreen','PHONE_Root','PHONE_MapRoute']:
 o=bpy.data.objects.get(name)
 if not o: continue
 print('OBJ',name,'loc',tuple(round(v,4) for v in o.location),'world',tuple(round(v,4) for v in o.matrix_world.translation),'dim',tuple(round(v,4) for v in o.dimensions),'verts',len(o.data.vertices) if o.type=='MESH' else '-')
 if o.type=='MESH':
  print('MATS',[(i,m.name if m else None) for i,m in enumerate(o.data.materials)])
  if name=='Body':
   from collections import Counter
   print('MAT_INDEX_COUNTS',Counter(p.material_index for p in o.data.polygons))
   for m in o.data.materials:
    if m:
     print('MATDETAIL',m.name,[(n.type,n.name,[(l.from_node.type,l.from_socket.name,l.to_node.type,l.to_socket.name) for l in m.node_tree.links if l.to_node==n]) for n in m.node_tree.nodes if n.type in {'BSDF_PRINCIPLED','TEX_IMAGE'}] if m.node_tree else [])
