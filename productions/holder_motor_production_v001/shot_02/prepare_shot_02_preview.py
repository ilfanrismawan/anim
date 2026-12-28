import bpy, math
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).parent
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=540
scene.render.resolution_y=960
scene.render.resolution_percentage=100
scene.render.fps=60
scene.frame_start=271
scene.frame_end=396
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
scene.render.film_transparent=False
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'):
 scene.eevee.taa_render_samples=16
cam_data=bpy.data.cameras.new('CAMDATA_SHOT_02')
cam=bpy.data.objects.new('CAM_SHOT_02',cam_data)
scene.collection.objects.link(cam)
cam.location=(0.15,-0.055,0.125)
target=Vector((0.0,0.058,0.255))
cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
cam_data.type='ORTHO'
cam_data.ortho_scale=0.16
cam_data.dof.use_dof=False
scene.camera=cam
scene['shot_id']='SHOT_02'
scene['shot_description']='Locked low angle close-up of the rigid handlebar clamp and stem; small repeated mount vibration, no bolt release.'
scene['preview_only']='Three PNG stills; no preview video generated.'
scene.render.filepath=str(ROOT/'preview_png'/'S02_')
scene.frame_set(271)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'shot_02_preview_scene.blend'))
(ROOT/'preview_png').mkdir(parents=True,exist_ok=True)
for f in (271,333,396):
 scene.frame_set(f)
 scene.render.filepath=str(ROOT/'preview_png'/f'S02_preview_{f:04d}.png')
 bpy.ops.render.render(write_still=True)
 print('PREVIEW_PNG',f,scene.render.filepath)
print('SETTINGS',scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.fps,scene.frame_start,scene.frame_end,scene.camera.name)
