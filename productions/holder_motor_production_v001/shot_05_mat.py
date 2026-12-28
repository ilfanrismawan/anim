import bpy
for n in ['Back Glass','Body','Material.003','Material.004','Material.002']:
 m=bpy.data.materials.get(n); print('\n',n, 'diffuse',tuple(round(x,3) for x in m.diffuse_color) if m else None)
 if m and m.use_nodes:
  for no in m.node_tree.nodes:
   if no.type=='BSDF_PRINCIPLED': print('rough',no.inputs['Roughness'].default_value,'metal',no.inputs['Metallic'].default_value,'alpha',no.inputs['Alpha'].default_value)
