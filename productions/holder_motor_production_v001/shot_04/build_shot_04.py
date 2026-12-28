import bpy
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
ROOT=Path(__file__).parent
scene=bpy.context.scene
# Shot 04 is an independent locked macro profile using reusable existing phone/mount assets.
for old in list(scene.objects):
 if old.name.startswith(('SHOT03_HAND_','SHOT03_Map','CAM_SHOT_03','CAM_TARGET_SHOT_03','CAM_SHOT_04','CAM_TARGET_SHOT_04')):
  bpy.data.objects.remove(old,do_unlink=True)
for n in ('PHONE_GenericMapScreen','PHONE_MapRoute','PHONE_MapRoute.001','PHONE_MapRoute.002','PHONE_MapRoute.003'):
 o=bpy.data.objects.get(n)
 if o: o.hide_render=True
scene.render.engine='BLENDER_EEVEE'
scene.render.fps=60; scene.render.fps_base=1.0
scene.frame_start=619; scene.frame_end=732
scene['shot_id']='SHOT_04'
scene['shot_description']='Locked profile macro of both holder pads contacting the firmly clamped phone; no hand or explanatory overlays.'
scene['scientific_caveat']='Generic holder and phone geometry; contact is illustrative, not a measured force or exact product model.'
rig=bpy.data.objects.get('RIG_MountVibration')
if rig: rig['vibration_enabled']=0.0
phone=bpy.data.objects.get('PHONE_Root')
if phone:
 if phone.animation_data and phone.animation_data.action: phone.animation_data.action=None
 phone.location=(0,.235,.202)
body=bpy.data.objects.get('Body')
if body:
 for m in body.data.materials:
  if m and m.name=='Material.005':
   bg=bpy.data.materials.get('SHOT03_MapScreen_Emission')
   if bg: m=bg
# Static, near-profile front angle. Both side pads and the phone edge remain inside the portrait frame.
target=bpy.data.objects.new('CAM_TARGET_SHOT_04',None); scene.collection.objects.link(target); target.location=(0,.235,.2017); target.empty_display_type='SPHERE'; target.empty_display_size=.004
cd=bpy.data.cameras.new('CAMDATA_SHOT_04'); cam=bpy.data.objects.new('CAM_SHOT_04',cd); scene.collection.objects.link(cam)
cd.type='PERSP'; cd.lens=85; cd.sensor_fit='AUTO'; cd.dof.use_dof=False; cd.clip_start=.005; cd.clip_end=100
cam.location=(.20,.235,-.18); q=(target.location-cam.location).to_track_quat('-Z','Y') @ Quaternion((0,0,1),1.57079632679); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=q; scene.camera=cam
# Neutral soft product lighting, retaining the established matte-black material treatment.
for nm,col in {'LIGHT_Key':(.96,.98,1.0),'LIGHT_Fill':(.88,.92,1.0),'LIGHT_Rim':(1.0,1.0,1.0)}.items():
 l=bpy.data.objects.get(nm)
 if l and l.type=='LIGHT': l.data.color=col
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=32
frames=ROOT/'full_frames'; frames.mkdir(parents=True,exist_ok=True); scene.render.filepath=str(frames/'S04_')
scene.frame_set(675)
out=ROOT/'shot_04_full_60fps_1080.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT04_SCENE',out,'ENGINE',scene.render.engine,'SIZE',scene.render.resolution_x,scene.render.resolution_y,'FPS',scene.render.fps,'RANGE',scene.frame_start,scene.frame_end)
qa=ROOT/'qa'; qa.mkdir(parents=True,exist_ok=True)
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=16
for f in (619,675,732):
 scene.frame_set(f); scene.render.filepath=str(qa/f'S04_QA_{f:04d}.png'); bpy.ops.render.render(write_still=True); print('QA_STILL',f)



