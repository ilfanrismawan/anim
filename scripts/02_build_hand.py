"""Task 02: independent procedural adult hand. Blender 5.2 compatible.
Run blender -b --python scripts/02_build_hand.py; add -- --final for 960px output.
Phone source and prepared blend are read-only inputs; scene integration is a copy.
"""
import bpy, math, json, hashlib, sys, importlib.util
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1];MFILE=BASE/'asset_manifest.json';manifest=json.loads(MFILE.read_text())
W=manifest['screen_dimensions']['width'];H=manifest['screen_dimensions']['height'];S=H/4
PHONE=BASE/'assets/01_existing_iphone_prepared.blend';SOURCE=Path(manifest['source']['path'])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes={str(p):sha(p) for p in [PHONE,SOURCE]}
FINAL='--final' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
hand=bpy.data.collections.new('HAND_Asset');scene.collection.children.link(hand)
def link(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 hand.objects.link(o);return o

def material(name,color,rough=.5,skin=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;p=next(n for n in n if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
 if skin:
  p.inputs['Subsurface Weight'].default_value=.075;p.inputs['Subsurface Radius'].default_value=(1.,.45,.23);p.inputs['Subsurface Scale'].default_value=.07*S
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=4.5/S;tex.inputs['Detail'].default_value=2
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(.34,.155,.092,1);ramp.color_ramp.elements[1].position=.84;ramp.color_ramp.elements[1].color=(.47,.245,.155,1)
  m.node_tree.links.new(tex.outputs['Fac'],ramp.inputs[0]);m.node_tree.links.new(ramp.outputs[0],p.inputs['Base Color'])
 return m
skinmat=material('HAND_Skin_WarmNeutral',(.42,.21,.13),.49,True)
nailmat=material('HAND_Nail_Natural',(.48,.285,.225),.33)
tipmat=material('HAND_Nail_FreeEdge',(.56,.405,.32),.39)
parts=[]
def mesh_object(name,vs,fs):
 me=bpy.data.meshes.new(name+'Mesh');me.from_pydata([tuple(Vector(v)*S) for v in vs],[],fs);me.update();o=bpy.data.objects.new(name,me);hand.objects.link(o);return o

def loft(name,sections,segments=32):
 # Sections contain center, transverse width radius and depth radius.
 vs=[];fs=[]
 for c,rx,rz in sections:
  for j in range(segments):
   a=2*math.pi*j/segments
   vs.append((c[0]+rx*math.cos(a),c[1],c[2]+rz*math.sin(a)))
 for i in range(len(sections)-1):
  for j in range(segments):a=i*segments+j;b=i*segments+(j+1)%segments;fs.append((a,b,b+segments,a+segments))
 fs.append(tuple(reversed(range(segments))));fs.append(tuple((len(sections)-1)*segments+j for j in range(segments)))
 o=mesh_object(name,vs,fs);parts.append(o);return o
palm_sections=[(-.55,.44,.19),(-.37,.49,.21),(-.1,.55,.235),(.25,.69,.27),(.65,.82,.275),(1.02,.86,.245),(1.3,.82,.22),(1.5,.72,.19),(1.65,.54,.14),(1.71,.25,.06),(1.73,.01,.005)]
loft('PalmVolume',[((0,y,0),rx,rz) for y,rx,rz in palm_sections],48)
# Profiles describe pad mass, subtle joints, and a rounded distal cap.
profile=[(0,.99),(.12,1),(.27,.88),(.40,.88),(.46,.94),(.52,.87),(.64,.80),(.72,.83),(.79,.78),(.88,.76),(.93,.69),(.97,.53),(.991,.27),(1,.015)]
fingers={
 'INDEX':{'x':-.57,'y':1.32,'length':2.13,'r':.201,'spread':-.055},
 'MIDDLE':{'x':-.12,'y':1.47,'length':2.31,'r':.207,'spread':.005},
 'RING':{'x':.325,'y':1.39,'length':2.13,'r':.191,'spread':.065},
 'LITTLE':{'x':.69,'y':1.2,'length':1.76,'r':.157,'spread':.15}}
def sample(d,t):
 a,b=profile[-2:]
 for aa,bb in zip(profile,profile[1:]):
  if aa[0]<=t<=bb[0]:a,b=aa,bb;break
 k=(t-a[0])/(b[0]-a[0]);r=d['r']*(a[1]*(1-k)+b[1]*k)
 return Vector((d['x']+d['spread']*t,d['y']+d['length']*t,.025-.055*t*t)),r,r*.87
for name,d in fingers.items():
 sections=[]
 for i in range(61):
  t=i/60;c,rx,rz=sample(d,t);sections.append((c,rx,rz))
 loft(name+'Volume',sections,32)
# Thumb: anatomically oblique basal mass and two tapering phalanges.
def ellipsoid(name,loc,scale):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=Vector(loc)*S);o=link(bpy.context.object);o.name=name;o.scale=Vector(scale)*S;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);parts.append(o);return o
thenar=ellipsoid('ThenarVolume',(-.48,.48,-.11),(.38,.56,.23));thenar.rotation_euler.z=-.34
thumbpath=[Vector((-.55,.35,-.03)),Vector((-1.02,.78,-.005)),Vector((-1.35,1.2,.015)),Vector((-1.52,1.67,.01))]
# Thumb rings perpendicular to its centerline in XY.
vs=[];fs=[]
for i in range(49):
 t=i/48;u=t*3;j=min(int(u),2);f=u-j;c=thumbpath[j].lerp(thumbpath[j+1],f);axis=(thumbpath[j+1]-thumbpath[j]).normalized();side=Vector((axis.y,-axis.x,0));r=.265*(1-.36*t)
 if t>.84:r*=math.sqrt(max(.0001,1-((t-.84)/.16)**2))
 for k in range(32):a=k*math.tau/32;vs.append(c+side*(math.cos(a)*r)+Vector((0,0,math.sin(a)*r*.88)))
for i in range(48):
 for j in range(32):a=i*32+j;b=i*32+(j+1)%32;fs.append((a,b,b+32,a+32))
fs.extend([tuple(reversed(range(32))),tuple(48*32+j for j in range(32))]);parts.append(mesh_object('ThumbVolume',vs,fs))
# Union once, then relax the common surface to remove intersecting primitives.
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();skin=bpy.context.object;skin.name='HAND_Skin'
rem=skin.modifiers.new('Organic continuous union','REMESH');rem.mode='VOXEL';rem.voxel_size=.019*S;rem.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=rem.name)
sm=skin.modifiers.new('Relax union surface','SMOOTH');sm.factor=.62;sm.iterations=8;bpy.ops.object.modifier_apply(modifier=sm.name)
dec=skin.modifiers.new('Animation surface density','DECIMATE');dec.ratio=.52;bpy.ops.object.modifier_apply(modifier=dec.name)
# Additional local relaxation at MCP webs avoids abrupt cylindrical root transitions.
vg=skin.vertex_groups.new(name='Temporary_MCP_Relax')
for v in skin.data.vertices:
 y=v.co.y/S;weight=max(0.,1-abs(y-1.47)/.46)
 if weight>0:vg.add([v.index],weight,'REPLACE')
