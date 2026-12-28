"""SHOT_22 - closing clap: two hands, away from the handlebar, clap once; phone stays in the holder
in the background (motor stopped).

Narration: "KEPROK ATUHH!!"
Plan range: frames 4799-4890 (92 frames, 1.53 s @ 60 fps). 35 mm, locked, eye-level three-quarter.
Hands: the CC0 posable anatomical hand used in SHOT_09/SHOT_11 (assets/hand_reference/hand-posable.glb).
"""
import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).parent
ASSET = ROOT.parent / 'assets' / 'hand_reference' / 'hand-posable.glb'
START, END, FPS = 4799, 4890, 60
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent / 'shot_13' / 'shot_13_full_60fps_1080.blend'))
scene = bpy.context.scene
O = bpy.data.objects
scene.frame_set(2575)
for o in list(scene.objects):
    if o.type == 'CAMERA' or o.name.startswith('CAM_TARGET'): bpy.data.objects.remove(o, do_unlink=True)
for n in ('S13_RIG_FrameVibration', 'S13_RIG_SteeringVibration', 'RIG_HandlebarRoot', 'RIG_MountVibration'):
    loc = O[n].location.copy(); O[n].animation_data_clear(); O[n].location = loc     # motor stopped

CENTER = Vector((.075, .24, -.44))
PALM_SIGN = 1                                              # flip to -1 if palms face outward                          # clap point, between camera and the handlebar
hands = {}
for side in ('left', 'right'):
    before = set(scene.objects); bpy.ops.import_scene.gltf(filepath=str(ASSET))
    imported = [o for o in scene.objects if o not in before]
    rig = next(o for o in imported if o.type == 'ARMATURE')
    mesh = next(o for o in imported if o.type == 'MESH' and 'anatomical body' in o.name)
    for o in imported:
        if o not in {rig, mesh}: bpy.data.objects.remove(o, do_unlink=True)
    mesh.name = f'S22 | {side} anatomical hand'; rig.name = f'S22 | {side} hand rig'
    for m in mesh.data.materials:
        if m and m.use_nodes:
            p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if p:
                p.inputs['Base Color'].default_value = (.42, .23, .17, 1); p.inputs['Roughness'].default_value = .55
    s = .61
    # Orient from the rig itself: finger direction -> up (+Y); palm normal -> toward the clap plane.
    bones = rig.data.bones; M3 = rig.matrix_world.to_3x3()
    mir = Matrix.Diagonal((-1, 1, 1)) if side == 'left' else Matrix.Identity(3)
    f_ = mir @ M3 @ (bones['middle_03_r'].tail_local - bones['middle_01_r'].head_local)
    a_ = mir @ M3 @ (bones['pinky_01_r'].head_local - bones['index_01_r'].head_local)
    f_.normalize(); a_ = (a_ - f_ * a_.dot(f_)).normalized(); n_ = f_.cross(a_)
    if side == 'left': n_, a_ = -n_, a_          # mirrored basis: keep it right-handed below
    Bm = Matrix((f_, a_, f_.cross(a_))).transposed()
    sig = PALM_SIGN if side == 'left' else -PALM_SIGN
    up_t = Vector((0, 1, 0)); n_t = Vector((sig, 0, 0)); a_t = n_t.cross(up_t)
    Tm = Matrix((up_t, -a_t if side == 'left' else a_t, (up_t.cross(-a_t if side == 'left' else a_t)))).transposed()
    R = (Tm @ Bm.inverted()).to_4x4()
    mir4 = Matrix.Diagonal((-1, 1, 1, 1)) if side == 'left' else Matrix.Identity(4)
    tr = R @ mir4 @ Matrix.Diagonal((s, s, s, 1))
    movers = [rig] if mesh.parent == rig else [rig, mesh]       # skinned mesh may be a child of the rig
    for ob in movers: ob.matrix_world = tr @ ob.matrix_world
    for digit, ang in {'index': (2, 3, 2), 'middle': (3, 4, 3), 'ring': (4, 5, 3), 'pinky': (5, 6, 4)}.items():
        for suf, deg in zip(('01', '02', '03'), ang):
            pb = rig.pose.bones.get(f'{digit}_{suf}_r')
            if pb: pb.rotation_mode = 'XYZ'; pb.rotation_euler.z = math.radians(deg)
    bpy.context.view_layer.update()
    ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())   # posed (skinned) surface, not rest bbox
    pts = [mesh.matrix_world @ v.co for v in ev.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    # put the palm face (inner x extent) exactly at the clap plane x = CENTER.x
    inner = mx.x if side == 'left' else mn.x
    delta = Vector((CENTER.x - inner, CENTER.y - (mn.y + mx.y) / 2, CENTER.z - (mn.z + mx.z) / 2))
    for ob in movers:
        m_ = ob.matrix_world.copy(); m_.translation += delta; ob.matrix_world = m_
    root = bpy.data.objects.new(f'S22 | {side} clap motion', None); scene.collection.objects.link(root)
    for ob in movers:
        mw = ob.matrix_world.copy(); ob.parent = root; ob.matrix_world = mw
    hands[side] = (root, mesh, (mn, mx))

# one clap: apart -> contact (brief) -> apart
CONTACT = START + 22
keys = [(START, .045), (CONTACT - 12, .038), (CONTACT, .0), (CONTACT + 3, .0), (CONTACT + 16, .036), (END, .044)]
for side, sgn in (('left', -1), ('right', 1)):
    root = hands[side][0]
    for f, gap in keys:
        root.location = (sgn * gap, 0, 0); root.keyframe_insert('location', frame=f)

cd = bpy.data.cameras.new('CAM_SHOT_22'); cd.lens = 35; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .01; cd.clip_end = 30; cd.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_22', cd); scene.collection.objects.link(cam); scene.camera = cam
pos = Vector((-.01, .35, -1.18)); tgt = Vector((.03, .22, .05))
dd = (tgt - pos).normalized(); r = dd.cross(Vector((0, 1, 0))).normalized(); up = (-dd).cross(r).normalized()
cam.location = pos; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = Matrix((r, up, -dd)).transposed().to_quaternion()

scene.frame_start, scene.frame_end = START, END
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S22_')
scene['shot_id'] = 'SHOT_22'
scene['shot_description'] = 'Locked eye-level three-quarter: two hands away from the handlebar clap once; phone remains in the holder of the stopped motorcycle behind.'
scene['scientific_caveat'] = 'Closing gesture only.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 92 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_22_full_60fps_1080.blend'))
print('SHOT22_READY')
