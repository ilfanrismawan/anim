"""SHOT_13 - follow the physical path frame -> steering head -> handlebar -> holder.

Narration: "Getaran itu merambat lewat rangka, setang, lalu dudukan ponsel."
Plan range: frames 2575-2874 (300 frames, 5.0 s @ 60 fps).

Starts from the Shot 04 scene (existing holder + phone assets, untouched source files)
and adds a generic frame / steering assembly around the existing handlebar clamp.
Asset axes: X = left/right, +Y = up, +Z = forward (phone back and lens face +Z).
Vibration is illustrative (slowed, enlarged), not measured.
Run:  blender -b -P build_shot_13.py
"""
import bpy, math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).parent
SRC = ROOT.parent / 'shot_04' / 'shot_04_full_60fps_1080.blend'
START, END = 2575, 2874
FPS = 60
bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene

# ---------------------------------------------------------------- clean inherited shot rigs
for o in list(scene.objects):
    if o.type == 'CAMERA' or o.name.startswith(('CAM_TARGET_', 'S13_')):
        bpy.data.objects.remove(o, do_unlink=True)
for n in ('STUDIO_TexturedBackdrop', 'HANDLEBAR_Generic'):
    o = bpy.data.objects.get(n)
    if o: o.hide_render = True; o.hide_viewport = True

