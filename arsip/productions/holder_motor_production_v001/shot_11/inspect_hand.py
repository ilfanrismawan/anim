import bpy
from mathutils import Vector
p=r'D:\Anim\arsip\productions\holder_motor_production_v001\assets\hand_reference\hand-posable.glb'
bpy.ops.import_scene.gltf(filepath=p)
for o in bpy.context.scene.objects:
 if o.type in {'MESH','ARMATURE'}:
  bb=[o.matrix_world @ Vector(c) for c in o.bound_box] if o.type=='MESH' else []
  if bb:
   mn=[min(v[i] for v in bb) for i in range(3)]; mx=[max(v[i] for v in bb) for i in range(3)]
  else: mn=mx=[]
  print(o.name,o.type,'loc',tuple(round(x,3) for x in o.location),'dims',tuple(round(x,3) for x in o.dimensions),'bounds',mn,mx)
if bpy.context.scene.objects.get('Avery'):
 m=bpy.context.scene.objects['Avery']
 print('MATERIALS',[(x.name if x else None) for x in m.data.materials])
 if m.data.materials and m.data.materials[0] and m.data.materials[0].use_nodes:
  for n in m.data.materials[0].node_tree.nodes:
   if n.type=='BSDF_PRINCIPLED': print('SKIN',n.inputs['Base Color'].default_value[:],n.inputs['Roughness'].default_value)
