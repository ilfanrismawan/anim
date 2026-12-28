import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix

ROOT=Path(__file__).parent
ASSET=ROOT.parent/'assets'/'hand_reference'/'hand-posable.glb'
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes,bpy.data.curves,bpy.data.cameras,bpy.data.lights,bpy.data.armatures):
    for d in list(datablocks):
        if d.users==0: datablocks.remove(d)

def mat(name,c,rough=.45,metal=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    return m
skin=mat('S11 | warm natural skin',(.42,.23,.17),.55)
wood=mat('S11 | smoked oak table',(.075,.046,.031),.54)
traymat=mat('S11 | satin graphite anodized tray',(.055,.075,.088),.26,.66)
trayedge=mat('S11 | tray edge highlight',(.19,.22,.23),.23,.78)
glassmat=mat('S11 | clear soda lime glass',(.72,.86,.84),.08,.02)
glass_bsdf=next(n for n in glassmat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
if 'Transmission Weight' in glass_bsdf.inputs: glass_bsdf.inputs['Transmission Weight'].default_value=.78
if 'IOR' in glass_bsdf.inputs: glass_bsdf.inputs['IOR'].default_value=1.45
watermat=mat('S11 | water',(.22,.57,.68),.11,.05)
liquid=mat('S11 | amber tea',(.28,.10,.025),.20,.02)
background=mat('S11 | deep blue studio',(.018,.029,.041),.82)

def cube(name,loc,dims,material,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material)
    if bevel:
        b=o.modifiers.new('Soft product edge','BEVEL'); b.width=bevel; b.segments=5
        o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return o

def cyl(name,loc,radius,depth,material,verts=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    bevel=o.modifiers.new('Rounded rim','BEVEL'); bevel.width=min(depth*.22,.003); bevel.segments=3
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL'); return o

def parent_world(o,root):
    mw=o.matrix_world.copy(); o.parent=root; o.matrix_parent_inverse=root.matrix_world.inverted(); o.matrix_world=mw

# Warm studio tabletop and soft blue-gray background.
table=cube('S11 | tabletop',(0,.13,.78),(2.7,2.2,.10),wood,.035)
bg=cube('S11 | background wall',(0,1.08,1.5),(3.0,.08,2.5),background,.03)

# Two instances of the researched anatomical rigged hand. The second is mirrored to form a natural pair.
hands=[]
for side in ('left','right'):
    before=set(scene.objects); bpy.ops.import_scene.gltf(filepath=str(ASSET)); imported=[o for o in scene.objects if o not in before]
    rig=next(o for o in imported if o.type=='ARMATURE'); mesh=next(o for o in imported if o.type=='MESH' and 'anatomical body' in o.name)
    for o in imported:
        if o not in {rig,mesh}: bpy.data.objects.remove(o,do_unlink=True)
    mesh.name=f'S11 | {side} anatomical hand'; rig.name=f'S11 | {side} hand rig'
    # Match hand skin to the warm, soft studio material and add subtle surface grain.
    for m in mesh.data.materials:
        if m and m.use_nodes:
            p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if p:
                p.inputs['Base Color'].default_value=(.42,.23,.17,1); p.inputs['Roughness'].default_value=.55
                if 'Subsurface Weight' in p.inputs: p.inputs['Subsurface Weight'].default_value=.025
                noise=m.node_tree.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=185; noise.inputs['Detail'].default_value=2
                bump=m.node_tree.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.035; bump.inputs['Distance'].default_value=.004
                m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']); m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    hand_scale=.61
    # Fingers point inward toward the tray; wrists remain at the outer edges.
    rot=-math.pi/2 if side=='left' else math.pi/2
    mirror=Matrix.Diagonal((-1,1,1,1)) if side=='left' else Matrix.Identity(4)
    transform=Matrix.Rotation(rot,4,'Z') @ mirror @ Matrix.Diagonal((hand_scale,hand_scale,hand_scale,1))
    rig.matrix_world=transform @ rig.matrix_world; mesh.matrix_world=transform @ mesh.matrix_world
    # A gentle support grip: fingers curl slightly while keeping each digit separated.
    curls={'index':(8,13,8),'middle':(10,16,10),'ring':(12,19,12),'pinky':(14,21,14)}
    for digit,angles in curls.items():
        for suffix,degrees in zip(('01','02','03'),angles):
            pb=rig.pose.bones.get(f'{digit}_{suffix}_r')
            if pb: pb.rotation_mode='XYZ'; pb.rotation_euler.z=math.radians(degrees)
    # Center the evaluated mesh by side and set the wrist outboard of the tray.
    bpy.context.view_layer.update()
    corners=[mesh.matrix_world @ Vector(c) for c in mesh.bound_box]
    center=Vector(((min(p.x for p in corners)+max(p.x for p in corners))/2,
                   (min(p.y for p in corners)+max(p.y for p in corners))/2,
                   (min(p.z for p in corners)+max(p.z for p in corners))/2))
    goal=Vector((-.265 if side=='left' else .265,-.005,1.045))
    delta=goal-center
    rig_m=rig.matrix_world.copy(); rig_m.translation+=delta; rig.matrix_world=rig_m
    mesh_m=mesh.matrix_world.copy(); mesh_m.translation+=delta; mesh.matrix_world=mesh_m
    root=bpy.data.objects.new(f'S11 | {side} hand motion',None); scene.collection.objects.link(root)
    parent_world(rig,root); parent_world(mesh,root)
    hands.append(root)

# Rigid serving tray with softened, machined satin-black finish.
trayroot=bpy.data.objects.new('S11 | balanced tray control',None); scene.collection.objects.link(trayroot)
tray=cube('S11 | rounded rectangular tray',(0,0,1.105),(.59,.37,.042),traymat,.035)
rim=cube('S11 | subtle tray underside rim',(0,0,1.083),(.565,.345,.008),trayedge,.03)
parent_world(tray,trayroot); parent_world(rim,trayroot)
# Glass sits firmly on the tray, with a heavy foot, a curved drinking bowl and a small drink volume.
glassroot=bpy.data.objects.new('S11 | steady glass control',None); scene.collection.objects.link(glassroot)
foot=cyl('S11 | glass foot',(0,0,1.132),.058,.012,glassmat)
stem=cyl('S11 | glass stem',(0,0,1.174),.013,.075,glassmat,48)
bowl=cyl('S11 | glass bowl',(0,0,1.251),.054,.105,glassmat)
lip=cyl('S11 | polished glass lip',(0,0,1.306),.054,.004,glassmat)
drink=cyl('S11 | tea inside glass',(0,0,1.244),.048,.055,liquid)
for o in (foot,stem,bowl,lip,drink): parent_world(o,glassroot)

# Camera follows the lateral hand movement then eases into a stable hold.
camdata=bpy.data.cameras.new('CAMDATA_SHOT_11'); cam=bpy.data.objects.new('CAM_SHOT_11',camdata); scene.collection.objects.link(cam)
camdata.type='PERSP'; camdata.lens=48; camdata.sensor_fit='AUTO'; camdata.dof.use_dof=False; camdata.clip_start=.01; camdata.clip_end=100
target=Vector((0,0,1.05))
for frame,x in ((2047,-.08),(2100,-.03),(2170,.015),(2240,.02),(2352,.02)):
    cam.location=Vector((x,-2.35,1.45)); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
    cam.keyframe_insert(data_path='location',frame=frame,group='Lateral camera truck then hold'); cam.keyframe_insert(data_path='rotation_quaternion',frame=frame,group='Lateral camera truck then hold')
scene.camera=cam

# The hands shift first; the tray counters the movement and the glass stays centered with reduced motion.
for frame,hand_dx in ((2047,-.045),(2090,-.045),(2160,.045),(2220,.045),(2280,-.015),(2352,0)):
    for root in hands:
        root.location.x=hand_dx; root.keyframe_insert(data_path='location',frame=frame,group='Hands carrying the tray')
    trayroot.location.x=-hand_dx*.36; trayroot.keyframe_insert(data_path='location',frame=frame,group='Gentle tray correction')
    glassroot.location.x=-hand_dx*.12; glassroot.keyframe_insert(data_path='location',frame=frame,group='Reduced glass movement')
for act in bpy.data.actions:
    for fc in getattr(act,'fcurves',[]):
        for kp in fc.keyframe_points: kp.interpolation='BEZIER'

def area(name,loc,power,size,color):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size; d.color=color
    o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,1.0))-o.location).to_track_quat('-Z','Y').to_euler()
