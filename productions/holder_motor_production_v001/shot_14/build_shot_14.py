"""SHOT_14 - conceptual camera module clamped on a test shaker, front-on, locked.

Narration: "Kalau getarannya kuat, dengan pola tertentu, dan berlangsung lama,"
Plan range: frames 2875-3108 (234 frames, 3.9 s @ 60 fps).
Reuses the SHOT_08 lens-shift module (optical axis = +Z, cutaway faces -Y).
Vibration is illustrative (slowed, enlarged), not a lab test.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).parent
SRC = ROOT.parent / 'shot_08' / 'shot_08_full_60fps_1080.blend'
START, END, FPS = 2875, 3108, 60
bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene
scene.frame_set(1387)

C = Vector((-.0198, .2978, 0))
sensor_names = {'S06_Sensor_Board', 'S06_Image_Sensor', 'S06_Contact_-1_-1', 'S06_Contact_-1_1', 'S06_Contact_1_-1', 'S06_Contact_1_1'}
lens_names = {'S06_Front_Optic', 'S06_Middle_Optic', 'S06_Rear_Optic', 'S06_Element_Retainer_198', 'S06_Element_Retainer_190', 'S06_Element_Retainer_182'}
shell_names = {'S06_Open_Barrel_Cutaway', 'S06_Front_Lens_Ring'}
module = sensor_names | lens_names | shell_names
base = {}
for n in module:
    o = bpy.data.objects[n]; base[n] = o.location.copy(); o.animation_data_clear(); o.location = base[n]
    o.hide_render = False
for o in scene.objects:
    if o.type == 'CAMERA': o.hide_render = True

def mat(name, color, rough=.4, metallic=0.0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1); bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metallic
    return m
GRAPHITE = mat('S14 | anodized test fixture', (.035, .045, .058), .35, .7)
STEEL = mat('S14 | machined steel', (.55, .56, .58), .28, 1.0)
ORANGE = mat('S14 | orange accent clamp jaw', (.95, .32, .05), .42, .0)
DARK = mat('S14 | shaker body', (.012, .014, .018), .5, .3)
BACK = mat('S14 | backdrop', (.025, .038, .060), .9, .0)

def box(name, loc, dims, material, parent=None, bevel=.0004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new('Edge', 'BEVEL'); b.width = bevel; b.segments = 3
    if parent: o.parent = parent
    return o

def cyl(name, loc, r, depth, material, parent=None, axis='Z', verts=48):
    rot = {'X': (0, math.pi / 2, 0), 'Y': (math.pi / 2, 0, 0), 'Z': (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def empty(name, parent=None):
    e = bpy.data.objects.new(name, None); scene.collection.objects.link(e)
    if parent: e.parent = parent
    return e

# moving table (carries module) and fixed shaker body
TABLE = empty('S14_RIG_ShakerTable'); LENS = empty('S14_RIG_LensGroupLag', TABLE)
for n in module:
    bpy.data.objects[n].parent = LENS if n in lens_names else TABLE
box('S14 | fixture plate', (C.x, C.y, .1585), (.034, .026, .005), GRAPHITE, TABLE)
for s in (-1, 1):
    box('S14 | clamp jaw %s' % ('L' if s < 0 else 'R'), (C.x + s * .0108, C.y, .1635), (.0042, .018, .0058), ORANGE, TABLE)
    cyl('S14 | jaw screw %s' % ('L' if s < 0 else 'R'), (C.x + s * .0141, C.y - .0045, .1635), .0011, .0026, STEEL, TABLE, 'X', 6)
    cyl('S14 | jaw screw %s rear' % ('L' if s < 0 else 'R'), (C.x + s * .0141, C.y + .0045, .1635), .0011, .0026, STEEL, TABLE, 'X', 6)
    cyl('S14 | plate bolt %s' % ('L' if s < 0 else 'R'), (C.x + s * .0145, C.y - .0085, .1615), .0012, .0012, STEEL, TABLE, 'Z', 6)
cyl('S14 | shaker armature', (C.x, C.y, .1515), .006, .009, STEEL, TABLE, 'Z', 48)
box('S14 | shaker body', (C.x, C.y, .1385), (.046, .036, .018), DARK, None, .0012)
cyl('S14 | shaker flexure ring', (C.x, C.y, .1478), .0095, .0016, ORANGE, None, 'Z', 64)
for s in (-1, 1):
    box('S14 | shaker foot %s' % ('L' if s < 0 else 'R'), (C.x + s * .019, C.y, .1285), (.010, .036, .003), DARK, None, .0006)

# backdrop
bpy.ops.mesh.primitive_plane_add(size=1.2, location=(C.x, C.y + .25, .17), rotation=(math.pi / 2, 0, 0))
bd = bpy.context.object; bd.name = 'S14 | backdrop'; bd.data.materials.append(BACK)
scene.world.color = (.035, .045, .065)
# inherited phone-scale lights produce shadow grain at this scale: replace with module-scale rig
for o in list(scene.objects):
    if o.type == 'LIGHT': bpy.data.objects.remove(o, do_unlink=True)
def area(name, loc, energy, size, color):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.size = size; d.color = color
    lo = bpy.data.objects.new(name, d); scene.collection.objects.link(lo); lo.location = loc
    lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = (Vector((C.x, C.y, .17)) - lo.location).to_track_quat('-Z', 'Y')
area('S14_LIGHT_front_key', (C.x + .09, C.y - .16, .25), 1.6, .30, (1, .97, .94))
area('S14_LIGHT_left_fill', (C.x - .16, C.y - .10, .17), .45, .30, (.78, .86, 1))
area('S14_LIGHT_back_rim', (C.x + .02, C.y + .14, .26), 1.2, .20, (1, .84, .66))

# locked front-on camera (symmetry about the optical axis)
for o in list(scene.objects):
    if o.type == 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)
cd = bpy.data.cameras.new('CAM_SHOT_14'); cd.lens = 50; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .001; cd.clip_end = 5; cd.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_14', cd); scene.collection.objects.link(cam); scene.camera = cam
cam.location = (C.x, C.y - .150, .176)
cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector((C.x, C.y, .162)) - cam.location).to_track_quat('-Z', 'Y')

# repeated pattern: steady 7.5 Hz lateral shake with a slow repeating intensity cycle
F = 7.5
for f in range(START - 10, END + 11):
    t = (f - START) / FPS; w = 2 * math.pi * F * t
    env = .80 + .20 * math.sin(2 * math.pi * t / 1.3)
    TABLE.location = (.00034 * env * math.sin(w), 0, .00006 * math.sin(2 * w))
    LENS.location = (.00016 * env * math.sin(w - 1.1), 0, 0)   # moving lens group lags the housing
    TABLE.keyframe_insert('location', frame=f); LENS.keyframe_insert('location', frame=f)

scene.frame_start, scene.frame_end = START, END
scene.render.engine = 'BLENDER_EEVEE'; scene.render.fps = FPS; scene.render.fps_base = 1
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1080, 1920, 100
if hasattr(scene.eevee, 'taa_render_samples'): scene.eevee.taa_render_samples = 32
scene.eevee.shadow_ray_count = 3; scene.eevee.shadow_step_count = 12; scene.eevee.use_fast_gi = False
for l in [o for o in scene.objects if o.type == 'LIGHT']:
    l.data.shadow_filter_radius = 3.0
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'; scene.render.image_settings.color_depth = '8'
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S14_')
scene['shot_id'] = 'SHOT_14'
scene['shot_description'] = 'Front-on locked CU: conceptual lens-shift module clamped to a test shaker; repeated lateral vibration with the moving lens group lagging the housing.'
scene['scientific_caveat'] = 'Conceptual test fixture; vibration slowed and enlarged, not a laboratory test or measured exposure.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 234 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_14_full_60fps_1080.blend'))
print('SHOT14_READY')