sm=skin.modifiers.new('Soften MCP web transitions','SMOOTH');sm.factor=.65;sm.iterations=26;sm.vertex_group=vg.name;bpy.ops.object.modifier_apply(modifier=sm.name);skin.vertex_groups.remove(skin.vertex_groups['Temporary_MCP_Relax'])
for p in skin.data.polygons:p.use_smooth=True
skin.data.materials.append(skinmat)
# Subtle sculpted dorsal joint creases and extensor relief (no pore textures).
for v in skin.data.vertices:
 p=v.co/S
 for d in fingers.values():
  t=(p.y-d['y'])/d['length'];cx=d['x']+d['spread']*t
  if 0<t<.82 and abs(p.x-cx)<d['r']*.85 and p.z>.06:
   dorsal=min(1.,max(0.,(p.z-.06)/.07));band=sum(depth*math.exp(-((t-center)/width)**2) for center,width,depth in [(.425,.008,.004),(.449,.008,.005),(.713,.009,.004)])
   v.co.z-=band*dorsal*S
 if .3<p.y<1.4 and p.z>.12:
  t=(p.y-.3)/1.1;ridge=sum(math.exp(-((p.x-(d['x']*t))/ .055)**2) for d in fingers.values())
  v.co.z+=.008*S*ridge*math.sin(t*math.pi)*min(1.,(p.z-.12)/.08)
