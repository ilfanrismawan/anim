import bpy
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).parent
scene = bpy.context.scene
center = Vector((-.0198, .2978, .2025))
scene.render.engine = 'BLENDER_EEVEE'
scene.render.fps = 60
scene.render.fps_base = 1.0
scene.frame_start = 1387
scene.frame_end = 1614
scene['shot_id'] = 'SHOT_08'
scene['shot_description'] = 'Locked side cross-section of a generic lens-shift stabilization module. Lens elements shift slightly across the optical axis while the shell and sensor stay fixed.'
scene['scientific_caveat'] = 'Conceptual class-level lens-shift OIS behavior; the exaggerated movement is illustrative and is not a measurement or a claim about every iPhone model.'

cover_names = {'S06_Front_Lens_Ring', 'S06_Front_Optic', 'S06_Element_Retainer_198'}
lens_names = {'S06_Middle_Optic', 'S06_Rear_Optic', 'S06_Element_Retainer_190', 'S06_Element_Retainer_182'}
sensor_names = {'S06_Sensor_Board', 'S06_Image_Sensor', 'S06_Contact_-1_-1', 'S06_Contact_-1_1', 'S06_Contact_1_-1', 'S06_Contact_1_1'}
all_layers = cover_names | lens_names | sensor_names

# Return the exploded Shot 07 layers to the nominal schematic assembly.
scene.frame_set(1111)
base = {}
for name in all_layers:
    obj = bpy.data.objects.get(name)
    if not obj:
        raise RuntimeError(f'Missing inherited component: {name}')
    base[name] = obj.location.copy()
# Reassemble at the new shot cut, then shift the whole lens group perpendicular to the optical axis.
lens_group = {n for n in all_layers if n not in sensor_names and n not in {'S06_Front_Lens_Ring'}}
motion = ((1387, 0.0), (1405, 0.0), (1425, .00125), (1450, .00125), (1475, -.0010), (1500, 0.0), (1614, 0.0))
for name in all_layers:
    obj = bpy.data.objects[name]
    for frame, dx in motion:
        pos = base[name].copy()
        if name in lens_group:
            pos.x += dx
        obj.location = pos
        obj.keyframe_insert(data_path='location', frame=frame, group='Shot 08 OIS lens shift')

# Restore the open-sided housing for context; the sensor and cutaway shell remain stationary.
barrel = bpy.data.objects.get('S06_Open_Barrel_Cutaway')
if barrel:
    barrel.hide_render = False
    barrel.keyframe_insert(data_path='hide_render', frame=1387)

# Locked side cross-section: 50 mm equivalent intent, clear of all geometry.
if bpy.data.objects.get('CAM_SHOT_08'):
    bpy.data.objects.remove(bpy.data.objects['CAM_SHOT_08'], do_unlink=True)
cam_data = bpy.data.cameras.new('CAMDATA_SHOT_08')
cam = bpy.data.objects.new('CAM_SHOT_08', cam_data)
scene.collection.objects.link(cam)
cam_data.type = 'PERSP'
cam_data.lens = 60
cam_data.sensor_fit = 'AUTO'
cam_data.dof.use_dof = False
cam_data.clip_start = .001
cam_data.clip_end = 100
cam.location = Vector((center.x, center.y-.105, .183))
target = Vector((center.x, center.y, .180))
cam.rotation_mode = 'QUATERNION'
cam.rotation_quaternion = (target-cam.location).to_track_quat('-Z', 'Y')
scene.camera = cam

scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
if hasattr(scene, 'eevee') and hasattr(scene.eevee, 'taa_render_samples'):
    scene.eevee.taa_render_samples = 32
scene.render.filepath = str(ROOT/'full_frames'/'S08_')
scene.frame_set(1387)
out = ROOT/'shot_08_full_60fps_1080.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT08_SCENE', out, 'ENGINE', scene.render.engine, 'RANGE', scene.frame_start, scene.frame_end)

# Preview QA stills only; full animation is rendered after review.
qa = ROOT/'qa'
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
if hasattr(scene, 'eevee') and hasattr(scene.eevee, 'taa_render_samples'):
    scene.eevee.taa_render_samples = 16
for frame in (1387, 1405, 1425, 1450, 1475, 1614):
    scene.frame_set(frame)
    scene.render.filepath = str(qa/f'S08_QA_{frame:04d}.png')
    bpy.ops.render.render(write_still=True)
    print('QA_STILL', frame)
