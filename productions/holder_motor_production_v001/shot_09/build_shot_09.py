import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).parent
scene = bpy.context.scene
scene.frame_set(436)
phone = bpy.data.objects.get('PHONE_Root')
hand = bpy.data.objects.get('SHOT03_HAND_Control')
if not phone or not hand:
    raise RuntimeError('Expected reusable phone and hand rig from Shot 03 was not found')

# Freeze the previously checked hand pose, detach the phone from the hidden mount,
# then make the hand follow the phone as one rigid held assembly.
phone_world = phone.matrix_world.copy()
hand_world = hand.matrix_world.copy()
screen_obj = bpy.data.objects.get('PHONE_GenericMapScreen')
screen_world = screen_obj.matrix_world.copy() if screen_obj else None
phone.parent = None
phone.matrix_world = phone_world
phone.animation_data_clear()
hand.animation_data_clear()
hand.parent = phone
hand.matrix_world = hand_world
if screen_obj:
    screen_obj.parent = phone
    screen_obj.matrix_world = screen_world

def tree(root):
    result = {root}
    changed = True
    while changed:
        changed = False
        for obj in scene.objects:
            if obj.parent in result and obj not in result:
                result.add(obj)
                changed = True
    return result

keep = tree(phone) | tree(hand)
for obj in scene.objects:
    if obj.type == 'LIGHT' or obj.name == 'STUDIO_TexturedBackdrop':
        keep.add(obj)
for obj in scene.objects:
    obj.hide_render = obj not in keep
for obj in tree(hand):
    obj.hide_render = True

# Remove map graphics and use a neutral diegetic camera preview instead.
screen = bpy.data.objects.get('PHONE_GenericMapScreen')
if screen:
    mat = bpy.data.materials.new('S09_CameraPreview_Glass')
    mat.diffuse_color = (.035, .055, .06, 1)
    mat.use_nodes = True
    bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (.035, .055, .06, 1)
    bs.inputs['Roughness'].default_value = .28
    bs.inputs['Metallic'].default_value = .05
    screen.data.materials.clear()
    screen.data.materials.append(mat)
