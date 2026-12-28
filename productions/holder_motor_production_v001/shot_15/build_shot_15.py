"""SHOT_15 - sensor-plane view: compensation becomes less effective, target image shifts and softens.

Narration: "sistem penstabil serta pengatur fokus kamera bisa terganggu hingga rusak."
Plan range: frames 3109-3348 (240 frames, 4.0 s @ 60 fps).
Reuses the SHOT_10 schematic set (sensor + target image + housing/carrier rings, optical axis +Z).
Conceptual only: no breaking parts; motion and defocus are exaggerated for readability.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).parent
SRC = ROOT.parent / 'shot_10' / 'shot_10_full_60fps_1080.blend'
START, END, FPS = 3109, 3348, 60
bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene
O = bpy.data.objects
housing = O['S10 | moving outer housing']; carrier = O['S10 | compensating lens carrier']
image = O['S10 | stabilized target image']
IMG_Z = .16048  # image group rests on the sensor plane (as built in SHOT_10)
for o in (housing, carrier, image): o.animation_data_clear(); o.location = (0, 0, 0)
image.location = (0, 0, IMG_Z)
for n, p in (('S10 | bright machined rim', housing), ('S10 | carrier retaining ring', carrier),
             ('S10 | inner optical seat', carrier), ('S10 | inner coated bevel', carrier)):
    o = O.get(n)
    if o: o.parent = p

# image softening: a scale "bloom" on the target image group plus camera focus drift
for o in list(scene.objects):
    if o.type == 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)
cd = bpy.data.cameras.new('CAM_SHOT_15'); cd.lens = 300; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .001; cd.clip_end = 2
cd.dof.use_dof = True; cd.dof.aperture_fstop = 11
cam = bpy.data.objects.new('CAM_SHOT_15', cd); scene.collection.objects.link(cam); scene.camera = cam
focus = bpy.data.objects.new('CAM_FOCUS_SHOT_15', None); scene.collection.objects.link(focus)
cd.dof.focus_object = focus
aim = bpy.data.objects.new('CAM_TARGET_SHOT_15', None); scene.collection.objects.link(aim); aim.location = (0, 0, .1605)
trk = cam.constraints.new('TRACK_TO'); trk.target = aim; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'

# slow lateral parallax across the sensor plane
for f, x in ((START, -.0045), (END, .0045)):
    cam.location = (x * 3, -.012, .1605 + .215); cam.keyframe_insert('location', frame=f)

# phases: A = compensated (as in SHOT_10); B = compensation weakens; C = image clearly shifts and softens
F = 7.5; A_H = .00055
def smooth(a, b, t):
    u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
for f in range(START - 10, END + 11):
    t = (f - START) / FPS; w = 2 * math.pi * F * t
    k = smooth(1.0, 3.0, t)                        # 0 -> 1 loss of compensation
    hx = A_H * math.sin(w); hy = A_H * .35 * math.sin(w + 1.2)
    comp = .72 * (1 - k) + .18 * k                 # carrier counter-motion fraction
    lag = .4 * k                                   # and it falls behind in phase
    housing.location = (hx, hy, 0)
    carrier.location = (-comp * A_H * math.sin(w - lag), -comp * A_H * .35 * math.sin(w + 1.2 - lag), 0)
    residual = .16 * (1 - k) + .85 * k
    image.location = (residual * hx, residual * hy, IMG_Z)
    focus.location = (0, 0, .1605 + .0070 * k)    # focus position drifts off the sensor plane
    for ob, path in ((housing, 'location'), (carrier, 'location'), (image, 'location'), (focus, 'location')):
        ob.keyframe_insert(path, frame=f)

scene.frame_start, scene.frame_end = START, END
scene.render.engine = 'BLENDER_EEVEE'; scene.render.fps = FPS; scene.render.fps_base = 1
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1080, 1920, 100
scene.eevee.taa_render_samples = 48
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'; scene.render.image_settings.color_depth = '8'
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S15_')
scene['shot_id'] = 'SHOT_15'
scene['shot_description'] = 'Sensor-plane ECU: lens carrier compensation weakens and lags, target image on the sensor shifts more and focus drifts so the image softens; parts stay intact.'
scene['scientific_caveat'] = 'Conceptual illustration of degraded stabilisation/focus; exaggerated, not a failure analysis of a specific device.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 240 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_15_full_60fps_1080.blend'))
print('SHOT15_READY')
