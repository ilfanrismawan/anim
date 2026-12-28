import bpy, sys, json
from pathlib import Path
OUT=Path(__file__).parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'preview'
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.fps=30; scene.frame_start=1; scene.frame_end=135
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
scene.render.film_transparent=False
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=32
scene.render.filepath=str(OUT/'frames'/'S01_')
cam=scene.camera
cam.name='CAM_SHOT_01'
cam.data.name='CAMDATA_SHOT_01'
cam.data.type='ORTHO'; cam.data.dof.use_dof=False
# Restrained virtual dolly: maintain the complete phone/holder silhouette while ending closer on the camera module.
cam.data.ortho_scale=0.54; cam.data.keyframe_insert(data_path='ortho_scale',frame=1)
cam.data.ortho_scale=0.48; cam.data.keyframe_insert(data_path='ortho_scale',frame=135)
scene.frame_set(1)
scene.render.image_settings.file_format='PNG'
scene['shot_id']='SHOT_01'
scene['shot_purpose']='Hook: smartphone remains clamped to a generic motorcycle handlebar; no impact or failure is shown.'
scene['scientific_caveat']='Generic concept assembly and illustrative vibration only; phone model has no verified SKU or physical scale.'
blend=OUT/'shot_01_holder_motor_v004.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(blend))
frames=[1,68,135] if mode=='preview' else [int(x) for x in args[1:]]
if mode=='preview':
    for frame in frames:
        scene.frame_set(frame); scene.render.filepath=str(OUT/'qa'/f'S01_v004_frame_{frame:03d}.png'); bpy.ops.render.render(write_still=True)
        print('PREVIEW',frame,scene.render.filepath)
elif mode=='full':
    scene.render.filepath=str(OUT/'frames'/'S01_')
    bpy.ops.render.render(animation=True)
    print('FRAMES',scene.frame_start,scene.frame_end,scene.render.filepath)
else:
    raise RuntimeError('Use preview or full')
print('SHOT_BLEND',blend)