body = bpy.data.objects.get('Body')
if body and len(body.data.materials) > 6:
    display_mat = body.data.materials[6]
    if display_mat and display_mat.use_nodes:
        display_bs = next(n for n in display_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        for link in list(display_mat.node_tree.links):
            if link.to_node == display_bs and link.to_socket.name in {'Base Color', 'Emission Color', 'Emission'}:
                display_mat.node_tree.links.remove(link)
        display_bs.inputs['Base Color'].default_value = (.018, .025, .028, 1)
        display_bs.inputs['Roughness'].default_value = .24
        display_bs.inputs['Metallic'].default_value = .04
for obj in scene.objects:
    if obj.name.startswith('PHONE_MapRoute') or obj.name.startswith('SHOT03_MapPark'):
        obj.hide_render = True

def mat(name, color, rough=.5, metal=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    return m

# Import a researched CC0 anatomical right hand with a skinned 16-bone rig.
# Source: Innerscene / MakeHuman-based "Posable anatomical right hand".
asset_path=ROOT.parent/'assets'/'hand_reference'/'hand-posable.glb'
before=set(scene.objects)
bpy.ops.import_scene.gltf(filepath=str(asset_path))
imported=[o for o in scene.objects if o not in before]
hand_arm=next(o for o in imported if o.type=='ARMATURE')
hand_mesh=next(o for o in imported if o.type=='MESH' and o.name.startswith('Avery'))
for o in imported:
    if o not in {hand_arm,hand_mesh}:
        o.hide_render=True; o.hide_viewport=True
hand_arm.name='S09_HAND_AnatomicalRig'; hand_mesh.name='S09_HAND_AnatomicalMesh'
hand_scale=.56
base_transform=Matrix.Translation(Vector((-.024,.164,.160))) @ Matrix.Diagonal((hand_scale,hand_scale,hand_scale,1))
pivot=(base_transform @ Vector((.11,.11,0,1))).to_3d()
hand_transform=Matrix.Translation(Vector((-.02,.23,.160))) @ Matrix.Rotation(-math.pi/2,4,'Z') @ Matrix.Translation(-pivot) @ base_transform
hand_arm.matrix_world=hand_transform @ hand_arm.matrix_world
hand_mesh.matrix_world=hand_transform @ hand_mesh.matrix_world
# Relax the fingers into a gentle grip with small, staggered joint bends.
curl={
    'index':(12,24,10), 'middle':(16,30,14),
    'ring':(21,35,17), 'pinky':(26,40,20),
}
for digit,angles in curl.items():
    for suffix,degrees in zip(('01','02','03'),angles):
        pb=hand_arm.pose.bones.get(f'{digit}_{suffix}_r')
        if pb:
            pb.rotation_mode='XYZ'; pb.rotation_euler.z=math.radians(degrees)
hand_mesh.hide_render=False; hand_mesh.hide_viewport=False
hand_arm.hide_render=False; hand_arm.hide_viewport=False
# Keep the hand cropped at its wrist; no forearm extension is added.
hand_skin=next((m for m in hand_mesh.data.materials if m),None)
if hand_skin and hand_skin.use_nodes:
    skin_bsdf=next((n for n in hand_skin.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if skin_bsdf:
        skin_bsdf.inputs['Roughness'].default_value=.58
        skin_bsdf.inputs['Base Color'].default_value=(.34,.16,.11,1)
        if 'Subsurface Weight' in skin_bsdf.inputs:
            skin_bsdf.inputs['Subsurface Weight'].default_value=.035
        skin_nodes=hand_skin.node_tree
        pore=skin_nodes.nodes.new('ShaderNodeTexNoise'); pore.inputs['Scale'].default_value=210
        pore.inputs['Detail'].default_value=2.0; pore.inputs['Roughness'].default_value=.68
        skin_bump=skin_nodes.nodes.new('ShaderNodeBump'); skin_bump.inputs['Strength'].default_value=.055
        skin_bump.inputs['Distance'].default_value=.009
        skin_nodes.links.new(pore.outputs['Fac'],skin_bump.inputs['Height'])
        skin_nodes.links.new(skin_bump.outputs['Normal'],skin_bsdf.inputs['Normal'])
for obj in list(scene.objects):
    if obj.name.startswith('S09_HAND_'):
        world=obj.matrix_world.copy(); obj.parent=phone
        obj.matrix_parent_inverse=phone.matrix_world.inverted(); obj.matrix_world=world

sky = mat('S09_Viewfinder_Sky', (.18, .27, .28), .7)
soil = mat('S09_Pot_Soil', (.065, .042, .025), .95)
terracotta = mat('S09_Pot_Ceramic', (.34, .105, .065), .55)
leaf1 = mat('S09_Leaf_DeepGreen', (.035, .16, .075), .63)
leaf2 = mat('S09_Leaf_LightGreen', (.10, .27, .10), .58)
sky_bs=next(n for n in sky.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
if 'Emission Color' in sky_bs.inputs:
    sky_bs.inputs['Emission Color'].default_value=(.16,.25,.25,1)
    sky_bs.inputs['Emission Strength'].default_value=.6
if screen:
    screen.data.materials.clear()
    screen.data.materials.append(sky)

# Add one simple diegetic viewfinder image on the screen, with no labels or text.
def cube(name, loc, dims, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new('Soft screen edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
    return o

def disk(name, loc, radius, depth, material, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o

sx, sy, sz = screen.matrix_world.translation if screen else (0, .235, .198)
# Screen image plane sits just above the glass plane facing the audience at -Z.
patch = cube('S09_Diegetic_Viewfinder', (sx, sy+.005, sz-.0005), (.064, .112, .0003), sky, .002)
patch.parent = phone
patch.matrix_parent_inverse = phone.matrix_world.inverted()
patch.matrix_world.translation = Vector((sx, sy+.008, sz-.0005))
ground = cube('S09_Viewfinder_Ground', (sx, sy-.038, sz-.001), (.064, .035, .0004), leaf1)
ground.parent = phone
ground.matrix_parent_inverse = phone.matrix_world.inverted()
ground.matrix_world.translation = Vector((sx, sy-.017, sz-.001))
# A tiny potted plant silhouette inside the live preview.
mini_pot = disk('S09_Viewfinder_Mini_Pot', (sx, sy-.001, sz-.0014), .008, .0007, terracotta, 32)
mini_pot.parent = phone; mini_pot.matrix_parent_inverse = phone.matrix_world.inverted(); mini_pot.matrix_world.translation = Vector((sx, sy-.001, sz-.0014))
for i, (dx, dy, scale, material) in enumerate(((-.009,.012,.010,leaf1),(-.003,.018,.012,leaf2),(.005,.014,.011,leaf1),(.010,.020,.009,leaf2),(0,.027,.010,leaf1))):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(sx+dx, sy+dy, sz-.0015))
    o = bpy.context.object; o.name=f'S09_Viewfinder_Leaf_{i+1}'; o.scale=(scale, scale*.55, .0005); o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    o.parent=phone; o.matrix_parent_inverse=phone.matrix_world.inverted(); o.matrix_world.translation=Vector((sx+dx,sy+dy,sz-.0015))

# Real potted plant is beyond the phone's rear camera axis; Y is up in this inherited set.
plant_x, plant_y, plant_z = .075, .365, .43
table_mat = mat('S09_Plant_Table', (.075,.085,.080), .72)
table = cube('S09_Plant_Tabletop', (plant_x,.330,plant_z), (.095,.012,.12), table_mat, .004)
pot = disk('S09_Plant_Pot', (plant_x, plant_y, plant_z), .034, .057, terracotta)
pot.rotation_euler.x = -math.pi/2
pot_bevel = pot.modifiers.new('Soft ceramic lip', 'BEVEL'); pot_bevel.width=.002; pot_bevel.segments=3
soil_disk = disk('S09_Plant_Soil', (plant_x, plant_y+.030, plant_z), .030, .004, soil)
soil_disk.rotation_euler.x = -math.pi/2
rim = bpy.data.objects.new('S09_Pot_Rim', bpy.data.meshes.new('S09_Pot_RimMesh'))
scene.collection.objects.link(rim)
bpy.ops.mesh.primitive_torus_add(major_radius=.032, minor_radius=.0025, major_segments=48, minor_segments=12, location=(plant_x,plant_y+.030,plant_z), rotation=(math.pi/2,0,0))
rim = bpy.context.object; rim.name='S09_Pot_Rim'; rim.data.materials.append(terracotta)
for p in rim.data.polygons: p.use_smooth=True
stem_mat = mat('S09_Stem', (.08,.12,.045), .85)
stem = disk('S09_Plant_Stem', (plant_x, plant_y+.073, plant_z), .003, .085, stem_mat, 20)
stem.rotation_euler.x = -math.pi/2
leaf_positions = [(-.022,.073,.00),(.020,.080,.002),(-.016,.091,-.003),(.016,.101,.004),(-.008,.113,.001),(.008,.126,-.002),(-.025,.105,-.005),(.026,.092,.006)]
for i,(dx,dy,dz) in enumerate(leaf_positions):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=1, location=(plant_x+dx,plant_y+dy,plant_z+dz))
    o=bpy.context.object; o.name=f'S09_Plant_Leaf_{i+1}'; o.scale=(.018,.009,.006); o.rotation_euler.z = math.copysign(.42,dx)
    o.data.materials.append(leaf1 if i%2==0 else leaf2)
    for p in o.data.polygons: p.use_smooth=True

# All additions become renderable after the inherited scene has been pruned.
for obj in scene.objects:
    if obj.name.startswith('S09_'):
        obj.hide_render=False

# Animate only the phone and its parented hand as a small held tilt; plant stays fixed.
phone.rotation_mode='XYZ'
base_rot=phone.rotation_euler.copy()
for frame, angle in ((1615,0),(1645,math.radians(4)),(1680,math.radians(-3)),(1720,math.radians(1.7)),(1760,0),(1806,0)):
    phone.rotation_euler=(base_rot.x,base_rot.y+angle,base_rot.z)
    phone.keyframe_insert(data_path='rotation_euler', frame=frame, group='Shot 09 gentle hand tilt')

# Gentle camera follow, framed to show the hand-held phone in foreground and target plant behind it.
if bpy.data.objects.get('CAM_SHOT_09'):
    bpy.data.objects.remove(bpy.data.objects['CAM_SHOT_09'], do_unlink=True)
cam_data=bpy.data.cameras.new('CAMDATA_SHOT_09'); cam=bpy.data.objects.new('CAM_SHOT_09',cam_data); scene.collection.objects.link(cam)
cam_data.type='PERSP'; cam_data.lens=40; cam_data.sensor_fit='AUTO'; cam_data.dof.use_dof=False; cam_data.clip_start=.001; cam_data.clip_end=100
cam.rotation_mode='QUATERNION'
def look_quaternion(pos, target):
    direction=(target-pos).normalized()
    up_ref=Vector((0,1,0))
    right=direction.cross(up_ref).normalized()
    back=-direction
    up=back.cross(right).normalized()
    return Matrix((right,up,back)).transposed().to_quaternion()
for frame,pos,target in ((1615,Vector((.09,.30,-.57)),Vector((-.07,.31,.27))),(1806,Vector((.07,.30,-.57)),Vector((-.07,.31,.27)))):
    cam.location=pos; cam.rotation_quaternion=look_quaternion(pos,target)
    cam.keyframe_insert(data_path='location',frame=frame,group='Shot 09 follow')
    cam.keyframe_insert(data_path='rotation_quaternion',frame=frame,group='Shot 09 follow')
scene.camera=cam

scene.render.engine='BLENDER_EEVEE'; scene.render.fps=60; scene.render.fps_base=1.0
scene.frame_start=1615; scene.frame_end=1806
scene['shot_id']='SHOT_09'
scene['shot_description']='A hand holds the phone and tilts gently toward a stationary potted plant; the relative camera direction changes.'
scene['scientific_caveat']='Illustrative hand motion and camera view; not a measurement of stabilization performance.'
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=32
scene.render.filepath=str(ROOT/'full_frames'/'S09_')
scene.frame_set(1615)
out=ROOT/'shot_09_full_60fps_1080.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT09_SCENE',out,'ENGINE',scene.render.engine,'RANGE',scene.frame_start,scene.frame_end,'REUSED_HAND',hand.name,'REUSED_PHONE',phone.name)

# Contact sheet stills only; do not render a video preview.
qa=ROOT/'qa'; scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=16
for frame in (1615,1645,1680,1720,1760,1806):
    scene.frame_set(frame); scene.render.filepath=str(qa/f'S09_QA_{frame:04d}.png'); bpy.ops.render.render(write_still=True); print('QA_STILL',frame)

