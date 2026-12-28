"""SHOT_12 - generic engine mount close-up, locked-off low angle.

Narration: "Nah, getaran mesin motor bisa kuat dan terus berulang."
Plan range: frames 2353-2574 (222 frames, 3.7 s @ 60 fps).

Geometry is a generic single-cylinder engine concept bolted to a generic frame
downtube. Vibration is illustrative (slowed + enlarged), not measured data.
Run:  blender -b -P build_shot_12.py
"""
import bpy, math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).parent
START, END = 2353, 2574
FPS = 60

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'SHOT_12'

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

CAST_AL   = mat('S12 | cast aluminium crankcase', (.42, .43, .44), .48, .85, .18, 260)
MACHINED  = mat('S12 | machined aluminium fin edge', (.62, .63, .64), .26, .95)
BARREL    = mat('S12 | black painted cylinder barrel', (.020, .022, .026), .55, .1, .10, 180)
FRAME     = mat('S12 | satin black frame paint', (.012, .014, .018), .38, .0, .05, 90, coat=.35)
STEEL     = mat('S12 | zinc plated fastener', (.55, .56, .58), .30, 1.0)
OXIDE     = mat('S12 | black oxide steel', (.03, .033, .04), .4, .8)
ORANGE    = mat('S12 | orange accent mount collar', (.95, .32, .05), .42, .0)
RUBBER    = mat('S12 | black rubber bushing', (.008, .009, .011), .9, .0, .2, 140)
BACKDROP  = mat('S12 | textured charcoal backdrop', (.025, .038, .060), .92, .0, .08, 30)
CERAMIC   = mat('S12 | spark plug ceramic', (.80, .80, .78), .3, .0)

# ---------------------------------------------------------------- helpers
def finish(o, material, bevel=.0012, smooth=True):
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new('Soft edge', 'BEVEL'); b.width = bevel; b.segments = 3
        b.limit_method = 'ANGLE'
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return o

def box(name, loc, dims, material, parent=None, rot=(0, 0, 0), bevel=.0015):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish(o, material, bevel)
    if parent: o.parent = parent
    return o

def cyl(name, loc, radius, depth, material, parent=None, axis='Z', rot=None, verts=64, bevel=.0008):
    r = {'X': (0, math.pi / 2, 0), 'Y': (math.pi / 2, 0, 0), 'Z': (0, 0, 0)}[axis] if rot is None else rot
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=r)
    o = bpy.context.object; o.name = name
    finish(o, material, bevel)
    if parent: o.parent = parent
    return o

def tube(name, a, b, radius, material, parent=None, verts=48):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    finish(o, material, .0)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    return e

# ---------------------------------------------------------------- frame (receives small motion)
FRAME_ROOT = empty('RIG_FrameVibration')
TUBE_TOP, TUBE_BOT = (0.483, 0, 0.98), (0.123, 0, -0.38)
tube('S12 | frame downtube', TUBE_TOP, TUBE_BOT, .022, FRAME, FRAME_ROOT)
tube('S12 | frame gusset tube', (0.483, 0, 0.98), (0.10, 0, 1.10), .018, FRAME, FRAME_ROOT)
BOLT = Vector((0.205, 0, 0.165))
for side in (-1, 1):
    box('S12 | engine hanger plate %s' % ('L' if side < 0 else 'R'),
        (0.228, side * 0.0295, 0.168), (0.090, 0.006, 0.056), FRAME, FRAME_ROOT, bevel=.002)
    # weld bead where the hanger plate meets the downtube
    cyl('S12 | weld bead %s' % ('L' if side < 0 else 'R'), (0.262, side * 0.0295, 0.168), .0045, .055,
        FRAME, FRAME_ROOT, axis='Z', verts=16, bevel=0)

# ---------------------------------------------------------------- engine (source of vibration)
CRANK = Vector((-0.03, 0, 0.13))
ENGINE_ROOT = empty('RIG_EngineVibration', CRANK)
def E(v):  # world point -> engine-local offset
    return tuple(Vector(v) - CRANK)

