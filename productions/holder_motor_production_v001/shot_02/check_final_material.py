import bpy
for name in ['MOUNT_BarClamp','MOUNT_ClampBolt','DETAIL_BarClampBolt','HANDLEBAR_Generic']:
 o=bpy.data.objects.get(name)
 print('OBJECT',name,[(m.name,tuple(m.diffuse_color),[(n.type,tuple(n.inputs['Base Color'].default_value),n.inputs['Roughness'].default_value,n.inputs['Metallic'].default_value) for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']) for m in o.data.materials])
for n in bpy.data.objects:
 if n.type=='LIGHT': print('LIGHT',n.name,n.data.type,n.data.energy,tuple(n.data.color), n.data.size if n.data.type=='AREA' else '')