# Armature, independent of the phone.
ad=bpy.data.armatures.new('HAND_Skeleton');rig=bpy.data.objects.new('HAND_Rig',ad);hand.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);skin.select_set(False);bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None,deform=True):
 e=ad.edit_bones.new(name);e.head=Vector(a)*S;e.tail=Vector(b)*S;e.use_deform=deform
 if parent:e.parent=ad.edit_bones[parent]
 return e
bone('HAND_Root',(0,-.65,0),(0,-.25,0),deform=False)
bone('HAND_Wrist',(0,-.42,0),(0,1.12,0),'HAND_Root')
segments={};names={}
for name,d in fingers.items():
 ts=[0,.45,.73,1.];pts=[sample(d,t)[0] for t in ts];ns=[name+'_Base',name+'_Middle',name+'_Tip'];names[name]=ns
 for i,n in enumerate(ns):bone(n,pts[i],pts[i+1],'HAND_Wrist' if i==0 else ns[i-1]);segments[n]=(pts[i]*S,pts[i+1]*S)
 if name=='INDEX':
  bone('INDEX_IK_Target',pts[-1],pts[-1]+Vector((0,.3,0)),'HAND_Root',False)
  pole=pts[1]+Vector((0,0,-1.1));bone('INDEX_IK_Pole',pole,pole+Vector((0,.25,0)),'HAND_Root',False)
thumbns=['THUMB_Base','THUMB_Middle','THUMB_Tip'];names['THUMB']=thumbns
for i,n in enumerate(thumbns):bone(n,thumbpath[i],thumbpath[i+1],'HAND_Wrist' if i==0 else thumbns[i-1]);segments[n]=(thumbpath[i]*S,thumbpath[i+1]*S)
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True;ad.display_type='BBONE'
rig['Index_IK_FK']=0.;rig.id_properties_ui('Index_IK_FK').update(min=0.,max=1.,description='0 FK, 1 IK; IK target and pole remain independent of phone')
ik=rig.pose.bones['INDEX_Tip'].constraints.new('IK');ik.name='Index optional IK';ik.target=rig;ik.subtarget='INDEX_IK_Target';ik.pole_target=rig;ik.pole_subtarget='INDEX_IK_Pole';ik.chain_count=3;ik.use_stretch=False;ik.influence=0.
fcu=ik.driver_add('influence');dr=fcu.driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='mix';v.targets[0].id=rig;v.targets[0].data_path='["Index_IK_FK"]';dr.expression='mix'
for pb in rig.pose.bones:
 pb.rotation_mode='XYZ'
 if pb.bone.use_deform:pb.bone.bbone_segments=3
# Smooth distance weights. Finger membership excludes neighboring chains across gaps.
def segdist(p,a,b):
 d=b-a;t=max(0.,min(1.,(p-a).dot(d)/d.length_squared));return (p-(a+t*d)).length
vgs={n:skin.vertex_groups.new(name=n) for n in ['HAND_Wrist']+list(segments)}
for v in skin.data.vertices:
 p=v.co;finger=min(names,key=lambda f:min(segdist(p,*segments[n]) for n in names[f]));ns=names[finger]
 a=segments[ns[0]][0];axis=(segments[ns[0]][1]-a).normalized();along=(p-a).dot(axis)/S
 # Palm transitions gradually into each proximal phalanx.
 mix=max(0.,min(1.,(along+.14)/.49));mix=mix*mix*(3-2*mix)
 if finger=='THUMB':mix=max(0.,min(1.,(along+.06)/.55));mix=mix*mix*(3-2*mix)
 ds=[segdist(p,*segments[n]) for n in ns];sigma=.14*S;ww=[math.exp(-(d-min(ds))**2/(2*sigma*sigma)) for d in ds];total=sum(ww)
 if mix<1:vgs['HAND_Wrist'].add([v.index],1-mix,'REPLACE')
 for n,weight in zip(ns,ww):
  if mix*weight/total>1e-5:vgs[n].add([v.index],mix*weight/total,'REPLACE')