area('S11 | large neutral softbox',(-.75,-.8,2.25),330,1.25,(.84,.90,1.0))
area('S11 | warm rim light',(.75,.28,1.85),190,.85,(1.0,.66,.43))
area('S11 | cool fill',(0,-1.1,1.15),80,.8,(.58,.74,1.0))
world=bpy.data.worlds.new('S11 | studio world') if not bpy.data.worlds else bpy.data.worlds[0]; scene.world=world
world.use_nodes=True; world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.022,.032,.045,1); world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.38

scene.render.engine='BLENDER_EEVEE'; scene.render.fps=60; scene.render.fps_base=1
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=32
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
scene.frame_start=2047; scene.frame_end=2352; scene.render.filepath=str(ROOT/'full_frames'/'S11_')
scene['shot_id']='SHOT_11'; scene['shot_description']='Two anatomical hands carry a tray with a glass, making a gentle correction so the glass moves less.'
scene['scientific_caveat']='Analogy for the goal of reducing shake only; a glass and tray are not an image sensor or an OIS mechanism.'
scene['output_spec']='1080x1920; Eevee; 60 fps; 306 frames'
scene.frame_set(2047)
out=ROOT/'shot_11_full_60fps_1080.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT11_READY',out,scene.render.engine,scene.frame_start,scene.frame_end,scene.render.resolution_x,scene.render.resolution_y,scene.render.fps)
