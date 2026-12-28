import bpy
for name in ['Body','Back Glass','Material.001','Material.002','Material.003','Material.004','Material.005','OLED display dark glass']:
 m=bpy.data.materials.get(name)
 if not m or not m.node_tree: continue
 print('MATERIAL',name)
 for n in m.node_tree.nodes:
  vals=[]
  if n.type=='BSDF_PRINCIPLED':
   for key in ['Base Color','Metallic','Roughness','Alpha','Emission Color','Emission Strength']:
    if key in n.inputs: vals.append((key,tuple(round(float(x),3) for x in n.inputs[key].default_value) if hasattr(n.inputs[key].default_value,'__iter__') else n.inputs[key].default_value,'linked',bool(n.inputs[key].links)))
  elif n.type=='TEX_IMAGE': vals.append(('image',n.image.name if n.image else None))
  print(n.type,n.name,vals)
 print('LINKS',[(l.from_node.type,l.from_node.name,l.from_socket.name,l.to_node.type,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])
