"""SHOT_20 - frozen vibration moment; small orbit (25 deg) around the holder pads and phone body.

Narration: "Jadi, meski ipon maneh terpasang rapat dan tidak pernah jatuh,"
Plan range: frames 4369-4596 (228 frames, 3.8 s @ 60 fps). 50 mm, rear three-quarter of the phone
(lens side). Nothing falls; contact intact.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).parent
START, END, FPS = 4369, 4596, 60
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent / 'shot_13' / 'shot_13_full_60fps_1080.blend'))
scene = bpy.context.scene
scene.frame_set(2700)                       # take one mid-vibration state from SHOT_13 ...
O = bpy.data.objects
frozen = {}
for n in ('S13_RIG_FrameVibration', 'S13_RIG_SteeringVibration', 'RIG_HandlebarRoot', 'RIG_MountVibration'):
    frozen[n] = O[n].location.copy()
for o in list(scene.objects):
    if o.type == 'CAMERA' or o.name.startswith('CAM_TARGET'): bpy.data.objects.remove(o, do_unlink=True)
for n, loc in frozen.items():               # ... and freeze it
    O[n].animation_data_clear(); O[n].location = loc

cd = bpy.data.cameras.new('CAM_SHOT_20'); cd.lens = 50; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .005; cd.clip_end = 30; cd.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_20', cd); scene.collection.objects.link(cam); scene.camera = cam
cam.rotation_mode = 'QUATERNION'
C = Vector((-.004, .222, .203)); R = .36
def ease(u): return u * u * (3 - 2 * u)
for f in range(START, END + 1):
    u = ease((f - START) / (END - START))
    a = math.radians(18 + 25 * u)           # orbit 25 degrees around the vertical axis
    pos = C + Vector((R * math.sin(a), .07, R * math.cos(a)))
    dd = (C - pos).normalized(); r = dd.cross(Vector((0, 1, 0))).normalized(); up = (-dd).cross(r).normalized()
    cam.location = pos; cam.rotation_quaternion = Matrix((r, up, -dd)).transposed().to_quaternion()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)

scene.frame_start, scene.frame_end = START, END
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S20_')
scene['shot_id'] = 'SHOT_20'
scene['shot_description'] = 'Frozen vibration state; 25-degree orbit around the clamped phone (lens side), both grip pads and the phone body intact.'
scene['scientific_caveat'] = 'Frozen illustrative state; no impact marks, no falling.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 228 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_20_full_60fps_1080.blend'))
print('SHOT20_READY')
