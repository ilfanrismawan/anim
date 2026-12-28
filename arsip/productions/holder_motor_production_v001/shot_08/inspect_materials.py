import bpy
bpy.ops.wm.open_mainfile(filepath=r'D:\Anim\arsip\productions\holder_motor_production_v001\shot_08\shot_08_full_60fps_1080.blend')
for name in ['S06_Open_Barrel_Cutaway','S06_Front_Lens_Ring','S06_Front_Optic','S06_Middle_Optic','S06_Rear_Optic','S06_Sensor_Board','S06_Image_Sensor']:
 o=bpy.data.objects.get(name)
 if not o:continue
 print('OBJ',name,'mat',[(m.name if m else None) for m in o.data.materials])
 for m in o.data.materials:
  if m and m.use_nodes:
   for n in m.node_tree.nodes:
    if n.type=='BSDF_PRINCIPLED': print(' BSDF',m.name,'rough',n.inputs['Roughness'].default_value,'trans',n.inputs['Transmission Weight'].default_value if 'Transmission Weight' in n.inputs else 'na','alpha',n.inputs['Alpha'].default_value)
