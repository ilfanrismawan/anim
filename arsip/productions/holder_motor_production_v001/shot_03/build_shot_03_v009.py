import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix
ROOT=Path(__file__).parent
scene=bpy.context.scene# Remove prior shot-specific builds so revisions do not duplicate geometry.
for old in list(scene.objects):
 if old.name.startswith(("SHOT03_HAND_","SHOT03_Map","CAM_SHOT_03","CAM_TARGET_SHOT_03")):
  bpy.data.objects.remove(old, do_unlink=True)
# Shot-local material/light corrections are carried forward from Shot 02.
scene.render.engine='BLENDER_EEVEE'
scene.render.fps=60; scene.render.fps_base=1.0
scene.frame_start=397; scene.frame_end=618
scene['shot_id']='SHOT_03'
scene['shot_description']='Over-the-shoulder view of a stopped motorcycle: a generic hand seats the phone in the holder, shows a simple diegetic map, then returns to the handlebar grip.'
scene['scientific_caveat']='Generic assembly and hand; screen map is illustrative; no real product or movement measurement is claimed.'
# Disable mount vibration while the motorcycle is stopped.
rig=bpy.data.objects.get('RIG_MountVibration')
if rig: rig['vibration_enabled']=0.0
phone=bpy.data.objects.get('PHONE_Root')
if not phone: raise RuntimeError('PHONE_Root missing from source scene')
if phone.animation_data and phone.animation_data.action: phone.animation_data.action=None
# Replace only the diegetic screen shader; hide obsolete abstract map line meshes.
screen=bpy.data.objects.get('PHONE_GenericMapScreen')
if not screen: raise RuntimeError('PHONE_GenericMapScreen missing')
bg=bpy.data.materials.new('SHOT03_MapScreen_Emission'); bg.use_nodes=True; bg.node_tree.nodes.clear()
out=bg.node_tree.nodes.new('ShaderNodeOutputMaterial'); em=bg.node_tree.nodes.new('ShaderNodeEmission')
em.inputs['Color'].default_value=(0.80,0.83,0.79,1.0); em.inputs['Strength'].default_value=0.75
bg.node_tree.links.new(em.outputs['Emission'],out.inputs['Surface']); screen.data.materials.clear(); screen.data.materials.append(bg); screen.hide_render=True
# A rounded diegetic map plane sits just in front of the phone glass and follows the phone.
hx=.0355; hy=.0725; rr=.008; verts=[]
for cx,cy,a0 in ((hx-rr,-hy+rr,-90),(hx-rr,hy-rr,0),(-hx+rr,hy-rr,90),(-hx+rr,-hy+rr,180)):
 for j in range(7):
  a=math.radians(a0+j*15); verts.append(((cx+rr*math.cos(a))*25,(cy+rr*math.sin(a))*25,-.205))
mesh=bpy.data.meshes.new('SHOT03_MapScreen_Mesh'); mesh.from_pydata(verts,[],[list(range(len(verts)))]); mesh.materials.append(bg)
mapplane=bpy.data.objects.new('SHOT03_MapScreen',mesh); scene.collection.objects.link(mapplane); mapplane.parent=phone; mapplane.matrix_parent_inverse=Matrix.Identity(4); mapplane.location=(0,0,0)
# Replace the source phone's single image-textured OLED face with the same simple map background.
body=bpy.data.objects.get('Body')
for i,m in enumerate(body.data.materials):
 if m and m.name=='Material.005': body.data.materials[i]=bg
for obj in scene.objects:
 if obj.name.startswith('PHONE_MapRoute'): obj.hide_render=True

def emission_mat(name,color,strength=0.8):
 m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); out=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); e=m.node_tree.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(*color,1); e.inputs['Strength'].default_value=strength; m.node_tree.links.new(e.outputs['Emission'],out.inputs['Surface']); return m
road=emission_mat('SHOT03_Map_Roads',(0.63,0.67,0.68),0.8)
minor=emission_mat('SHOT03_Map_MinorRoads',(0.76,0.78,0.76),0.8)
route=emission_mat('SHOT03_Map_Route',(0.035,0.22,0.78),1.0)
park=emission_mat('SHOT03_Map_Park',(0.40,0.62,0.42),0.8)
def add_polyline(name,points,radius,material,parent=phone):
 c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.resolution_u=2; c.bevel_depth=radius*25; c.bevel_resolution=2
 sp=c.splines.new('POLY'); sp.points.add(len(points)-1)
 for p,co in zip(sp.points,points): p.co=(co[0]*25,co[1]*25,co[2],1)
 ob=bpy.data.objects.new(name,c); scene.collection.objects.link(ob); ob.parent=parent; ob.matrix_parent_inverse=Matrix.Identity(4); ob.location=(0,0,0); ob.data.materials.append(material); return ob
