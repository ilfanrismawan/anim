"""SHOT_21 - macro on the camera lens ring, multiscale dolly-out to the phone in the holder.

Narration: "getaran tetap bisa mencapai bagian kecil di dalam kameranya."
Plan range: frames 4597-4798 (202 frames, 3.37 s @ 60 fps). 85 mm.
The lens ring links the macro scale to its place on the phone body; small vibration continues.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).parent
START, END, FPS = 4597, 4798, 60
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent / 'shot_13' / 'shot_13_full_60fps_1080.blend'))
scene = bpy.context.scene
O = bpy.data.objects
for o in list(scene.objects):
    if o.type == 'CAMERA' or o.name.startswith('CAM_TARGET'): bpy.data.objects.remove(o, do_unlink=True)
rf, rs, hb, mount = O['S13_RIG_FrameVibration'], O['S13_RIG_SteeringVibration'], O['RIG_HandlebarRoot'], O['RIG_MountVibration']
scene.frame_set(2575)
base = {o.name: o.location.copy() for o in (rf, rs, hb, mount)}
for o in (rf, rs, hb, mount): o.animation_data_clear()
rf.location = (0, 0, 0); rs.location = (0, 0, 0)
HB0 = base['RIG_HandlebarRoot'] - Vector((0, .0014 * math.sin(-.5), .0006 * math.sin(.1)))   # undo the frame-2575 offset
M0 = base['RIG_MountVibration'] - Vector((0, .0004 * math.sin(-1.0), .0003 * math.sin(-.4)))
F = 7.5
for f in range(START - 10, END + 11):
    t = (f - START) / FPS; w = 2 * math.pi * F * t
    rf.location = (0, .0010 * math.sin(w), .0004 * math.sin(w + .6))
    rs.location = (0, .0004 * math.sin(w - .5), .0002 * math.sin(w))
    hb.location = HB0 + Vector((0, .0014 * math.sin(w - .5), .0006 * math.sin(w + .1)))
    mount.location = M0 + Vector((0, .0004 * math.sin(w - 1.0), .0003 * math.sin(w - .4)))
    for ob in (rf, rs, hb, mount): ob.keyframe_insert('location', frame=f)

cd = bpy.data.cameras.new('CAM_SHOT_21'); cd.lens = 85; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .002; cd.clip_end = 30; cd.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_21', cd); scene.collection.objects.link(cam); scene.camera = cam
tgt = bpy.data.objects.new('CAM_TARGET_SHOT_21', None); scene.collection.objects.link(tgt)
tgt.rotation_euler = (-math.pi / 2, 0, 0)
trk = cam.constraints.new('TRACK_TO'); trk.target = tgt; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; trk.use_target_z = True
# camera and target ride with the mount (the macro view would otherwise shake ~100 px); a small residual
# relative motion is added below and fades out during the pull-back
scene.frame_set(START); bpy.context.view_layer.update()
cam.parent = mount; tgt.parent = mount
cam.matrix_parent_inverse = mount.matrix_world.inverted(); tgt.matrix_parent_inverse = mount.matrix_world.inverted()
LENS = Vector((-.020, .298, .203))
END_T = Vector((-.02, .17, .20)); END_DIR = Vector((.55, .25, 1.0)).normalized()
def ease(u): return u * u * (3 - 2 * u)
for f in range(START, END + 1):
    u = (f - START) / (END - START)
    hold = 0 if u < .12 else ease(min((u - .12) / .80, 1))
    dist = .085 * (1.0 / .085) ** hold                         # exponential: 8.5 cm -> 1.0 m
    t = LENS.lerp(END_T, ease(hold))
    dirv = Vector((0, 0, 1)).lerp(END_DIR, ease(hold)).normalized()
    w = 2 * math.pi * F * (f - START) / FPS
    jig = Vector((.00010 * math.sin(w + .3), .00014 * math.sin(w), 0)) * (1 - hold)   # small residual motion read at macro scale
    cam.location = t + dirv * dist + jig; tgt.location = t + jig * .5
    cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)

scene.frame_start, scene.frame_end = START, END
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S21_')
scene['shot_id'] = 'SHOT_21'
scene['shot_description'] = 'Macro on the phone lens ring (small continuing vibration), multiscale dolly-out to the phone clamped in the holder on the handlebar.'
scene['scientific_caveat'] = 'Exterior lens cluster only; internal parts are not shown here. Vibration enlarged for readability.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 202 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_21_full_60fps_1080.blend'))
print('SHOT21_READY')
