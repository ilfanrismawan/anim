"""SHOT_18 - high-angle wide: the big motorcycle and a generic scooter in depth, both intact.

Narration: "Tapi bukan berarti setiap motor pasti merusak kamera."
Plan range: frames 3979-4170 (192 frames, 3.2 s @ 60 fps). Locked camera, 35 mm.
No ticks, crosses or safety claims. Scooter = existing low-poly asset in Assets/vario_psx_style_-_han66st.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).parent
START, END, FPS = 3979, 4170, 60
XC, GROUND = -0.11, -1.115
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent / 'shot_17' / 'shot_17_full_60fps_1080.blend'))
scene = bpy.context.scene
O = bpy.data.objects
for o in list(scene.objects):
    if o.type == 'CAMERA' or o.name.startswith('CAM_TARGET'): bpy.data.objects.remove(o, do_unlink=True)

# scooter: glTF Z-up -> set Y-up, scaled to a ~1.9 m commuter scooter, parked behind-left in depth
before = set(scene.objects)
bpy.ops.import_scene.gltf(filepath=r'D:\Anim\Assets\vario_psx_style_-_han66st\scene.gltf')
parts = [o for o in scene.objects if o not in before]
sc_root = bpy.data.objects.new('S18_SCOOTER_Root', None); scene.collection.objects.link(sc_root)
for o in parts:
    if o.parent is None: o.parent = sc_root
S = 0.80
sc_root.matrix_world = (Matrix.Translation((XC - 1.55, GROUND + .028 * S, -1.25)) @ Matrix.Rotation(math.radians(-25), 4, 'Y')
                        @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Diagonal((S, S, S, 1)))
sc_vib = bpy.data.objects.new('S18_RIG_ScooterVibration', None); scene.collection.objects.link(sc_vib)
sc_root.parent = sc_vib

cd = bpy.data.cameras.new('CAM_SHOT_18'); cd.lens = 35; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .02; cd.clip_end = 60; cd.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_18', cd); scene.collection.objects.link(cam); scene.camera = cam
pos = Vector((XC + 1.55, 1.05, 2.35)); tgt = Vector((XC - 0.60, -0.85, -0.45))
d = (tgt - pos).normalized(); r = d.cross(Vector((0, 1, 0))).normalized(); u = (-d).cross(r).normalized()
cam.location = pos; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = Matrix((r, u, -d)).transposed().to_quaternion()

# big bike keeps its SHOT_17 idle vibration keys (already baked over SHOT_17's range): re-bake for this range
eng = O['BIKE_RIG_EngineVibration']; frame = O['S13_RIG_FrameVibration']
for ob in (eng, frame): ob.animation_data_clear()
F = 7.5
for f in range(START - 10, END + 11):
    t = (f - START) / FPS; w = 2 * math.pi * F * t
    eng.location = (0, .0040 * math.sin(w), .0015 * math.sin(w + .9))
    frame.location = (0, .0012 * math.sin(w - .6), 0)
    sc_vib.location = (0, .0012 * math.sin(2 * math.pi * 11 * t), 0)   # smaller, different rhythm
    for ob in (eng, frame, sc_vib): ob.keyframe_insert('location', frame=f)

scene.frame_start, scene.frame_end = START, END
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S18_')
scene['shot_id'] = 'SHOT_18'
scene['shot_description'] = 'Locked high-angle wide: big motorcycle in the foreground and a generic scooter deeper in frame; both intact, slightly different idle vibration.'
scene['scientific_caveat'] = 'Generic vehicles; no safety claims or markers. Vibration enlarged for readability.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 192 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_18_full_60fps_1080.blend'))
print('SHOT18_READY')
