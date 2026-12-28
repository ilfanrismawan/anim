import bpy, math, json, hashlib
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).parent
PHONE_SRC = Path(r'D:\Anim\Assets\01_existing_iphone_prepared.blend')
FPS = 30
# Reset only this new scene.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.collections, bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    pass
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.fps=FPS; scene.frame_start=1; scene.frame_end=90
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
looks=[e.identifier for e in scene.view_settings.bl_rna.properties['look'].enum_items]
if 'AgX - Medium High Contrast' in looks: scene.view_settings.look='AgX - Medium High Contrast'
scene.world.color=(0.035,0.045,0.065)
scene.render.image_settings.color_depth='8'

col=bpy.data.collections.new('ASSET_HolderMotor_Concept'); scene.collection.children.link(col)
def move_to_col(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)

def mat(name, color, metallic=0.0, rough=0.35, noise_scale=160.0, bump_distance=0.00015, bump_strength=0.14):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links
    bs=nodes.get('Principled BSDF'); bs.inputs['Metallic'].default_value=metallic; bs.inputs['Roughness'].default_value=rough
    if bs.inputs.get('Specular IOR Level'): bs.inputs['Specular IOR Level'].default_value=0.32 if metallic<0.1 else 0.42
    noise=nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=noise_scale; noise.inputs['Detail'].default_value=3.0; noise.inputs['Roughness'].default_value=0.72
    ramp=nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=0.18; ramp.color_ramp.elements[1].position=0.82
    ramp.color_ramp.elements[0].color=(*(max(0.0,c*0.62) for c in color),1)
    ramp.color_ramp.elements[1].color=(*(min(1.0,c*1.32) for c in color),1)
    bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=bump_strength; bump.inputs['Distance'].default_value=bump_distance
    links.new(noise.outputs['Fac'],ramp.inputs['Fac']); links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
    links.new(noise.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m
MAT_BAR=mat('Black matte glass-filled nylon',(0.006,0.008,0.012),0.0,0.70,72,.00016,.22)
MAT_RUBBER=mat('Black rubberized contact pads',(0.005,0.007,0.010),0,0.94,96,.00018,.30)
MAT_METAL=mat('Black-oxide steel fasteners',(0.022,0.028,0.036),0.48,0.40,105,.00008,.12)
MAT_ORANGE=mat('Pivot collar black polymer',(0.012,0.017,0.023),0.06,0.58,90,.00008,.14)
MAT_STAGE=mat('Textured charcoal backdrop',(0.025,0.038,0.060),0,0.92,32,.0015,.08)

def cube(name, loc, scale, material, bevel=0.002):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); move_to_col(o)
    if material: o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('Soft machined edges','BEVEL'); mod.width=bevel; mod.segments=3
        o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return o

def cyl_between(name, a, b, radius, material, vertices=32):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=d.length, location=(a+b)/2)
    o=bpy.context.object; o.name=name; q=d.to_track_quat('Z','Y')
    for v in o.data.vertices: v.co=q @ v.co
    move_to_col(o)
    if material:o.data.materials.append(material)
    mod=o.modifiers.new('Rounded rims','BEVEL'); mod.width=min(radius*.15,.0015); mod.segments=2; o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

def parent_keep_world(obj, parent):
    mat_world=obj.matrix_world.copy(); obj.parent=parent; obj.matrix_world=mat_world

# Main hierarchy and controls.
root=bpy.data.objects.new('ASSET_Root',None); col.objects.link(root); root.empty_display_type='PLAIN_AXES'; root.empty_display_size=.03
bar_root=bpy.data.objects.new('RIG_HandlebarRoot',None); col.objects.link(bar_root); parent_keep_world(bar_root,root)
mount=bpy.data.objects.new('RIG_MountVibration',None); col.objects.link(mount); parent_keep_world(mount,bar_root)
mount['vibration_amplitude_m']=0.00055
mount['vibration_frequency_hz']=2.5
mount['vibration_enabled']=1.0
mount['visualization_note']='Slowed, exaggerated illustrative vibration; not a measured motor waveform.'
# Driver expresses a conceptual, repeatable low-frequency motion at 30 fps.
f=mount.driver_add('location',2); drv=f.driver; drv.type='SCRIPTED'; drv.expression='amp * enabled * sin(frame * freq * 2.0 * pi / 30.0)'
for n,p in [('amp','vibration_amplitude_m'),('freq','vibration_frequency_hz'),('enabled','vibration_enabled')]:
    v=drv.variables.new(); v.name=n; v.type='SINGLE_PROP'; v.targets[0].id=mount; v.targets[0].data_path=f'["{p}"]'