z=-0.2250
# Simple unlabeled map roads in the screen's local XY plane.
for i,(pts,r) in enumerate([
 ([(-.034,-.055,z),(-.022,-.040,z),(-.012,-.022,z),(.001,-.006,z),(.011,.014,z),(.022,.032,z),(.035,.053,z)],.00075),
 ([(-.035,.034,z),(-.022,.024,z),(-.008,.018,z),(.008,.020,z),(.024,.027,z),(.036,.038,z)],.00055),
 ([(-.035,-.010,z),(-.021,-.004,z),(-.009,.003,z),(.003,.012,z),(.014,.022,z)],.00048),
 ([(-.032,.062,z),(-.019,.050,z),(-.011,.041,z)],.0005),
 ([(.027,-.060,z),(.018,-.043,z),(.010,-.030,z),(.008,-.014,z)],.00055),
 ([(-.03,-.036,z),(-.012,-.044,z),(.009,-.048,z),(.031,-.045,z)],.0005),
]): add_polyline(f'SHOT03_MapRoad_{i:02d}',pts,r,road if i<2 else minor)
add_polyline('SHOT03_MapRoute',[(-.023,-.060,z-.0002),(-.013,-.044,z-.0002),(-.010,-.025,z-.0002),(.001,-.006,z-.0002),(.012,.014,z-.0002),(.014,.033,z-.0002),(.026,.052,z-.0002)],.00115,route)
# Small destination ring, no text or labels.
ringpts=[(.026+.004*math.cos(i*2*math.pi/24),.052+.004*math.sin(i*2*math.pi/24),z-.00035) for i in range(25)]
add_polyline('SHOT03_MapDestination',ringpts,.0008,route)
# Small park patches, also part of the phone display.
def add_patch(name,coords,material):
 mesh=bpy.data.meshes.new(name); verts=[(x*25,y*25,z+.0001) for x,y in coords]; mesh.from_pydata(verts,[],[list(range(len(verts)))]); mesh.materials.append(material); ob=bpy.data.objects.new(name,mesh); scene.collection.objects.link(ob); ob.parent=phone; ob.matrix_parent_inverse=Matrix.Identity(4); ob.location=(0,0,0); return ob
add_patch('SHOT03_MapPark_A',[(-.030,.030),(-.020,.027),(-.016,.036),(-.025,.043),(-.034,.041)],park)
add_patch('SHOT03_MapPark_B',[(.022,-.020),(.032,-.018),(.033,-.006),(.025,-.002),(.020,-.012)],park)
# Generic, understated bare hand with a forearm entering from left. All pieces are shot-local.
skin=bpy.data.materials.new('SHOT03_Neutral_Skin'); skin.diffuse_color=(0.30,0.20,0.14,1); skin.use_nodes=True
pbs=next(n for n in skin.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); pbs.inputs['Base Color'].default_value=(0.28,0.16,0.095,1); pbs.inputs['Roughness'].default_value=0.72
hand=bpy.data.objects.new('SHOT03_HAND_Control',None); scene.collection.objects.link(hand); hand.empty_display_type='PLAIN_AXES'; hand.empty_display_size=.02

def parent_local(obj,loc,rot=None,scale=None):
 obj.parent=hand; obj.matrix_parent_inverse=Matrix.Identity(4); obj.location=loc
 if rot is not None: obj.rotation_euler=rot
 if scale is not None: obj.scale=scale
 if hasattr(obj.data,'materials'): obj.data.materials.append(skin)
 return obj

def ellipsoid(name,loc,scale):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(skin); o.parent=hand; o.matrix_parent_inverse=Matrix.Identity(4); o.location=loc; o.scale=scale
 for p in o.data.polygons: p.use_smooth=True
 return o

def segment(name,a,b,r):
 va=Vector(a); vb=Vector(b); d=vb-va; mid=(va+vb)/2
 if d.length>2*r:
  bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=d.length,location=mid); o=bpy.context.object; o.name=name; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(skin); o.parent=hand; o.matrix_parent_inverse=Matrix.Identity(4); o.location=mid; o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
  for p in o.data.polygons: p.use_smooth=True
 ellipsoid(name+'_tipA',a,(r,r,r)); ellipsoid(name+'_tipB',b,(r,r,r))