# ---------------------------------------------------------------- materials
def mat(name, color, rough=.4, metallic=0.0, noise=0.0, noise_scale=120.0, coat=0.0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metallic
    if coat and bs.inputs.get('Coat Weight'):
        bs.inputs['Coat Weight'].default_value = coat; bs.inputs['Coat Roughness'].default_value = .12
    if noise:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = noise_scale
        tex.inputs['Detail'].default_value = 4.0
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = noise
        bump.inputs['Distance'].default_value = .0004
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (*(c * .78 for c in color), 1)
        ramp.color_ramp.elements[1].color = (*(min(1, c * 1.18) for c in color), 1)
        nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
        nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    return m

FRAME   = mat('S13 | satin black frame paint', (.012, .014, .018), .38, .0, .05, 90, coat=.35)
ALLOY   = mat('S13 | cast aluminium triple clamp', (.42, .43, .44), .42, .85, .15, 240)
FORK    = mat('S13 | polished fork stanchion', (.62, .63, .65), .16, 1.0)
STEEL   = mat('S13 | zinc plated fastener', (.55, .56, .58), .30, 1.0)
ORANGE  = mat('S13 | orange accent joint', (.95, .32, .05), .42, .0)
RUBBER  = mat('S13 | black grip rubber', (.010, .011, .013), .9, .0, .25, 160)
BACKDROP = mat('S13 | textured charcoal backdrop', (.05, .075, .11), .92, .0, .08, 30)
bar_src = bpy.data.objects.get('HANDLEBAR_Generic')
BAR = bar_src.data.materials[0] if bar_src and bar_src.data.materials else FRAME

# ---------------------------------------------------------------- helpers
def finish(o, material, bevel=.0012):
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new('Soft edge', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = True
    o.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return o

def parent_keep(o, p):
    # rigs sit at the origin with identity transform while building, so direct parenting keeps world placement
    o.parent = p

def box(name, loc, dims, material, parent, bevel=.002, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish(o, material, bevel); parent_keep(o, parent); return o

def tube(name, a, b, radius, material, parent, verts=48, bevel=0):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    finish(o, material, bevel); parent_keep(o, parent); return o

def ring(name, center, axis, major, minor, material, parent):
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12, major_radius=major, minor_radius=minor, location=center)
    o = bpy.context.object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(axis).normalized().to_track_quat('Z', 'Y')
    finish(o, material, 0); parent_keep(o, parent); return o

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); scene.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

# ---------------------------------------------------------------- generic bike front structure
XC = -0.11                                 # bike centreline; holder is clamped right of the stem
BAR_Y, BAR_Z = .045, .26
RIG_FRAME = empty('S13_RIG_FrameVibration')
RIG_STEER = empty('S13_RIG_SteeringVibration', parent=RIG_FRAME)

RAKE = Vector((0, -0.72, 0.25)).normalized()          # steering axis pointing down/forward
HEAD_TOP = Vector((XC, -0.062, 0.268)); HEAD_BOT = HEAD_TOP + RAKE * .16
tube('S13 | frame head tube', HEAD_TOP + RAKE * .012, HEAD_BOT, .030, FRAME, RIG_FRAME, 64, .002)
tube('S13 | frame backbone tube', HEAD_TOP + RAKE * .045, (XC, -0.24, -0.48), .025, FRAME, RIG_FRAME)
tube('S13 | frame downtube', HEAD_BOT - RAKE * .03, (XC, -0.86, -0.12), .024, FRAME, RIG_FRAME)
tube('S13 | frame gusset', HEAD_TOP + RAKE * .10, (XC, -0.36, 0.13), .012, FRAME, RIG_FRAME)
ring('S13 | upper headset seal (accent)', HEAD_TOP + RAKE * .020, RAKE, .031, .0036, ORANGE, RIG_FRAME)
# engine hanger on the downtube: visual link back to SHOT_12
DT_A, DT_B = HEAD_BOT - RAKE * .03, Vector((XC, -0.86, -0.12))
LUG = DT_A.lerp(DT_B, .70)
for s in (-1, 1):
    box('S13 | engine hanger plate %s' % ('L' if s < 0 else 'R'), LUG + Vector((s * .0295, -.03, -.035)), (.006, .07, .09), FRAME, RIG_FRAME, .002)
    tube('S13 | engine mount collar %s (accent)' % ('L' if s < 0 else 'R'), LUG + Vector((s * .0325, -.045, -.05)), LUG + Vector((s * .0377, -.045, -.05)), .021, ORANGE, RIG_FRAME, 64, .0012)
    tube('S13 | engine mount nut %s' % ('L' if s < 0 else 'R'), LUG + Vector((s * .040, -.045, -.05)), LUG + Vector((s * .047, -.045, -.05)), .0118, STEEL, RIG_FRAME, 6, .0009)
ring('S13 | lower headset seal (accent)', HEAD_BOT - RAKE * .010, RAKE, .031, .0036, ORANGE, RIG_FRAME)

# steering: triple clamps, fork legs, risers, full-width handlebar
TOP_CLAMP = HEAD_TOP - RAKE * .012
RAKE_ROT = (-math.atan2(-RAKE.z, -RAKE.y), 0, 0)  # aligns box thickness with the steering axis
box('S13 | top triple clamp', TOP_CLAMP, (.26, .020, .075), ALLOY, RIG_STEER, .006, RAKE_ROT)
tube('S13 | steering stem nut', TOP_CLAMP - RAKE * .010, TOP_CLAMP - RAKE * .022, .016, STEEL, RIG_STEER, 6, .001)
ring('S13 | stem nut washer (accent)', TOP_CLAMP - RAKE * .0105, RAKE, .019, .0028, ORANGE, RIG_STEER)
box('S13 | bottom triple clamp', HEAD_BOT + RAKE * .02, (.26, .020, .075), ALLOY, RIG_STEER, .006, RAKE_ROT)
for s in (-1, 1):
    top = Vector((XC + s * .100, TOP_CLAMP.y + .02, TOP_CLAMP.z - .007))
    tube('S13 | fork stanchion %s' % ('L' if s < 0 else 'R'), top, top + RAKE * .82, .021, FORK, RIG_STEER, 64)
    tube('S13 | fork cap %s' % ('L' if s < 0 else 'R'), top - RAKE * .004, top + RAKE * .006, .0225, STEEL, RIG_STEER, 6, .001)
    # riser post from top clamp up to the bar
    rx = XC + s * .045
    tube('S13 | riser post %s' % ('L' if s < 0 else 'R'), (rx, TOP_CLAMP.y + .008, BAR_Z), (rx, BAR_Y - .012, BAR_Z), .013, ALLOY, RIG_STEER)
    ring('S13 | riser base ring %s (accent)' % ('L' if s < 0 else 'R'), (rx, TOP_CLAMP.y + .012, BAR_Z), (0, 1, 0), .0135, .0025, ORANGE, RIG_STEER)
    box('S13 | riser cap %s' % ('L' if s < 0 else 'R'), (rx, BAR_Y + .004, BAR_Z), (.030, .030, .034), ALLOY, RIG_STEER, .004)
    for dz in (-.011, .011):
        tube('S13 | riser cap bolt', (rx, BAR_Y + .019, BAR_Z + dz), (rx, BAR_Y + .024, BAR_Z + dz), .0035, STEEL, RIG_STEER, 6, .0005)
HALF = .30
tube('S13 | handlebar full width', (XC - HALF, BAR_Y, BAR_Z), (XC + HALF, BAR_Y, BAR_Z), .0100, BAR, RIG_STEER, 48)
for s in (-1, 1):
    end = XC + s * HALF
    tube('S13 | grip %s' % ('L' if s < 0 else 'R'), (end - s * .125, BAR_Y, BAR_Z), (end + s * .006, BAR_Y, BAR_Z), .0165, RUBBER, RIG_STEER, 48, .003)

# existing holder hierarchy rides on the steering assembly (driver replaced by baked motion)
hb = bpy.data.objects['RIG_HandlebarRoot']; mount = bpy.data.objects['RIG_MountVibration']
if mount.animation_data:
    for d in list(mount.animation_data.drivers): mount.driver_remove(d.data_path, d.array_index)
mount['vibration_enabled'] = 0.0
HB_BASE = hb.location.copy(); MOUNT_BASE = mount.location.copy()

# ---------------------------------------------------------------- set & light
# enclosing backdrop sphere so the moving camera never sees an edge
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.8, location=(XC, -0.2, 0.0))
bd = bpy.context.object; bd.name = 'S13 | backdrop sphere'; bd.data.materials.append(BACKDROP)
for p_ in bd.data.polygons: p_.use_smooth = True
bd.data.flip_normals() if hasattr(bd.data, 'flip_normals') else None
# diegetic map on the phone screen, as established in SHOT_03
for n in ('PHONE_GenericMapScreen', 'PHONE_MapRoute', 'PHONE_MapRoute.001', 'PHONE_MapRoute.002', 'PHONE_MapRoute.003'):
    o = bpy.data.objects.get(n)
    if o: o.hide_render = False; o.hide_viewport = False