# Bar, clamp, stem and cradle. Axis X is handlebar left/right, Z points upward.
bar=cyl_between('HANDLEBAR_Generic',(-.12,.045,.26),(.12,.045,.26),.010,MAT_BAR,48); parent_keep_world(bar,bar_root)
# Two bar collars and fasteners.
for x in (-.032,.032):
    c=cyl_between('HANDLEBAR_Collar',(x,.045,.246),(x,.045,.274),.013,MAT_METAL,32); parent_keep_world(c,bar_root)
# Clamp around the handlebar, central stem rising toward the phone.
clamp=cube('MOUNT_BarClamp',(0,.058,.26),(.042,.028,.038),MAT_BAR,.004); parent_keep_world(clamp,mount)
for x in (-.014,.014):
    bolt=cyl_between('MOUNT_ClampBolt',(x,.058,.245),(x,.058,.253),.004,MAT_METAL,16); parent_keep_world(bolt,mount)
stem=cyl_between('MOUNT_Stem',(0,.067,.26),(0,.158,.215),.0065,MAT_BAR,24); parent_keep_world(stem,mount)
ball=bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.014, location=(0,.158,.214)); ball=bpy.context.object; ball.name='MOUNT_AdjustmentBall'; move_to_col(ball); ball.data.materials.append(MAT_METAL); [setattr(poly,'use_smooth',True) for poly in ball.data.polygons]; parent_keep_world(ball,mount)
plate=cube('MOUNT_BackSupport',(0,.235,.211),(.066,.050,.006),MAT_BAR,.003); parent_keep_world(plate,mount)
# Side rails and rubber contact pads; phone source coordinates X-right, Y-top, Z-outward (screen faces -Z).
for sign in (-1,1):
    x=sign*.043
    rail=cube('MOUNT_SideRail',(x,.235,.202),(.008,.150,.012),MAT_BAR,.003); parent_keep_world(rail,mount)
    pad=cube('MOUNT_RubberGrip',(x-sign*.002,.235,.202),(.009,.065,.009),MAT_RUBBER,.003); parent_keep_world(pad,mount)
    jaw=cube('MOUNT_ClampJaw',(x,.235,.202),(.013,.018,.020),MAT_BAR,.003); parent_keep_world(jaw,mount)
    screw=cyl_between('MOUNT_JawFastener',(x-sign*.007,.235,.202),(x-sign*.004,.235,.202),.003,MAT_METAL,16); parent_keep_world(screw,mount)
bottom=cube('MOUNT_BottomLip',(0,.152,.202),(.090,.009,.016),MAT_BAR,.003); parent_keep_world(bottom,mount)
bottom_pad=cube('MOUNT_BottomRubber',(0,.159,.204),(.060,.008,.008),MAT_RUBBER,.003); parent_keep_world(bottom_pad,mount)
# Refinement: visible adjustment hardware, fastener heads, and grippy contact ribs.
for sign in (-1,1):
    # Flush hex fasteners on the outer side of both phone jaws.
    bolt=cyl_between('DETAIL_JawHexBolt',(sign*.051,.235,.202),(sign*.055,.235,.202),.0045,MAT_METAL,6); parent_keep_world(bolt,mount)
    washer=cyl_between('DETAIL_JawWasher',(sign*.048,.235,.202),(sign*.051,.235,.202),.006,MAT_BAR,24); parent_keep_world(washer,mount)
    # Shallow ribs make the elastomer contact pads legible in close-up.
    for j in range(3):
        yy=.218+j*.017
        rib=cube('DETAIL_GripRib',(sign*.039,yy,.197),(.0025,.0022,.0025),MAT_RUBBER,.0006); parent_keep_world(rib,mount)
