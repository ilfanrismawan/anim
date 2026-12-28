"""SHOT_17 - low-angle wide shot of a generic big-engine motorcycle, slow crane up to the phone.

Narration: "Bahkan, Apple sudah memperingatkan risiko ini, terutama pada motor bermesin besar atau bertenaga tinggi."
Plan range: frames 3595-3978 (384 frames, 6.4 s @ 60 fps). No Apple page/alert is shown;
any source citation is added by the editor in CapCut.
"""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
import bike_full_lib as lib

START, END, FPS = 3595, 3978, 60
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent / 'shot_13' / 'shot_13_full_60fps_1080.blend'))
scene = bpy.context.scene
O = bpy.data.objects
for o in list(scene.objects):
    if o.type == 'CAMERA' or o.name.startswith('CAM_TARGET'): bpy.data.objects.remove(o, do_unlink=True)
# remove SHOT_13-only close-up pieces that would look odd on a full bike
for o in list(scene.objects):
    if o.name.startswith(('S13 | engine hanger plate', 'S13 | engine mount')): bpy.data.objects.remove(o, do_unlink=True)
rig_frame = O['S13_RIG_FrameVibration']; rig_steer = O['S13_RIG_SteeringVibration']
hb = O['RIG_HandlebarRoot']; mount = O['RIG_MountVibration']
for ob in (rig_frame, rig_steer, hb, mount): ob.animation_data_clear()
rig_steer.location = (0, 0, 0); rig_frame.location = (0, 0, 0)
HB_BASE = hb.location.copy(); MOUNT_BASE = mount.location.copy()
rig_engine = bpy.data.objects.new('BIKE_RIG_EngineVibration', None); scene.collection.objects.link(rig_engine)
rig_engine.parent = rig_frame
lib.build(scene, rig_frame, rig_engine)

bd = O.get('S13 | backdrop sphere')
if bd: bd.scale = (3.4, 3.4, 3.4); bd.location = (lib.XC, -0.2, -0.2)

def area(name, loc, target, energy, color, size):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o); o.location = loc
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y')
area('S17_LIGHT_key', (2.2, 1.6, 1.8), (lib.XC, -0.5, -0.2), 260, (1, .96, .92), 2.5)
area('S17_LIGHT_fill', (-2.0, 0.2, 1.5), (lib.XC, -0.5, -0.2), 70, (.75, .85, 1), 3.0)
area('S17_LIGHT_rim', (0.3, 1.2, -2.6), (lib.XC, -0.4, -0.3), 260, (1, .82, .62), 2.0)

cd = bpy.data.cameras.new('CAM_SHOT_17'); cd.lens = 35; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .02; cd.clip_end = 60; cd.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_17', cd); scene.collection.objects.link(cam); scene.camera = cam
tgt = bpy.data.objects.new('CAM_TARGET_SHOT_17', None); scene.collection.objects.link(tgt)
tgt.rotation_euler = (-math.pi / 2, 0, 0)
trk = cam.constraints.new('TRACK_TO'); trk.target = tgt; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; trk.use_target_z = True
for f, p, t in ((START, (lib.XC + 1.75, -0.98, 2.05), (lib.XC, -0.58, 0.05)),
                (START + 40, (lib.XC + 1.75, -0.97, 2.05), (lib.XC, -0.57, 0.05)),
                (END - 50, (lib.XC + 1.62, 0.22, 1.95), (lib.XC, -0.36, -0.10)),
                (END, (lib.XC + 1.62, 0.23, 1.95), (lib.XC, -0.36, -0.10))):
    cam.location = p; tgt.location = t
    cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)

F = 7.5
for f in range(START - 10, END + 11):
    t = (f - START) / FPS; w = 2 * math.pi * F * t
    rig_engine.location = (0, .0040 * math.sin(w), .0015 * math.sin(w + .9))
    rig_frame.location = (0, .0012 * math.sin(w - .6), .0005 * math.sin(w))
    hb.location = HB_BASE + Vector((0, .0016 * math.sin(w - 1.0), .0006 * math.sin(w)))
    mount.location = MOUNT_BASE + Vector((0, .0006 * math.sin(w - 1.4), 0))
    for ob in (rig_engine, rig_frame, hb, mount): ob.keyframe_insert('location', frame=f)

scene.frame_start, scene.frame_end = START, END
scene.render.engine = 'BLENDER_EEVEE'; scene.render.fps = FPS; scene.render.fps_base = 1
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1080, 1920, 100
scene.eevee.taa_render_samples = 32
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'; scene.render.image_settings.color_depth = '8'
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S17_')
scene['shot_id'] = 'SHOT_17'
scene['shot_description'] = 'Low-angle wide shot of a generic big V-twin motorcycle, engine idling with clarified vibration; slow crane up reveals engine, handlebar and phone in one composition.'
scene['scientific_caveat'] = 'Generic motorcycle concept; vibration enlarged for readability. No Apple UI or document is depicted.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 384 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_17_full_60fps_1080.blend'))
print('SHOT17_READY')
