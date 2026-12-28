import bpy
from pathlib import Path
ROOT=Path(__file__).parent
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1080
scene.render.resolution_y=1920
scene.render.resolution_percentage=100
scene.render.fps=60
scene.render.fps_base=1.0
scene.frame_start=271
scene.frame_end=396
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
scene.render.film_transparent=False
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'):
 scene.eevee.taa_render_samples=32
scene.render.filepath=str(ROOT/'full_frames'/'S02_')
scene['full_render_target']='1080x1920 / 60fps / Eevee / 32 samples'
scene['full_render_duration_seconds']=2.1
scene['shot_id']='SHOT_02'
scene.frame_set(scene.frame_start)
out=ROOT/'shot_02_full_60fps_1080.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('FULL_RENDER_SETTINGS',scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.fps,scene.frame_start,scene.frame_end,scene.eevee.taa_render_samples if hasattr(scene,'eevee') else 'EEVEE')
bpy.ops.render.render(animation=True)
print('FULL_RENDER_COMPLETE',scene.frame_start,scene.frame_end,scene.render.filepath)