# Face-on adjustment boss and an accent ring make the pivot read as a real joint.
boss=cyl_between('DETAIL_PivotBoss',(0,.158,.198),(0,.158,.202),.011,MAT_BAR,32); parent_keep_world(boss,mount)
ring=bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=(0,.158,.196),major_radius=.009,minor_radius=.0012)
ring_obj=bpy.context.object; ring_obj.name='DETAIL_PivotAccentRing'; move_to_col(ring_obj); ring_obj.data.materials.append(MAT_ORANGE); parent_keep_world(ring_obj,mount)
# Small clamp-head bolts and a split line indicate the handlebar collar assembly.
for sign in (-1,1):
    bolt=cyl_between('DETAIL_BarClampBolt',(sign*.014,.058,.239),(sign*.014,.058,.245),.004,MAT_METAL,6); parent_keep_world(bolt,mount)
    seam=cube('DETAIL_ClampSplit',(sign*.024,.058,.26),(.0015,.022,.027),MAT_RUBBER,.0005); parent_keep_world(seam,mount)
# Visual illustration only: phone is a local appended copy from the provided source, source file remains untouched.
with bpy.data.libraries.load(str(PHONE_SRC), link=False) as (data_from,data_to):
    wanted=['Body','Buttons','Cam Bump','Cameras']
    data_to.objects=[name for name in wanted if name in data_from.objects]
phone_root=bpy.data.objects.new('PHONE_Root',None); col.objects.link(phone_root); phone_root.empty_display_type='CIRCLE'; phone_root.empty_display_size=.02
phone_root.location=(0,.235,.202); phone_root.scale=(.04,.04,.04); phone_root.parent=mount; phone_root.matrix_parent_inverse.identity()
# Replace only this local phone copy's display-glass material; the source file remains untouched.
display=mat('OLED display dark glass',(0.006,0.014,0.020),0.12,0.28,220,.00002,.03)
for i,slot in enumerate(bpy.data.objects.get('Body').data.materials):
    if slot and slot.name=='Glass': bpy.data.objects['Body'].data.materials[i]=display
for obj in data_to.objects:
    if obj is None: continue
    col.objects.link(obj); obj.parent=phone_root; obj.matrix_parent_inverse.identity()
# Generic diegetic map-like display, no brand or text; a visual placeholder for opening shots.
# Map lies just above the phone's screen face. The source model's screen face is -Z.
mapmat=mat('Generic navigation display',(0.012,0.060,0.075),0,0.65,180,.00003,.06)
map_bs=mapmat.node_tree.nodes.get('Principled BSDF')
if map_bs.inputs.get('Emission Color'): map_bs.inputs['Emission Color'].default_value=(0.005,0.065,0.075,1)
if map_bs.inputs.get('Emission Strength'): map_bs.inputs['Emission Strength'].default_value=0.65
route=mat('Navigation route line',(0.08,0.82,0.64),0,0.4,120,.00002,.02)
route_bs=route.node_tree.nodes.get('Principled BSDF')
if route_bs.inputs.get('Emission Color'): route_bs.inputs['Emission Color'].default_value=(0.04,0.85,0.64,1)
if route_bs.inputs.get('Emission Strength'): route_bs.inputs['Emission Strength'].default_value=1.0
# A thin plane with map color and curved path, kept fully within screen bounds.
plane=cube('PHONE_GenericMapScreen',(0,.235,.1978),(.071,.145,.00025),mapmat,0); parent_keep_world(plane,mount)
# Route as small connected segments on screen face.
pts=[(-.020,.196),(-.012,.212),(-.017,.232),(.002,.247),(.016,.265)]
for i in range(len(pts)-1):
    a=(pts[i][0],pts[i][1],.1926); b=(pts[i+1][0],pts[i+1][1],.1926)
    q=cyl_between('PHONE_MapRoute',a,b,.0011,route,12); parent_keep_world(q,phone_root)
# Background display is diegetic content; route is an abstract map, not a real navigation screen.
# Ground plinth for consistent object previews.
# No ground slab; the portrait view is a clean object preview with world background.
base=cube('STUDIO_TexturedBackdrop',(0,.22,.56),(.90,1.30,.010),MAT_STAGE,.008)
# Ground unparented; place beneath handlebar and cradle.
# Studio camera setup.
def point(o,target):
    direction=(Vector(target)-o.location).normalized()
    up_ref=Vector((0,1,0))
    right=direction.cross(up_ref).normalized()
    up=(-direction).cross(right).normalized()
    from mathutils import Matrix
    o.rotation_euler=Matrix((right,up,-direction)).transposed().to_euler()