scene.world.use_nodes = False; scene.world.color = (.035, .045, .065)
for n, e in (('LIGHT_Key', 10.0), ('LIGHT_Fill', 4.0), ('LIGHT_Rim', 14.0)):
    l = bpy.data.objects.get(n)
    if l: l.data.energy = e

def area(name, loc, target, energy, color, size):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o); o.location = loc
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y')
area('S13_LIGHT_side_key', (0.85, 0.35, 0.55), (XC, -0.25, 0.15), 70, (1, .97, .93), 1.2)
area('S13_LIGHT_low_fill', (0.70, -0.95, -0.25), (XC, -0.5, 0.0), 26, (.78, .86, 1), 1.0)
area('S13_LIGHT_back_rim', (-0.45, 0.45, -0.55), (XC, -0.1, 0.1), 30, (1, .84, .66), .8)

# ---------------------------------------------------------------- camera: follow the joint chain
cam_d = bpy.data.cameras.new('CAM_SHOT_13'); cam_d.lens = 50; cam_d.sensor_width = 36; cam_d.sensor_fit = 'AUTO'
cam_d.clip_start = .01; cam_d.clip_end = 30; cam_d.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_13', cam_d); scene.collection.objects.link(cam); scene.camera = cam
tgt = empty('CAM_TARGET_SHOT_13')
tgt.rotation_euler = (-math.pi / 2, 0, 0)   # target local Z = world +Y (bike up)
trk = cam.constraints.new('TRACK_TO'); trk.target = tgt; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; trk.use_target_z = True
KEYS = [  # frame, camera position, look target
    (START,       (0.24, -0.60, -0.32), (XC, -0.66, -0.01)),   # engine hanger on the downtube
    (START + 75,  (0.20, -0.20, -0.14), (XC, -0.15, 0.27)),    # backbone joins head tube, headset ring
    (START + 160, (0.16, 0.07, 0.00),   (XC + .03, 0.02, 0.26)),  # top clamp, risers, handlebar
    (START + 235, (0.20, 0.31, -0.13),  (-.005, 0.22, 0.20)),     # holder clamp -> phone in cradle
    (END,         (0.198, 0.312, -0.125), (-.005, 0.22, 0.20)),   # settle and hold
]
for f, p, t in KEYS:
    cam.location = p; tgt.location = t
    cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
for ob in (cam, tgt):
    for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

# ---------------------------------------------------------------- vibration (same illustrative rhythm as SHOT_12)
F_MAIN = 7.5
for f in range(START - 10, END + 11):
    t = (f - START) / FPS; w = 2 * math.pi * F_MAIN * t
    RIG_FRAME.location = (0, .0010 * math.sin(w), .0004 * math.sin(w + .6))
    RIG_STEER.location = (0, .0004 * math.sin(w - .5), .0002 * math.sin(w))
    hb.location = HB_BASE + Vector((0, .0014 * math.sin(w - .5), .0006 * math.sin(w + .1)))
    mount.location = MOUNT_BASE + Vector((0, .0004 * math.sin(w - 1.0), .0003 * math.sin(w - .4)))
    for ob in (RIG_FRAME, RIG_STEER, hb, mount): ob.keyframe_insert('location', frame=f)

# ---------------------------------------------------------------- render settings
scene.frame_start, scene.frame_end = START, END
scene.render.engine = 'BLENDER_EEVEE'; scene.render.fps = FPS; scene.render.fps_base = 1.0
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1080, 1920, 100
if hasattr(scene, 'eevee') and hasattr(scene.eevee, 'taa_render_samples'): scene.eevee.taa_render_samples = 32
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
(ROOT / 'full_frames').mkdir(exist_ok=True)
scene.render.filepath = str(ROOT / 'full_frames' / 'S13_')
scene['shot_id'] = 'SHOT_13'
scene['shot_description'] = 'Follow-path CU along the physical chain: frame downtube, head tube, triple clamp, risers, handlebar, holder clamp, phone back.'
scene['scientific_caveat'] = 'Generic frame/steering concept; vibration slowed and enlarged, uniform rhythm for readability; not measured transmissibility.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 300 frames'
scene.frame_set(START)
out = ROOT / 'shot_13_full_60fps_1080.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT13_READY', out)