cc = cyl('S12 | crankcase', E(CRANK), .118, .13, CAST_AL, ENGINE_ROOT, axis='Y', verts=96, bevel=.006)
cyl('S12 | crankcase side cover', E((CRANK.x - .01, -.069, CRANK.z - .005)), .088, .012, CAST_AL,
    ENGINE_ROOT, axis='Y', verts=96, bevel=.004)
cyl('S12 | side cover machined rim', E((CRANK.x - .01, -.0755, CRANK.z - .005)), .062, .002, MACHINED,
    ENGINE_ROOT, axis='Y', verts=96, bevel=.0006)
for i in range(8):
    a = 2 * math.pi * i / 8 + .3
    p = (CRANK.x - .01 + .078 * math.cos(a), -.0765, CRANK.z - .005 + .078 * math.sin(a))
    cyl('S12 | cover bolt %02d' % i, E(p), .0055, .005, STEEL, ENGINE_ROOT, axis='Y', verts=6, bevel=.0006)

# cylinder barrel tilted forward 20 degrees, with cooling fins
CYL = empty('S12 | cylinder axis', (0, 0, 0), ENGINE_ROOT, rot=(0, math.radians(20), 0))
cyl('S12 | cylinder barrel core', (0, 0, .175), .046, .15, BARREL, CYL, verts=64, bevel=.001)
for i in range(9):
    z = .112 + i * .0145
    w = .128 - abs(i - 4) * .003
    box('S12 | cooling fin %02d' % i, (0, 0, z), (w, .112, .0045), BARREL, CYL, bevel=.0012)
    box('S12 | fin machined edge %02d' % i, (0, -.0562, z), (w - .004, .0012, .0046), MACHINED, CYL, bevel=0)
box('S12 | cylinder head', (0, 0, .272), (.140, .118, .050), CAST_AL, CYL, bevel=.006)
for i in range(4):
    box('S12 | head fin %02d' % i, (0, 0, .302 + i * .011), (.130 - i * .012, .108 - i * .01, .004), CAST_AL, CYL, bevel=.001)
cyl('S12 | spark plug body', (-.035, -.03, .335), .009, .05, CERAMIC, CYL, verts=24)
cyl('S12 | spark plug cap', (-.035, -.03, .37), .013, .035, RUBBER, CYL, verts=24, bevel=.003)
cyl('S12 | head stud A', (.058, -.047, .272), .0045, .056, STEEL, CYL, verts=12)
cyl('S12 | head stud B', (-.058, -.047, .272), .0045, .056, STEEL, CYL, verts=12)

# front engine lug that hangs from the frame plates
box('S12 | front mount lug arm', E((0.135, 0, 0.158)), (.15, .038, .030), CAST_AL, ENGINE_ROOT, bevel=.004)
cyl('S12 | front mount lug eye', E(BOLT), .022, .044, CAST_AL, ENGINE_ROOT, axis='Y', verts=64, bevel=.003)
cyl('S12 | rubber bushing face L', E((BOLT.x, -.0222, BOLT.z)), .0155, .002, RUBBER, ENGINE_ROOT, axis='Y', verts=48, bevel=0)
cyl('S12 | rubber bushing face R', E((BOLT.x, .0222, BOLT.z)), .0155, .002, RUBBER, ENGINE_ROOT, axis='Y', verts=48, bevel=0)
cyl('S12 | through bolt', E(BOLT), .008, .094, STEEL, ENGINE_ROOT, axis='Y', verts=32)
for side in (-1, 1):
    cyl('S12 | orange mount collar %s' % ('L' if side < 0 else 'R'), E((BOLT.x, side * .0352, BOLT.z)),
        .021, .0052, ORANGE, ENGINE_ROOT, axis='Y', verts=64, bevel=.0012)
    cyl('S12 | washer %s' % ('L' if side < 0 else 'R'), E((BOLT.x, side * .0393, BOLT.z)),
        .0145, .0026, STEEL, ENGINE_ROOT, axis='Y', verts=48, bevel=.0005)
    cyl('S12 | hex nut %s' % ('L' if side < 0 else 'R'), E((BOLT.x, side * .0438, BOLT.z)),
        .0118, .0068, OXIDE if side > 0 else STEEL, ENGINE_ROOT, axis='Y', verts=6, bevel=.0009)