def area(name,loc,power,color,size,target):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.color=color; d.shape='DISK'; d.size=size
    o=bpy.data.objects.new(name,d); col.objects.link(o); o.location=loc; point(o,target)
area('LIGHT_Key',(.40,.38,-.35),18,(0.76,.86,1.0),.50,(0,.15,.15))
area('LIGHT_Fill',(-.40,.22,-.24),7,(1.0,.40,.16),.38,(0,.18,.15))
area('LIGHT_Rim',(.05,.48,.54),26,(.55,.72,1.0),.35,(0,.18,.15))
camd=bpy.data.cameras.new('CAM_AssetHero'); cam=bpy.data.objects.new('CAM_AssetHero',camd); col.objects.link(cam); scene.camera=cam
cam.location=(.22,.25,-.46); point(cam,(0,.20,.14)); camd.type='ORTHO'; camd.ortho_scale=.44; camd.lens=50
scene.render.filepath=str(OUT/'preview_v008_hero.png')
scene.frame_set(1)
# Pack all appended source textures into this derivative file to make it self-contained.
bpy.ops.file.pack_all()
blend=OUT/'holder_motor_mount_concept_v008.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(blend))
# Render hero and two alternate framing previews.
bpy.context.scene.render.resolution_percentage=100
for name,loc,target,scale in [
 ('preview_v008_hero.png',(.22,.25,-.46),(0,.20,.14),.44),
 ('preview_v008_side.png',(.42,.23,-.34),(0,.20,.15),.40),
 ('preview_v008_rear.png',(-.16,.26,.46),(0,.20,.15),.44)]:
    cam.location=loc; point(cam,target); camd.ortho_scale=scale; scene.render.filepath=str(OUT/name); bpy.ops.render.render(write_still=True)
# Reopen proof is done by separate validation invocation after this process.
manifest={
 'project':'holder_motor_storyboard_v001','schema_version':'1.0','asset_id':'HOLDER_MOTOR_MOUNT_CONCEPT_V008',
 'phase':'asset','status':'built_preview_rendered','path':str(blend),
 'reused_source':{'path':str(PHONE_SRC),'asset_id':'PHONE','source_sha256':hashlib.sha256(PHONE_SRC.read_bytes()).hexdigest(),'source_modified':False},
 'geometry':'Generic handlebar cross-section, bar clamp, adjustable stem, phone cradle with elastomer contact pads, appended existing phone exterior.',
 'coordinates':'meters for new mount geometry; appended phone model is scaled to 4 cm per source unit (conceptual composition scale). X is handlebar left/right, Y is phone top/bottom, Z is screen normal (screen faces -Z).',
 'controls':{'RIG_MountVibration.vibration_amplitude_m':'float meters; default 0.00055; parent mount motion on Z','RIG_MountVibration.vibration_frequency_hz':'float; default 2.5 Hz illustrative slow motion, not measured','RIG_MountVibration.vibration_enabled':'float 0/1; gates mount vibration'},
 'anchors':['ASSET_Root','RIG_HandlebarRoot','RIG_MountVibration','PHONE_Root','MOUNT_AdjustmentBall'],
 'material_reference_sources':[{'publisher':'Quad Lock Support','url':'https://support.quadlockcase.com/hc/en-us/articles/6837071986447-Motorcycle','supported_detail':'standard glass-filled nylon, Pro anodized aluminium'},{'publisher':'RAM Mounts','url':'https://rammount.com/products/rap-460z-un7u','supported_detail':'high-strength composite, stainless-steel hardware and rubber caps'}],
 'material_basis':'Reference-matched generic finish: black matte composite body, black rubber contact pads, blackened hardware with restrained edge highlights. Form remains a non-specific concept, not a product-exact reconstruction.',
 'caveats':['Holder and motor hardware are generic explanatory concepts, not a particular product.','Phone model source has no confirmed SKU or real-world calibration; the scaled composition is illustrative.','Vibration motion is intentionally slowed and enlarged for readability; it is not measured waveform data.','Generic screen map graphics are diegetic illustrative content and contain no claim about Apple UI.'],
 'previews':[str(OUT/n) for n in ['preview_v008_hero.png','preview_v008_side.png','preview_v008_rear.png']]
}
(OUT/'asset_manifest_delta_v008.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('SAVED',blend)
print('OBJECTS',len(bpy.data.objects))





