# Soft forearm, palm and four rounded fingers around the phone edge.
segment('SHOT03_HAND_Forearm',(-.15,-.006,.041),(-.052,0,.041),.015)
ellipsoid('SHOT03_HAND_Palm',(-.028,0,.041),(.036,.044,.013))
for i,y in enumerate((.032,.011,-.011,-.032)):
 a=(-.004,y,.043); mid=(.019,y,.043); b=(.0435,y,.043)
 segment(f'SHOT03_HAND_Finger{i+1}_A',a,mid,.0065); segment(f'SHOT03_HAND_Finger{i+1}_B',mid,b,.0058)
# Thumb angles across the lower-left corner of the phone.
segment('SHOT03_HAND_Thumb_A',(.000,-.030,.043),(.017,-.046,.043),.007)
segment('SHOT03_HAND_Thumb_B',(.017,-.046,.043),(.042,-.053,.043),.006)
# Phone insertion into the already-adjusted generic clamp.
for f,zloc in ((397,.14),(412,.165),(436,.202),(618,.202)):
 phone.location=(0,.235,zloc); phone.keyframe_insert(data_path='location',frame=f)
for f,loc,rot in [
 (397,(-.112,.235,.083),(0,0,0)),
 (412,(-.101,.235,.108),(0,0,0)),
 (436,(-.105,.235,.148),(0,0,0)),
 (472,(-.105,.235,.148),(0,0,0)),
 (510,(-.160,.130,.290),(0,0,1.35)),
 (530,(-.360,.045,.180),(0,0,1.35)),
 (618,(-.360,.045,.180),(0,0,1.35)),
]:
 hand.location=loc; hand.rotation_euler=rot; hand.keyframe_insert(data_path='location',frame=f); hand.keyframe_insert(data_path='rotation_euler',frame=f)
# Over-the-shoulder medium view. A Track To target keeps the phone upright during the lateral truck.
camdata=bpy.data.cameras.new('CAMDATA_SHOT_03'); cam=bpy.data.objects.new('CAM_SHOT_03',camdata); scene.collection.objects.link(cam)
camdata.type='PERSP'; camdata.lens=35; camdata.dof.use_dof=False; camdata.sensor_fit='AUTO'
target=bpy.data.objects.new('CAM_TARGET_SHOT_03',None); scene.collection.objects.link(target); target.location=(0,.14,.20); target.empty_display_type='SPHERE'; target.empty_display_size=.008
track=cam.constraints.new('TRACK_TO'); track.target=target; track.track_axis='TRACK_NEGATIVE_Z'; track.up_axis='UP_Y'
cam.rotation_mode='QUATERNION'
for f,x in ((397,.08),(618,.02)):
 cam.location=(x,.29,-.35); cam.keyframe_insert(data_path='location',frame=f)
scene.camera=cam
# Keep the appearance grounded and consistent with black marketplace mounts.
for nm,col in {'LIGHT_Key':(.92,.95,1.0),'LIGHT_Fill':(.86,.90,1.0),'LIGHT_Rim':(.98,.99,1.0)}.items():
 l=bpy.data.objects.get(nm)
 if l and l.type=='LIGHT': l.data.color=col
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
full_dir=ROOT/'full_frames'; full_dir.mkdir(parents=True,exist_ok=True); scene.render.filepath=str(full_dir/'S03_')
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=32
scene.frame_set(397)
out=ROOT/'shot_03_full_60fps_1080_v009.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT03_SCENE',out,'ENGINE',scene.render.engine,'SIZE',scene.render.resolution_x,scene.render.resolution_y,'FPS',scene.render.fps,'FRAMES',scene.frame_start,scene.frame_end,'SAMPLES',scene.eevee.taa_render_samples if hasattr(scene,'eevee') else 'EEVEE')
# Internal quality stills only; no preview video is generated.
qa=ROOT/'qa_v009'; qa.mkdir(parents=True,exist_ok=True)
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=16
for f in (436,560):
 scene.frame_set(f); scene.render.filepath=str(qa/f'S03_QA_{f:04d}.png'); bpy.ops.render.render(write_still=True); print('QA_STILL',f,scene.render.filepath)

















