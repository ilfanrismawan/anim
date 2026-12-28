"""SHOT_16 - locked front view of the held phone: preview of the potted plant looks soft,
while the real plant and surroundings stay sharp.

Narration: "Akibatnna, hasil foto atau video bisa menjadi kurang jelas."
Plan range: frames 3349-3594 (246 frames, 4.1 s @ 60 fps).
Reuses the SHOT_09 set (hand-held phone + real potted plant behind it). Y is up, screen faces -Z.
The preview is a blurred diegetic image generated here; UI marks stay sharp, no text.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).parent
SRC = ROOT.parent / 'shot_09' / 'shot_09_full_60fps_1080.blend'
START, END, FPS = 3349, 3594, 60

tex_path = ROOT / 'S16_preview_soft.png'   # made by make_preview_texture.py

# ---------------------------------------------------------------- scene
# Motor is stopped: start from the SHOT_13 bike-front set (holder + phone), freeze all vibration,
# and bring in the real potted plant from SHOT_09 ahead of the bike, along the rear-camera axis.
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent / 'shot_13' / 'shot_13_full_60fps_1080.blend'))
scene = bpy.context.scene
for o in list(scene.objects):
    if o.animation_data and o.type != 'CAMERA': o.animation_data_clear()
for o in list(scene.objects):
    if o.type == 'CAMERA' or o.name.startswith('CAM_TARGET'): bpy.data.objects.remove(o, do_unlink=True)
for n in ('PHONE_GenericMapScreen', 'PHONE_MapRoute', 'PHONE_MapRoute.001', 'PHONE_MapRoute.002', 'PHONE_MapRoute.003'):
    o = bpy.data.objects.get(n)
    if o: o.hide_render = True
phone = bpy.data.objects['PHONE_Root']
with bpy.data.libraries.load(str(SRC), link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith(('S09_Plant', 'S09_Pot'))]
plant_root = bpy.data.objects.new('S16_PlantPlacement', None); scene.collection.objects.link(plant_root)
for o in dst.objects:
    scene.collection.objects.link(o); o.parent = plant_root; o.hide_render = False
# original plant centre (.075,.365,.43) -> re-placed 0.8 m ahead of the phone, scaled to a real pot size
plant_root.matrix_world = Matrix.Translation((-.20, -.02, 1.05)) @ Matrix.Diagonal((2.6, 2.6, 2.6, 1)) @ Matrix.Translation((-.075, -.33, -.43))
sx, sy, sz = .0, .235, .1975
m = bpy.data.materials.new('S16 | soft camera preview'); m.use_nodes = True
nt = m.node_tree; bs = nt.nodes.get('Principled BSDF')
tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(str(tex_path)); tex.image.pack()
nt.links.new(tex.outputs['Color'], bs.inputs['Base Color'])
nt.links.new(tex.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = .85
bs.inputs['Roughness'].default_value = .25
bpy.ops.mesh.primitive_plane_add(size=1, location=(sx, sy + .0015, .1937), rotation=(math.pi, 0, 0))
pv = bpy.context.object; pv.name = 'S16 | camera preview'; pv.scale = (.0655, .1385, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
pv.data.materials.append(m); pv.parent = phone; pv.matrix_parent_inverse = phone.matrix_world.inverted()

# ---------------------------------------------------------------- locked front camera
cd = bpy.data.cameras.new('CAM_SHOT_16'); cd.lens = 50; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
cd.clip_start = .005; cd.clip_end = 50; cd.dof.use_dof = False
cam = bpy.data.objects.new('CAM_SHOT_16', cd); scene.collection.objects.link(cam); scene.camera = cam
pos = Vector((.07, .40, -.50)); tgt = Vector((.0, .19, .45))
direction = (tgt - pos).normalized(); right = direction.cross(Vector((0, 1, 0))).normalized(); up = (-direction).cross(right).normalized()
cam.location = pos; cam.rotation_mode = 'QUATERNION'
cam.rotation_quaternion = Matrix((right, up, -direction)).transposed().to_quaternion()

scene.frame_start, scene.frame_end = START, END
scene.render.engine = 'BLENDER_EEVEE'; scene.render.fps = FPS; scene.render.fps_base = 1
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1080, 1920, 100
scene.eevee.taa_render_samples = 32
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'; scene.render.image_settings.color_depth = '8'
(ROOT / 'full_frames').mkdir(exist_ok=True); scene.render.filepath = str(ROOT / 'full_frames' / 'S16_')
scene['shot_id'] = 'SHOT_16'
scene['shot_description'] = 'Locked rider-side view: phone in the holder of the stopped motorcycle; camera preview of the potted plant is soft while the real plant behind stays sharp.'
scene['scientific_caveat'] = 'Illustrative preview image; blur level is not a measurement.'
scene['output_spec'] = '1080x1920; Eevee; 60 fps; 246 frames'
scene.frame_set(START)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'shot_16_full_60fps_1080.blend'))
print('SHOT16_READY', tuple(round(v, 4) for v in (sx, sy, sz)))
