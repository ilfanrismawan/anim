import bpy, os
from mathutils import Vector
ROOT=r'D:\Anim\video\foto-continuity-set-horor'; ASSET=os.path.join(ROOT,'assets'); PRE=os.path.join(ROOT,'previews')
source=os.path.join(ASSET,'film_set_morning_whisper.blend')
phone_file=os.path.join(ASSET,'phone_photo_reveal.blend')
out=os.path.join(ASSET,'film_set_phone_reveal_insert.blend')
preview=os.path.join(PRE,'film_set_phone_reveal_insert.png')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=source)
scene=bpy.context.scene
# Link only the reusable phone root collection; preview floor, camera, and lights from the asset file stay out.
with bpy.data.libraries.load(phone_file,link=True) as (src,dst):
    dst.collections=['ASSET_Phone_Photo_Reveal']
phone_collection=next(c for c in dst.collections if c)
scene.collection.children.link(phone_collection)
# Replace the tiny block phone already in the character's hand with the hero screen reconstruction.
for name in ('Phone_Body','Phone_Screen','Phone_Camera_Lens'):
    obj=bpy.data.objects.get(name)
    if obj: obj.hide_render=True; obj.hide_set(True)
inst=bpy.data.objects.new('PHONE_HERO_COLLECTION_INSTANCE',None)
scene.collection.objects.link(inst)
inst.instance_type='COLLECTION'; inst.instance_collection=phone_collection
inst.scale=(0.22,0.22,0.22)
# The whisper hand is the crew's left attachment; align the handset around its grip.
crew=bpy.data.objects.get('CHR_Wardrobe_Crew_ROOT')
attach=bpy.data.objects.get('CHR_Wardrobe_Crew_attach_hand_L')
if crew and attach:
    hand_world=crew.matrix_world @ attach.location
    inst.location=(hand_world.x,hand_world.y-0.02,hand_world.z-0.25)
else:
    inst.location=(0.48,-0.72,1.24)
# Macro insert, front of screen faces the camera (-Y); background cemetery context remains softly visible.
cam=scene.camera
if cam:
    target=inst.location+Vector((0.0,-0.01,0.18))
    cam.location=(inst.location.x,inst.location.y-1.35,inst.location.z+0.18)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=72
    cam.data.clip_start=0.02
    cam.data.dof.use_dof=True
    focus=bpy.data.objects.new('PHONE_INSERT_FOCUS',None); scene.collection.objects.link(focus)
    focus.location=target; focus.empty_display_type='SPHERE'; focus.empty_display_size=0.035
    cam.data.dof.focus_object=focus; cam.data.dof.aperture_fstop=4.0
scene['variant']='PHONE_HERO_INSERT'
scene['description']='Hero phone photo reconstruction linked into the morning cemetery set and held by the anonymous crew character; macro insert camera.'
scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100; scene.render.fps=60; scene.render.fps_base=1.0; scene.eevee.taa_render_samples=16
bpy.ops.wm.save_as_mainfile(filepath=out)
scene.render.resolution_x=432; scene.render.resolution_y=768; scene.render.resolution_percentage=100; scene.render.filepath=preview
bpy.ops.render.render(write_still=True)
print('CREATED',out,preview,'PHONE_AT',tuple(round(v,3) for v in inst.location),'COLLECTION',phone_collection.name)

