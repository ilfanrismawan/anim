import bpy
from mathutils import Vector
p=r'D:\Anim\arsip\productions\holder_motor_production_v001\assets\hand_reference\hand-posable.glb'
bpy.ops.import_scene.gltf(filepath=p)
for o in bpy.context.scene.objects:
    print('OBJ',o.name,o.type,'loc',tuple(round(v,4) for v in o.location),'scale',tuple(round(v,4) for v in o.scale))
    if o.type=='MESH':
        print('  bounds', [tuple(round(v,4) for v in (o.matrix_world @ Vector(c))) for c in o.bound_box], 'mats',[m.name if m else None for m in o.data.materials])
    if o.type=='ARMATURE':
        for b in o.data.bones: print('BONE',b.name,'head',tuple(round(v,4) for v in b.head_local),'tail',tuple(round(v,4) for v in b.tail_local))