skin.parent=rig;arm=skin.modifiers.new('Hand deformation','ARMATURE');arm.object=rig;arm.use_deform_preserve_volume=True
# Compression affects only the palmar distal pad; relaxed geometry is retained as Basis.
skin.shape_key_add(name='Basis');key=skin.shape_key_add(name='Index_TipCompression');key.slider_min=0.;key.slider_max=1.
d=fingers['INDEX'];ids=[]
for v in skin.data.vertices:
 p=v.co/S;t=(p.y-d['y'])/d['length'];cx=d['x']+d['spread']*t
 if .80<t<1.025 and abs(p.x-cx)<.23:
  ids.append(v.index)
  if p.z<-.04:
   f=math.exp(-((t-.90)/.095)**4)*min(1.,max(0.,(-p.z-.04)/.085))
   key.data[v.index].co.z+=.035*S*f
skin['index_distal_vertex_ids']=ids;rig['skin_object']=skin.name
# Nails are curved, thin closed shells following the dorsal finger surface.
def make_nail(name,d,bone_name):
 vs=[];fs=[];nr=10;nt=48;tc=.873;half=.082
 def point(u,v):
  t=tc+v*half;c,rx,rz=sample(d,t);dx=u*rx*.72;z=c.z+rz*math.sqrt(max(0,1-(dx/rx)**2))+.007
  return (c.x+dx,c.y,z)
 vs.append(point(0,0))
 for i in range(1,nr+1):
  r=i/nr
  for j in range(nt):
   a=j*math.tau/nt;u=math.copysign(abs(math.cos(a))**.72,math.cos(a))*r;v=math.copysign(abs(math.sin(a))**.72,math.sin(a))*r;vs.append(point(u,v))
 for j in range(nt):fs.append((0,1+j,1+(j+1)%nt))
 for i in range(nr-1):
  for j in range(nt):a=1+i*nt+j;b=1+i*nt+(j+1)%nt;fs.append((a,a+nt,b+nt,b))
 o=mesh_object(name,vs,fs);o.data.materials.append(nailmat);o.data.materials.append(tipmat)
 for p in o.data.polygons:
  p.use_smooth=True
  if p.center.y > (d['y']+d['length']*.94)*S:p.material_index=1
 sol=o.modifiers.new('Natural nail thickness','SOLIDIFY');sol.thickness=.009*S
 vg=o.vertex_groups.new(name=bone_name);vg.add(list(range(len(vs))),1,'REPLACE');a=o.modifiers.new('Follow distal phalanx','ARMATURE');a.object=rig;o.parent=rig
 return o
nails=[make_nail('NAIL_'+name,d,names[name][-1]) for name,d in fingers.items()]
# Thumbnail uses the same surface model remapped onto the oblique distal segment.
td={'x':0,'y':0,'length':1.7,'r':.21,'spread':0};thumb=make_nail('NAIL_THUMB',td,'THUMB_Tip')
a=thumbpath[2]*S;b=thumbpath[3]*S;axis=(b-a).normalized();side=Vector((axis.y,-axis.x,0));mid=a.lerp(b,.56)
for v in thumb.data.vertices:
 q=v.co/S;dy=q.y-td['length']*.873;v.co=mid+side*q.x*S+axis*dy*S+Vector((0,0,(q.z+.04)*S))
nails.append(thumb)
contact=bpy.data.objects.new('FINGER_TouchPoint',None);hand.objects.link(contact);contact.empty_display_type='SPHERE';contact.empty_display_size=.045*S;contact.parent=skin;contact.parent_type='VERTEX';contact.parent_vertices=(min(ids,key=lambda i:skin.data.vertices[i].co.z),0,0);contact.matrix_basis=Matrix.Identity(4)
contact['definition']='Evaluated palmar index pad surface vertex; refreshed by align_hand_contact after pose/compression.'
# Preview scene and non-asset studio collection.
studio=bpy.data.collections.new('HAND_PreviewStudio');scene.collection.children.link(studio)
def aim(o,target):
 back=(o.location-Vector(target)).normalized();right=Vector((0,1,0)).cross(back).normalized();up=back.cross(right);o.rotation_euler=Matrix((right,up,back)).transposed().to_euler()
