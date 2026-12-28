"""SHOT_19 - side view of holder + phone on a conceptual test stand; vibration range shown,
then ambient light shifts (warm -> cool) as an editorial time-compression cue.

Narration: "Risikonya bergantung pada getaran dan lamanya paparan."
Plan range: frames 4171-4368 (198 frames, 3.3 s @ 60 fps). 35 mm, short lateral truck.
Not a measuring device or a real product test.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).parent
START, END, FPS = 4171, 4368, 60
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent / 'shot_04' / 'shot_04_full_60fps_1080.blend'))
scene = bpy.context.scene
O = bpy.data.objects
for o in list(scene.objects):
    if o.type == 'CAMERA' or o.name.startswith('CAM_TARGET'): bpy.data.objects.remove(o, do_unlink=True)
for n in ('STUDIO_TexturedBackdrop',):
    if O.get(n): O[n].hide_render = True
for n in ('PHONE_GenericMapScreen', 'PHONE_MapRoute', 'PHONE_MapRoute.001', 'PHONE_MapRoute.002', 'PHONE_MapRoute.003'):
    if O.get(n): O[n].hide_render = False
hb = O['RIG_HandlebarRoot']; mount = O['RIG_MountVibration']
if mount.animation_data:
    for d in list(mount.animation_data.drivers): mount.driver_remove(d.data_path, d.array_index)
HB0 = hb.location.copy(); M0 = mount.location.copy()

def mat(name, color, rough=.4, metallic=0.0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1); bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metallic
    return m
GRAPHITE = mat('S19 | test stand graphite', (.035, .045, .058), .4, .6)
ORANGE = mat('S19 | orange accent clamp', (.95, .32, .05), .42)
BACK = mat('S19 | backdrop', (.05, .07, .10), .9)

def tube(name, a, b, r, material, parent=None, verts=40):
    a, b = Vector(a), Vector(b); dd = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=dd.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = dd.to_track_quat('Z', 'Y')
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def box(name, loc, dims, material, bevel=.004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material); b = o.modifiers.new('E', 'BEVEL'); b.width = bevel; b.segments = 3
    return o

# conceptual test stand: post + clamp block on the bar stub, base plate (fixed); the bar rig vibrates.
bx = -.085
tube('S19 | stand post', (bx, .02, .26), (bx, -.30, .26), .014, GRAPHITE)
box('S19 | stand bar clamp', (bx, .045, .26), (.030, .034, .034), ORANGE, .004)
box('S19 | stand base plate', (bx + .03, -.31, .26), (.22, .012, .16), GRAPHITE, .004)
bpy.ops.mesh.primitive_plane_add(size=3, location=(-.75, .1, .2), rotation=(0, math.pi / 2, 0))
bd = bpy.context.object; bd.name = 'S19 | backdrop'; bd.data.materials.append(BACK)
bpy.ops.mesh.primitive_plane_add(size=3, location=(0, -.317, .2), rotation=(math.pi / 2, 0, 0))
fl = bpy.context.object; fl.name = 'S19 | floor'; fl.data.materials.append(BACK)

# lights: key colour/energy animated for the time-compression cue
key = O['LIGHT_Key']; fill = O['LIGHT_Fill']; rim = O['LIGHT_Rim']
d = bpy.data.lights.new('S19_LIGHT_side_key', 'AREA'); d.size = .6
side = bpy.data.objects.new('S19_LIGHT_side_key', d); scene.collection.objects.link(side)
side.location = (.55, .45, .05); side.rotation_mode = 'QUATERNION'
side.rotation_quaternion = (Vector((0, .2, .22)) - side.location).to_track_quat('-Z', 'Y')
scene.world.use_nodes = False
for f, col, e, wc in ((START, (1, .72, .45), 16, (.07, .05, .035)), (START + 95, (1, .72, .45), 16, (.07, .05, .035)),
                      (END - 25, (.58, .72, 1), 8, (.015, .025, .055)), (END, (.58, .72, 1), 8, (.015, .025, .055))):
    d.color = col; d.energy = e; d.keyframe_insert('color', frame=f); d.keyframe_insert('energy', frame=f)
    scene.world.color = wc; scene.world.keyframe_insert('color', frame=f)

# camera: side MS, short lateral truck along the bike axis
cd = bpy.data.cameras.new('CAM_SHOT_19'); cd.lens = 35; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .005; cd.clip_end = 20; cd.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_19', cd); scene.collection.objects.link(cam); scene.camera = cam
cam.rotation_mode = 'QUATERNION'
for f, z in ((START, .17), (END, .29)):
    pos = Vector((.46, .17, z)); tgt = Vector((0, .15, .20 + (z - .23) * .35))
    dd = (tgt - pos).normalized(); r = dd.cross(Vector((0, 1, 0))).normalized(); u = (-dd).cross(r).normalized()
    cam.location = pos; cam.rotation_quaternion = Matrix((r, u, -dd)).transposed().to_quaternion()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)

F = 7.5
for f in range(START - 10, END + 11):
    t = (f - START) / FPS; w = 2 * math.pi * F * t
    hb.location = HB0 + Vector((0, .0018 * math.sin(w), .0007 * math.sin(w + .8)))
    mount.location = M0 + Vector((0, .0008 * math.sin(w - .9), .0006 * math.sin(w - .3)))
    hb.keyframe_insert('location', frame=f); mount.keyframe_insert('location', frame=f)

scene.frame_start, scene.frame_end = START, END
scene.render.engine = 'BLENDER_EEVEE'; scene.render.fps = FPS; scene.render.fps_base = 1
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1080, 1920, 100
scene.eevee.taa_render_samples = 32
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'; scene.render.image_settings.color_depth = '8'
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S19_')
scene['shot_id'] = 'SHOT_19'
scene['shot_description'] = 'Side MS: holder and phone on a conceptual test stand vibrate continuously; light shifts warm to cool to imply longer exposure.'
scene['scientific_caveat'] = 'Not a measuring device or product test; light change is an editorial time cue.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 198 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_19_full_60fps_1080.blend'))
print('SHOT19_READY')
