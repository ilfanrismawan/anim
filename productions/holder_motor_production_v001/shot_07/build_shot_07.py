import bpy
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).parent
scene = bpy.context.scene
source_cam = bpy.data.objects.get('CAM_SHOT_06')
center = Vector((-.0198, .2978, .2025))

scene.render.engine = 'BLENDER_EEVEE'
scene.render.fps = 60
scene.render.fps_base = 1.0
scene.frame_start = 1111
scene.frame_end = 1386
scene['shot_id'] = 'SHOT_07'
scene['shot_description'] = 'Conceptual exploded view separating the camera cover, lens group, and image sensor along the optical axis.'
scene['scientific_caveat'] = 'Exploded spacing is exaggerated for explanation. These components do not separate during normal use; generic schematic, not a reconstruction of a specific iPhone model.'

# Use a matte, dark PCB and silicon surface so the exploded layers read separately from the glass.
pcb_mat = bpy.data.materials.new('S07_Matte_Dark_PCB')
pcb_mat.diffuse_color = (.002, .006, .004, 1)
pcb_mat.use_nodes = True
pcb_bsdf = next(n for n in pcb_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
pcb_bsdf.inputs['Base Color'].default_value = (.002, .006, .004, 1)
pcb_bsdf.inputs['Roughness'].default_value = .92
pcb_bsdf.inputs['Metallic'].default_value = 0
sensor_mat = bpy.data.materials.new('S07_Matte_Sensor_Silicon')
sensor_mat.diffuse_color = (.003, .005, .009, 1)
sensor_mat.use_nodes = True
sensor_bsdf = next(n for n in sensor_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
sensor_bsdf.inputs['Base Color'].default_value = (.003, .005, .009, 1)
sensor_bsdf.inputs['Roughness'].default_value = .88
sensor_bsdf.inputs['Metallic'].default_value = 0
for name, material in (('S06_Sensor_Board', pcb_mat), ('S06_Image_Sensor', sensor_mat)):
    obj = bpy.data.objects.get(name)
    if obj:
        obj.data.materials.clear()
        obj.data.materials.append(material)

# Keep the optical barrel hidden for this shot, while retaining the individual components.
barrel = bpy.data.objects.get('S06_Open_Barrel_Cutaway')
if barrel:
    barrel.hide_render = True
    barrel.keyframe_insert(data_path='hide_render', frame=1111)

# The front retaining rim and front optic play the role of the cover layer.
cover_names = {'S06_Front_Lens_Ring', 'S06_Front_Optic', 'S06_Element_Retainer_198'}
lens_names = {'S06_Middle_Optic', 'S06_Rear_Optic', 'S06_Element_Retainer_190', 'S06_Element_Retainer_182'}
sensor_names = {'S06_Sensor_Board', 'S06_Image_Sensor', 'S06_Contact_-1_-1', 'S06_Contact_-1_1', 'S06_Contact_1_-1', 'S06_Contact_1_1'}
groups = ((cover_names, .009), (lens_names, .0015), (sensor_names, -.010))
for names, delta in groups:
    for name in names:
        obj = bpy.data.objects.get(name)
        if not obj:
            raise RuntimeError(f'Missing required inherited component: {name}')
        z0 = obj.location.z
        for frame, amount in ((1111, 0.0), (1120, 0.0), (1190, delta), (1386, delta)):
            obj.location.z = z0 + amount
            obj.keyframe_insert(data_path='location', frame=frame, group='Shot 07 exploded layers')

# New shot-specific portrait camera; it starts on the Shot 06 macro axis and gently lifts.
if bpy.data.objects.get('CAM_SHOT_07'):
    bpy.data.objects.remove(bpy.data.objects['CAM_SHOT_07'], do_unlink=True)
cam_data = bpy.data.cameras.new('CAMDATA_SHOT_07')
cam = bpy.data.objects.new('CAM_SHOT_07', cam_data)
scene.collection.objects.link(cam)
cam_data.type = 'PERSP'
cam_data.lens = 60
cam_data.sensor_fit = 'AUTO'
cam_data.dof.use_dof = False
cam_data.clip_start = .001
cam_data.clip_end = 100
cam.rotation_mode = 'QUATERNION'
camera_keys = [
    (1111, Vector((center.x, center.y-.100, .230)), Vector((center.x, center.y, .184))),
    (1190, Vector((center.x+.002, center.y-.104, .235)), Vector((center.x, center.y, .184))),
    (1386, Vector((center.x+.004, center.y-.110, .242)), Vector((center.x, center.y, .185))),
]
for frame, pos, target in camera_keys:
    cam.location = pos
    cam.rotation_quaternion = (target-pos).to_track_quat('-Z', 'Y')
    cam.keyframe_insert(data_path='location', frame=frame, group='Shot 07 pedestal')
    cam.keyframe_insert(data_path='rotation_quaternion', frame=frame, group='Shot 07 pedestal')
scene.camera = cam

scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
if hasattr(scene, 'eevee') and hasattr(scene.eevee, 'taa_render_samples'):
    scene.eevee.taa_render_samples = 32
scene.render.filepath = str(ROOT/'full_frames'/'S07_')
scene.frame_set(1111)
out = ROOT/'shot_07_full_60fps_1080.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT07_SCENE', out, 'ENGINE', scene.render.engine, 'RANGE', scene.frame_start, scene.frame_end)

# Contact-sheet stills at preview resolution; no video preview is rendered.
qa = ROOT/'qa'
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
if hasattr(scene, 'eevee') and hasattr(scene.eevee, 'taa_render_samples'):
    scene.eevee.taa_render_samples = 16
for frame in (1111, 1120, 1150, 1190, 1280, 1386):
    scene.frame_set(frame)
    scene.render.filepath = str(qa/f'S07_QA_{frame:04d}.png')
    bpy.ops.render.render(write_still=True)
    print('QA_STILL', frame)