def cam(name,pos,target,scale):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=Vector(pos)*S;aim(o,Vector(target)*S);d.type='ORTHO';d.ortho_scale=scale*S;d.clip_start=.001*S;d.clip_end=100*S;return o
cameras=[cam('HAND_Camera_Full',(3,4,8),(-.18,1.6,0),5.3),cam('HAND_Camera_Tip',(-1,3.65,3.5),(-.66,3.05,0),1.25),cam('HAND_Camera_Side',(-6,3,1),(-.5,2.2,0),3.7),cam('HAND_Camera_Bent',(3,4,7),(-.15,1.5,0),5.1)]
for name,pos,power,size in [('Key',(-3,4,6),700,4),('Fill',(4,1,4),400,4),('Rim',(0,4,-3),550,3)]:
 d=bpy.data.lights.new('HAND_'+name,'AREA');o=bpy.data.objects.new(d.name,d);studio.objects.link(o);o.location=Vector(pos)*S;aim(o,Vector((0,1.5,0))*S);d.energy=power*S*S;d.shape='DISK';d.size=size*S
world=bpy.data.worlds.new('HAND_StudioWorld');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.055,.07,.09,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.5;scene.world=world
try:scene.render.engine='INVALID_ENGINE_PROBE'
except TypeError as e:
 import re
 scene.render.engine=next(x for x in re.findall(r"'([^']+)'",str(e)) if 'EEVEE' in x)
scene.render.resolution_x=768 if FINAL else 384;scene.render.resolution_y=960 if FINAL else 480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
OUT=BASE/'previews';OUT.mkdir(exist_ok=True)
proof=OUT if FINAL else BASE/'_build/hand_proofs';proof.mkdir(parents=True,exist_ok=True)
def render(cam,name):scene.camera=cam;scene.render.filepath=str(proof/(name+'.png'));bpy.ops.render.render(write_still=True)
def clear_pose():
 for pb in rig.pose.bones:pb.rotation_euler=(0,0,0)
 bpy.context.view_layer.update()
def bend(name,angles):
 for n,a in zip(names[name],angles):rig.pose.bones[n].rotation_euler.x=math.radians(a)
 bpy.context.view_layer.update()
# Basic mesh and weight validity; no texture dependencies in standalone asset.
import bmesh
bm=bmesh.new();bm.from_mesh(skin.data);nonmanifold=sum(not e.is_manifold for e in bm.edges);bm.free();assert nonmanifold==0
assert all(v.groups and abs(sum(g.weight for g in v.groups)-1)<1e-3 for v in skin.data.vertices)
for name,angles in [('INDEX',(12,35,22)),('MIDDLE',(8,20,14)),('RING',(10,25,18)),('LITTLE',(12,30,20))]:bend(name,angles)
# Positive X bone rotation maps +Y to +Z in this bone roll convention; verify in renders.
clear_pose();render(cameras[0],'02_full_hand');render(cameras[1],'02_fingertip');render(cameras[2],'02_side_view')
bend('INDEX',(-12,-42,-26));bend('MIDDLE',(-6,-16,-8));bend('RING',(-8,-20,-12));bend('LITTLE',(-10,-22,-14));render(cameras[3],'02_bent_pose');clear_pose()
# Save standalone before adding phone references, in relaxed pose.
scene.camera=cameras[0]
rig['control_notes']='FK: rotate named phalanges about local X. Optional index IK: Index_IK_FK=1; move target and pole. Compression shape on HAND_Skin.'
readme=bpy.data.texts.new('HAND_Readme');readme.write('Independent adult hand. +Y fingers, +Z dorsal, -Z palmar. FK defaults; optional INDEX IK. Script 02_hand_contact.py aligns evaluated tip and rejects penetration. Compression range 0..1. Unit scale is inherited from source manifest; not physical meters. Phone is absent from this file. No animation keyframes created.')
code=bpy.data.texts.new('02_hand_contact.py');code.write((BASE/'scripts/02_hand_contact.py').read_text())
if FINAL:bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'assets/02_human_hand.blend'))
# Integration preview: append only original phone collection + prepared screen Empty.
with bpy.data.libraries.load(str(PHONE),link=False) as (src,dst):dst.collections=['iPhone 14 Max','TOUCHSCREEN_Reference']
for c in dst.collections:
 if c:scene.collection.children.link(c)