# ---------------------------------------------------------------- set, lights, camera
bpy.ops.mesh.primitive_plane_add(size=4, location=(0.1, 0.9, 0.3), rotation=(math.pi / 2, 0, 0))
bd = bpy.context.object; bd.name = 'S12 | backdrop'; bd.data.materials.append(BACKDROP)

def light(name, kind, loc, rot, energy, color=(1, 1, 1), size=.5):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == 'AREA': d.size = size
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o
light('S12 | key soft neutral', 'AREA', (0.55, -0.75, 0.70), (math.radians(55), 0, math.radians(35)), 14, (1, .97, .93), .9)
light('S12 | fill cool', 'AREA', (-0.70, -0.55, 0.10), (math.radians(80), 0, math.radians(-52)), 4, (.75, .85, 1), 1.2)
light('S12 | rim warm', 'AREA', (0.05, 0.55, 0.65), (math.radians(-55), 0, 0), 22, (1, .82, .62), .6)
light('S12 | orange joint kick', 'POINT', (0.30, -0.22, 0.08), (0, 0, 0), .35, (1, .55, .2))

scene.world = bpy.data.worlds.new('S12 world'); scene.world.color = (.035, .045, .065)

cam_d = bpy.data.cameras.new('CAM_SHOT_12'); cam_d.lens = 50; cam_d.sensor_width = 36; cam_d.sensor_fit = 'AUTO'
cam_d.clip_start = .01; cam_d.clip_end = 20; cam_d.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_12', cam_d); scene.collection.objects.link(cam); scene.camera = cam
cam.location = (0.49, -0.92, -0.045)
AIM = Vector((0.125, 0, 0.205))
cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (AIM - cam.location).to_track_quat('-Z', 'Y')

# ---------------------------------------------------------------- vibration (illustrative, baked per frame)
F_MAIN = 7.5     # Hz, slowed for readability (real idle vibration is faster)
A_ENG = .0030    # m, enlarged for readability
A_FRAME = .0010  # frame receives a smaller, slightly lagging motion
ROCK = math.radians(.32)
for f in range(START - 10, END + 11):
    t = (f - START) / FPS; w = 2 * math.pi * F_MAIN * t
    ENGINE_ROOT.location = (CRANK.x + A_ENG * .45 * math.sin(w + .9),
                            0,
                            CRANK.z + A_ENG * (math.sin(w) + .22 * math.sin(2 * w + .4)))
    ENGINE_ROOT.rotation_euler = (0, ROCK * math.sin(w + .5), 0)
    ENGINE_ROOT.keyframe_insert('location', frame=f); ENGINE_ROOT.keyframe_insert('rotation_euler', frame=f)
    FRAME_ROOT.location = (A_FRAME * .35 * math.sin(w + .2), 0, A_FRAME * math.sin(w - .7))
    FRAME_ROOT.keyframe_insert('location', frame=f)

# ---------------------------------------------------------------- render settings
scene.frame_start, scene.frame_end = START, END
scene.render.engine = 'BLENDER_EEVEE'
scene.render.fps = FPS; scene.render.fps_base = 1.0
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1080, 1920, 100
if hasattr(scene, 'eevee') and hasattr(scene.eevee, 'taa_render_samples'): scene.eevee.taa_render_samples = 32
scene.view_settings.view_transform = 'AgX'
looks = [e.identifier for e in scene.view_settings.bl_rna.properties['look'].enum_items]
if 'AgX - Medium High Contrast' in looks: scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
scene.render.filepath = str(ROOT / 'full_frames' / 'S12_')
scene['shot_id'] = 'SHOT_12'
scene['shot_description'] = 'Locked-off low-angle close-up of a generic single-cylinder engine hanging from a frame downtube; repeated engine vibration with smaller lagging frame motion at the bolted mount.'
scene['scientific_caveat'] = 'Generic engine and frame concept. Vibration frequency/amplitude slowed and enlarged for education; not measured data or a specific motorcycle.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 222 frames'
scene.frame_set(START)
out = ROOT / 'shot_12_full_60fps_1080.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT12_READY', out)
