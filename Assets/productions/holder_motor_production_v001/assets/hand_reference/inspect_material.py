import bpy
p=r'D:\Anim\arsip\productions\holder_motor_production_v001\shot_09\shot_09_full_60fps_1080.blend'; bpy.ops.wm.open_mainfile(filepath=p)
o=bpy.data.objects['S09_HAND_AnatomicalMesh']
for m in o.data.materials:
 print('MAT',m.name)
 if m and m.use_nodes:
  for n in m.node_tree.nodes:
   print('NODE',n.name,n.type)
   if n.type=='BSDF_PRINCIPLED':
    print('rough',n.inputs['Roughness'].default_value,'base',n.inputs['Base Color'].default_value)
