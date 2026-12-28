import bpy
for name in ['MOUNT_BarClamp','MOUNT_ClampBolt','DETAIL_BarClampBolt','HANDLEBAR_Generic','HANDLEBAR_Collar']:
 o=bpy.data.objects.get(name)
 print('OBJ',name,'mats',[m.name for m in o.data.materials] if o and hasattr(o.data,'materials') else None)
 if o and hasattr(o.data,'materials'):
  for m in o.data.materials:
   print('MAT',m.name,'diff',tuple(m.diffuse_color))
   if m.use_nodes:
    for n in m.node_tree.nodes:
     if n.type=='BSDF_PRINCIPLED':
      print('BSDF',tuple(n.inputs['Base Color'].default_value),n.inputs['Roughness'].default_value,n.inputs['Metallic'].default_value)