# Pose non-index fingers into a natural curl, while the index reaches down.
bend('MIDDLE',(-28,-85,-65));bend('RING',(-32,-90,-65));bend('LITTLE',(-38,-95,-65))
rig.rotation_euler.x=math.radians(-45);rig.rotation_euler.z=math.radians(-12);bpy.context.view_layer.update()
spec=importlib.util.spec_from_file_location('hand_contact',BASE/'scripts/02_hand_contact.py');hc=importlib.util.module_from_spec(spec);spec.loader.exec_module(hc)
alignment=hc.align_hand_contact(rig,clearance=.025*S,manifest_path=MFILE)
integrationcam=cam('HAND_Camera_Alignment',(-5,1.5,7),(0,-1.1,.3),7.0);render(integrationcam,'02_phone_alignment')
if FINAL:
 bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'assets/02_hand_phone_alignment.blend'))
 # Probe center + arbitrary XY, shape and retract, then return integration pose.
 tests=[]
 for xy,compress in [((0,0),0),((W*.22,H*.15),.5),((-W*.2,-H*.15),1)]:tests.append(hc.align_hand_contact(rig,xy=xy,clearance=.02*S,compression=compress,manifest_path=MFILE))
 before=rig.matrix_world.translation.copy();hc.retract_hand(.1*S,rig,MFILE);assert (rig.matrix_world.translation-before).length>.099*S
 # Index deformation statistics at strongly bent FK pose.
 rig.rotation_euler=(0,0,0);rig.location=(0,0,0);clear_pose();bend('INDEX',(-12,-42,-26));skin.data.shape_keys.key_blocks['Index_TipCompression'].value=0.;bpy.context.view_layer.update()
 ev=skin.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();displacement=max((v.co-skin.data.vertices[v.index].co).length for v in me.vertices);ev.to_mesh_clear();assert displacement>.2*S
 points=[v.co for v in skin.data.vertices];dims=[max(v[i] for v in points)-min(v[i] for v in points) for i in range(3)]
 assert all(sha(Path(p))==v for p,v in hashes.items())
 manifest['hand']={'collection':hand.name,'rig_object':rig.name,'skin_object':skin.name,'fingertip_contact_object':contact.name,'hand_dimensions_rest':dims,'units':'preserved source Blender units','finger_controls':names,'root_controls':['HAND_Root','HAND_Wrist'],'ik_controls':['INDEX_IK_Target','INDEX_IK_Pole'],'ik_fk_property':'HAND_Rig["Index_IK_FK"]','shape_key':{'name':'Index_TipCompression','range':[0,1],'maximum_pad_displacement':.035*S},'contact_alignment':{'script':'scripts/02_hand_contact.py','function':'align_hand_contact','frame':'SCREEN_Center world transform or manifest attachment_points','xy_units':'screen local Blender units','outward_axis':'+Z','default_clearance':.02,'negative_clearance':'rejected','method':'evaluated distal skin support vertex, translate rig, validate entire hand footprint','permanent_phone_constraints':False},'geometry':{'vertices':len(skin.data.vertices),'faces':len(skin.data.polygons),'skin_components':'continuous voxel-unioned closed skin','nails':[o.name for o in nails]},'validation':{'nonmanifold_skin_edges':nonmanifold,'normalized_vertex_weights':True,'fk_bent_max_vertex_displacement':displacement,'contact_tests':tests,'retraction_test_passed':True,'phone_files_sha256_unchanged':hashes,'no_missing_textures':True,'preview_engine':scene.render.engine},'files':['assets/02_human_hand.blend','assets/02_hand_phone_alignment.blend','scripts/02_build_hand.py','scripts/02_hand_contact.py']}
 MFILE.write_text(json.dumps(manifest,indent=2))
print('TASK02_BUILD_COMPLETE',len(skin.data.vertices),len(skin.data.polygons),alignment)



