import bpy, sys, json
from pathlib import Path

# Shot 01 only: prepare a 1080x1920 Eevee scene at 60fps from its 30fps preview scene.
# Usage: blender -b shot_01_holder_motor_v004.blend --python prepare_shot_01_full_60fps.py
# After the CapCut preview gate is cleared, pass the word render after the Blender argument separator.
ROOT=Path(__file__).parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
scene=bpy.context.scene
if scene.render.engine not in {'BLENDER_EEVEE','BLENDER_EEVEE_NEXT'}:
    raise RuntimeError('Full render must use Eevee')
scene.render.engine='BLENDER_EEVEE'
old_fps=scene.render.fps
old_end=scene.frame_end
seconds=(old_end-old_fps*0+0)/old_fps
# Shot 01 spans exactly 4.5 seconds; frame range starts at 1.
seconds=4.5
scene.render.fps=60
scene.frame_start=1
scene.frame_end=round(seconds*60)
scene.render.resolution_x=1080
scene.render.resolution_y=1920
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
scene.render.filepath=str(ROOT/'full_frames'/'S01_')
scene['full_render_target']='1080x1920 / 60fps / Eevee'
scene['full_render_duration_seconds']=seconds
cam=scene.camera
# Re-key the existing 30fps scale move at the same real-time endpoints.
if cam.data.animation_data: cam.data.animation_data_clear()
for frame,value in ((1,0.54),(scene.frame_end,0.48)):
    cam.data.ortho_scale=value
    cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
# Convert frame-based vibration driver to elapsed seconds at the target frame rate.
for obj in bpy.data.objects:
    if obj.animation_data:
        for driver in obj.animation_data.drivers:
            if '/ 30.0' in driver.driver.expression:
                driver.driver.expression=driver.driver.expression.replace('/ 30.0','/ 60.0')
scene.frame_set(1)
out=ROOT/'shot_01_holder_motor_full_60fps_1080.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('PREPARED',out)
print('ENGINE',scene.render.engine,'FPS',scene.render.fps,'SIZE',scene.render.resolution_x,scene.render.resolution_y,'FRAMES',scene.frame_end)
if 'render' in args:
    (ROOT/'full_frames').mkdir(parents=True,exist_ok=True)
    bpy.ops.render.render(animation=True)

