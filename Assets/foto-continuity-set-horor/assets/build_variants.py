import bpy, math, os, sys
from mathutils import Matrix, Vector
ROOT=r'D:\Anim\video\foto-continuity-set-horor'
ASSET=os.path.join(ROOT,'assets'); PRE=os.path.join(ROOT,'previews')
os.makedirs(ASSET,exist_ok=True); os.makedirs(PRE,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0

def set_render(scene):
    scene.render.engine='BLENDER_EEVEE'
    scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
    scene.render.fps=60; scene.render.fps_base=1.0; scene.eevee.taa_render_samples=16
    scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'

def clone_character(prefix, suffix, collection, root_x):
    source_root=bpy.data.objects[prefix+'_ROOT']
    clone_root=source_root.copy(); clone_root.name=prefix+'_ROOT_'+suffix; collection.objects.link(clone_root)
    clone_root.location=(root_x,source_root.location.y,source_root.location.z)
    mapping={source_root:clone_root}
    for src in list(bpy.data.objects):
        if src.parent==source_root:
            dst=src.copy()
            if src.data: dst.data=src.data.copy()
            dst.name=src.name+'_'+suffix
            collection.objects.link(dst); dst.parent=clone_root
            dst.matrix_parent_inverse=src.matrix_parent_inverse.copy()
            dst.location=src.location.copy(); dst.rotation_euler=src.rotation_euler.copy(); dst.scale=src.scale.copy()
            mapping[src]=dst
    return clone_root,mapping

def raise_arm(mapping,prefix,side,deg,center=None):
    # Deform the three sleeve rings into a compact, connected pointing/whisper gesture.
    suffix='_R' if side>0 else '_L'
    source_sleeve=bpy.data.objects.get(prefix+'_Sleeve'+suffix)
    sleeve=mapping.get(source_sleeve) if source_sleeve else None
    if sleeve is None: return
    if center is None: center=-0.72 if prefix=='CHR_Actor_Anonymous' else 0.72
    old=[Vector((center+side*0.27,-0.005,1.34)),Vector((center+side*0.405,-0.03,1.02)),Vector((center+side*0.37,-0.105,0.745))]
    if deg < 50:
        new=[old[0],Vector((center+side*0.43,-0.13,1.30)),Vector((center+side*0.57,-0.20,1.22))]
    else:
        new=[old[0],Vector((center-side*0.16,-0.15,1.47)),Vector((center-side*0.10,-0.25,1.57))]
    sides=len(sleeve.data.vertices)//3
    if len(sleeve.data.vertices)%3: return
    for ri in range(3):
        delta=new[ri]-old[ri]
        for v in sleeve.data.vertices[ri*sides:(ri+1)*sides]: v.co+=delta
    for stem in ('Hand','attach_hand'):
        original=bpy.data.objects.get(prefix+'_'+stem+suffix)
        obj=mapping.get(original) if original else None
        if obj:
            dz=0.065 if stem=='Hand' else 0.08
            dy=0.025 if stem=='Hand' else 0.095
            obj.location=(new[2].x,new[2].y-dy,new[2].z-dz)
def camera_look(cam, point):
    cam.rotation_euler=(Vector(point)-cam.location).to_track_quat('-Z','Y').to_euler()

def prep_scene():
    scene=bpy.context.scene; set_render(scene)
    scene.world.color=(0.06,0.06,0.06)
    return scene

# 1) Reusable pose variants; three paired story beats from existing master characters.
bpy.ops.wm.open_mainfile(filepath=os.path.join(ASSET,'characters_library.blend'))
scene=prep_scene()
cam=scene.camera
if cam:
    cam.location=(0,-7.0,2.45); camera_look(cam,(0,0,1.00)); cam.data.lens=52
source_actor=bpy.data.objects['CHR_Actor_Anonymous_ROOT']; source_crew=bpy.data.objects['CHR_Wardrobe_Crew_ROOT']
for o in list(bpy.data.objects):
    if o.name.startswith(('CHR_Actor_Anonymous','CHR_Wardrobe_Crew')): o.hide_render=True
pose_defs=[('POSE_01_CONTINUITY','Posisi foto continuity',0.0,None),('POSE_02_GESER','Aktris bergeser, kru memberi isyarat',0.22,('crew_raise',38)),('POSE_03_BISIK_REAKSI','Kru mendekat dan aktris bereaksi',-0.04,('crew_raise',60))]
pose_collections=[]
for i,(tag,label,actor_dx,gesture) in enumerate(pose_defs):
    coll=bpy.data.collections.new(tag); scene.collection.children.link(coll); pose_collections.append(coll)
    actor_root,actor_map=clone_character('CHR_Actor_Anonymous',tag,coll,0.18+actor_dx)
    crew_root,crew_map=clone_character('CHR_Wardrobe_Crew',tag,coll,-0.18)
    if gesture:
        raise_arm(crew_map,'CHR_Wardrobe_Crew',-1,gesture[1])
        for nm in ('CHR_Wardrobe_Crew_Clipboard_'+tag,'CHR_Wardrobe_Crew_ClipboardClip_'+tag):
            ob=bpy.data.objects.get(nm)
            if ob: ob.hide_render=True
        if i==2:
            # A slight body lean communicates a private whisper while keeping the clay silhouette organic.
            crew_root.rotation_euler[1]=math.radians(-5)
            actor_root.rotation_euler[1]=math.radians(3)
    actor_root['pose_label']=label; crew_root['pose_label']=label
    actor_root['variant']=tag; crew_root['variant']=tag
    # Clear shadows from attachment empties; retain them as reusable hand hooks.
    for obj in coll.objects:
        obj.hide_viewport=False
# hide leftover source scene staging labels only; retain original master hierarchy in the library file.
# Save at project standard, preview each pose independently.
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
pose_path=os.path.join(ASSET,'character_pose_variants.blend')
bpy.ops.wm.save_as_mainfile(filepath=pose_path)
for coll in pose_collections:
    for other in pose_collections:
        for obj in other.objects: obj.hide_render=(other!=coll)
    scene.render.resolution_x=432; scene.render.resolution_y=768; scene.render.resolution_percentage=100
    scene.render.filepath=os.path.join(PRE,coll.name.lower()+'.png')
    bpy.ops.render.render(write_still=True)
# write convenient contact strip source images; individual views stay available.

# 2) New next-morning whisper setup, sourced from the existing cemetery set.
bpy.ops.wm.open_mainfile(filepath=os.path.join(ASSET,'film_set_cemetery_continuity.blend'))
scene=prep_scene()
# Stage both characters closer to share a readable medium composition.
actor=bpy.data.objects.get('CHR_Actor_Anonymous_ROOT'); crew=bpy.data.objects.get('CHR_Wardrobe_Crew_ROOT')
if actor: actor.location.x=-0.42
if crew: crew.location.x=0.38
# Give the morning exchange its close whisper pose, with the hand near the crew character's face.
cm={o:o for o in bpy.data.objects if o.name.startswith('CHR_Wardrobe_Crew')}
raise_arm(cm,'CHR_Wardrobe_Crew',-1,60,center=0.0)
# Warm, broad morning key and cool fill; practical softbox remains visible as production context.
for light in [o for o in bpy.data.objects if o.type=='LIGHT']:
    if light.name=='Warm_Set_Key':
        light.data.energy=860; light.data.color=(1.0,0.82,0.63); light.data.shape='DISK'; light.data.size=4.8
        light.location=(-2.0,-3.0,4.0); camera_look(light,(0,0,1.15))
    elif light.name=='Cool_Moon_Rim':
        light.name='Morning_Window_Rim'; light.data.energy=320; light.data.color=(0.72,0.82,1.0); light.data.size=3.4
    elif light.name=='Phone_Fill':
        light.data.energy=28; light.data.color=(1.0,0.86,0.68)
    elif light.name=='Softbox_Practical':
        light.data.energy=125; light.data.color=(1.0,0.9,0.76)
if scene.camera:
    scene.camera.location=(0.0,-5.8,2.5); camera_look(scene.camera,(0,0.35,1.0)); scene.camera.data.lens=44
# Broad frontal morning bounce makes facial expressions legible without flattening the cemetery set.
ld=bpy.data.lights.new('Morning_Bounce','AREA'); ld.energy=520; ld.color=(1.0,0.88,0.73); ld.shape='DISK'; ld.size=5.0
lo=bpy.data.objects.new('Morning_Bounce',ld); scene.collection.objects.link(lo); lo.location=(0.0,-3.2,3.4); camera_look(lo,(0,0.1,1.05))
if scene.world and scene.world.node_tree:
    bg=next((n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND'),None)
    if bg: bg.inputs['Color'].default_value=(0.28,0.32,0.39,1); bg.inputs['Strength'].default_value=0.32
scene['variant']='NEXT_MORNING_WHISPER'; scene['description']='Pencahayaan pagi stylized untuk shot aktris melihat kru berbisik; karakter generik anonim.'
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
morning_path=os.path.join(ASSET,'film_set_morning_whisper.blend')
bpy.ops.wm.save_as_mainfile(filepath=morning_path)
scene.render.resolution_x=432; scene.render.resolution_y=768; scene.render.resolution_percentage=100
scene.render.filepath=os.path.join(PRE,'film_set_morning_whisper.png')
bpy.ops.render.render(write_still=True)
print('CREATED',pose_path,morning_path)
print('PREVIEWS',[os.path.join(PRE,tag.lower()+'.png') for tag,_,_,_ in pose_defs]+[os.path.join(PRE,'film_set_morning_whisper.png')])





