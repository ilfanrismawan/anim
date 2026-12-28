import bpy, math
from mathutils import Vector
p=r'D:\Anim\arsip\productions\holder_motor_production_v001\assets\hand_reference\hand-posable.glb'
bpy.ops.import_scene.gltf(filepath=p)
for n in ('Cube','Icosphere'):
 o=bpy.data.objects.get(n)
 if o:o.hide_render=True; o.hide_viewport=True
for n in ('Light','Camera'):
 o=bpy.data.objects.get(n)
 if o: bpy.data.objects.remove(o,do_unlink=True)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_x=720; scene.render.resolution_y=720; scene.render.resolution_percentage=100
camd=bpy.data.cameras.new('InspectCam'); cam=bpy.data.objects.new('InspectCam',camd); scene.collection.objects.link(cam); cam.data.type='ORTHO'; cam.data.ortho_scale=.38
cam.location=(.05,.12,-.70); direction=Vector((.05,.12,.03))-cam.location; cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler(); scene.camera=cam
ld=bpy.data.lights.new('InspectArea','AREA'); lo=bpy.data.objects.new('InspectArea',ld); scene.collection.objects.link(lo); lo.location=(.4,-.2,-.2); lo.data.energy=650; lo.data.shape='DISK'; lo.data.size=.45; lo.rotation_euler=(Vector((.05,.12,.03))-lo.location).to_track_quat('-Z','Y').to_euler()
scene.world.color=(.25,.25,.25); scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False; scene.render.filepath=r'D:\Anim\arsip\productions\holder_motor_production_v001\assets\hand_reference\hand_test.png'; bpy.ops.render.render(write_still=True)
