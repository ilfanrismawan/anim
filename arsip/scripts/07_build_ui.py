"""Task07 original UI. Uses extracted display outline and unchanged Task06 controller.
blender -b --python scripts/07_build_ui.py [-- --final] [--reuse-previews]
"""
import bpy,json,math,hashlib,importlib.util,sys
from pathlib import Path
from mathutils import Vector,Matrix
import numpy as np
BASE=Path(__file__).resolve().parents[1];FINAL='--final' in sys.argv;MFILE=BASE/'asset_manifest.json';manifest=json.loads(MFILE.read_text());source=BASE/manifest['touch_controller']['file'];deps=[BASE/manifest[k]['file'] for k in ['touchscreen_layers','capacitive_electrodes','electric_field_fx','touch_controller']]+[BASE/'assets/02_human_hand.blend',BASE/'assets/01_existing_iphone_prepared.blend',Path(manifest['source']['path'])]+list((BASE/'scripts').glob('0[1-6]*.py'));hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in deps if p.is_file()};bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene

def load(name):
 s=importlib.util.spec_from_file_location('build_'+name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
validator=load('06_validate_controller');meshhash=validator.meshhash;graphhash=validator.graphhash;armhash=validator.armhash
source_meshes={o.name:meshhash(o) for o in bpy.data.objects if o.type=='MESH'};source_graphs={m.name:graphhash(m) for m in bpy.data.materials};source_arms={o.name:armhash(o) for o in bpy.data.objects if o.type=='ARMATURE'};source_parents={o.name:o.parent.name if o.parent else None for o in bpy.data.objects};source_matrices={o.name:[list(r) for r in o.matrix_basis] for o in bpy.data.objects if o.type in ['MESH','ARMATURE']}
controller_source_cfg=json.loads(bpy.data.objects['TOUCH_ControllerRoot']['controller_spec']);source_dynamic_vertices={n:[list(v.co) for v in bpy.data.objects[n].data.vertices] for n in [controller_source_cfg['matrix_object'],controller_source_cfg['hud_panel']]}
pc=controller_source_cfg;presentation_names=pc['hud_objects']+[pc[k] for k in ['position_marker','matrix_marker','stage_text','selection_text','coordinate_text','event_text','matrix_caption','debug_text']]+[v['value'] for v in pc['bars'].values()];source_presentation={}
for n in presentation_names:
 o=bpy.data.objects[n];d={'parent':o.parent.name if o.parent else None,'matrix_basis':[list(row) for row in o.matrix_basis]}
 if o.type=='FONT':d.update(body=o.data.body,size=o.data.size)
 source_presentation[n]=d
def restore_controller_generated_meshes():
 for n,basis in source_matrices.items():bpy.data.objects[n].matrix_basis=Matrix(basis)
 for n,b in source_presentation.items():
  o=bpy.data.objects[n];o.parent=bpy.data.objects.get(b['parent']);o.matrix_basis=Matrix(b['matrix_basis'])
  if o.type=='FONT':o.data.body=b['body'];o.data.size=b['size']
 for n,coords in source_dynamic_vertices.items():
  for v,co in zip(bpy.data.objects[n].data.vertices,coords):v.co=co
  bpy.data.objects[n].data.update()
reference=bpy.data.objects['SCREEN_Center'];body=bpy.data.objects[manifest['screen_geometry']['object']];face=body.data.polygons[manifest['screen_geometry']['polygon_index']];outline=[reference.matrix_world.inverted()@body.matrix_world@body.data.vertices[i].co for i in face.vertices];residual=max(abs(v.z) for v in outline);outline=[[v.x,v.y] for v in outline];w=max(v[0] for v in outline)-min(v[0] for v in outline);h=max(v[1] for v in outline)-min(v[1] for v in outline);surface=w*.0003
asset=bpy.data.collections.new('ASSET_TouchResponseUI');scene.collection.children.link(asset);cols={}
for name in ['DisplaySurface','HomeScreen','AppIcons','InteractionFeedback','AppScreens','Transitions','Controls','Debug']:
 c=bpy.data.collections.new('UI_'+name);asset.children.link(c);cols[name]=c
studio=bpy.data.collections.new('PREVIEW_07');scene.collection.children.link(studio)
def empty(name,parent,col):
 o=bpy.data.objects.new(name,None);col.objects.link(o);o.parent=parent;o.empty_display_size=w*.03;return o
root=empty('UI_AssemblyRoot',reference,cols['Controls']);root.location.z=surface;root['touch_response_ui_asset']=True;ctrl=empty('UI_MasterControl',root,cols['Controls']);root['event_track']='[]';root['command_track']='[]'
props={'ui_visibility':1.,'touch_feedback':1.,'selected_icon':-1,'touch_x':.5,'touch_y':.5,'press_progress':0.,'open_progress':0.,'close_progress':0.,'show_debug':False,'interaction_mode':'FROM_CONTROLLER','tap_movement_threshold':w*.095,'tap_duration_threshold':45.,'press_animation_duration':5.,'release_animation_duration':6.,'open_animation_duration':30.,'close_animation_duration':14.,'show_annotations':True}
for k,v in props.items():
 ctrl[k]=v
 if type(v)==float:ctrl.id_properties_ui(k).update(min=0,max=(1 if k in ['ui_visibility','touch_feedback','touch_x','touch_y','press_progress','open_progress','close_progress'] else 180),description='Educational animation setting; not an iOS timing specification')
# Packed alpha mask is rasterized from the exact existing non-convex display polygon.
W,H=1024,2048;mask=np.zeros((H,W,4),dtype=np.float32);mask[:,:,3]=1
for row in range(H):
 y=((row+.5)/H-.5)*h;xs=[]
 for a,b in zip(outline,outline[1:]+outline[:1]):
  if (a[1]>y)!=(b[1]>y):xs.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
 xs.sort()
 for lo,hi in zip(xs[::2],xs[1::2]):
  l=max(0,math.ceil((lo/w+.5)*W-.5));r=min(W,math.ceil((hi/w+.5)*W-.5));mask[row,l:r,:3]=1
maskimage=bpy.data.images.new('UI_ActualDisplayFootprintMask',W,H,alpha=True);maskimage.pixels.foreach_set(mask.ravel());maskimage.pack();maskimage.colorspace_settings.name='Non-Color'
clip=bpy.data.node_groups.new('UI_ExactDisplayClip','ShaderNodeTree');clip.interface.new_socket(name='Mask',in_out='OUTPUT',socket_type='NodeSocketFloat');ns=clip.nodes;tc=ns.new('ShaderNodeTexCoord');tc.object=root;mul=ns.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(1/w,1/h,0);add=ns.new('ShaderNodeVectorMath');add.operation='ADD';add.inputs[1].default_value=(.5,.5,0);im=ns.new('ShaderNodeTexImage');im.image=maskimage;im.extension='CLIP';im.interpolation='Closest';out=ns.new('NodeGroupOutput');clip.links.new(tc.outputs['Object'],mul.inputs[0]);clip.links.new(mul.outputs[0],add.inputs[0]);clip.links.new(add.outputs[0],im.inputs[0]);clip.links.new(im.outputs['Color'],out.inputs[0])

def material(name,color,gradient=False):
 m=bpy.data.materials.new('MAT_UI_'+name);m.use_nodes=True;m.surface_render_method='BLENDED';n=m.node_tree.nodes;n.clear();out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*color,1);em.inputs['Strength'].default_value=.85;trans=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');group=n.new('ShaderNodeGroup');group.node_tree=clip;oi=n.new('ShaderNodeObjectInfo');alpha=n.new('ShaderNodeMath');alpha.operation='MULTIPLY';m.node_tree.links.new(group.outputs[0],alpha.inputs[0]);m.node_tree.links.new(oi.outputs['Alpha'],alpha.inputs[1]);m.node_tree.links.new(alpha.outputs[0],mix.inputs[0]);m.node_tree.links.new(trans.outputs[0],mix.inputs[1]);m.node_tree.links.new(em.outputs[0],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],out.inputs[0])
 if gradient:
  tc=n.new('ShaderNodeTexCoord');tc.object=root;sep=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=-h/2;r.inputs['From Max'].default_value=h/2;ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.018,.033,.055,1);ramp.color_ramp.elements[1].color=(.10,.115,.20,1);e=ramp.color_ramp.elements.new(.48);e.color=(.035,.075,.095,1);m.node_tree.links.new(tc.outputs['Object'],sep.inputs[0]);m.node_tree.links.new(sep.outputs['Y'],r.inputs[0]);m.node_tree.links.new(r.outputs[0],ramp.inputs[0]);m.node_tree.links.new(ramp.outputs[0],em.inputs[0])
 return m
white=material('WarmWhite',(.83,.88,.91));muted=material('Muted',(.39,.50,.56));dark=material('Ink',(.028,.043,.063));paper=material('Paper',(.80,.82,.79));card=material('Card',(.065,.10,.13));wallmat=material('Wallpaper',(.04,.06,.1),True);accent=material('Mint',(.38,.69,.60))
def mesh(name,pts,parent,col,mat,z=0):
 me=bpy.data.meshes.new(name);me.from_pydata([(x,y,z) for x,y in pts],[],[list(range(len(pts)))]);me.materials.append(mat);o=bpy.data.objects.new(name,me);col.objects.link(o);o.parent=parent;o.color=(1,1,1,1);return o

def rr(name,cx,cy,ww,hh,r,parent,col,mat,z):
 pts=[]
 for x,y,a in [(cx+ww/2-r,cy+hh/2-r,0),(cx-ww/2+r,cy+hh/2-r,90),(cx-ww/2+r,cy-hh/2+r,180),(cx+ww/2-r,cy-hh/2+r,270)]:
  for k in range(9):t=math.radians(a+k*90/8);pts.append((x+r*math.cos(t),y+r*math.sin(t)))
 return mesh(name,pts,parent,col,mat,z)
def text(name,body,x,y,size,parent,col,mat=white,z=.001,align='LEFT'):
 d=bpy.data.curves.new(name,'FONT');d.body=body;d.size=size;d.align_x=align;d.space_character=1.05;d.materials.append(mat);o=bpy.data.objects.new(name,d);col.objects.link(o);o.parent=parent;o.location=(x,y,z);o.color=(1,1,1,1);return o
def line(name,pts,parent,col,mat,z=.001,radius=.008,cyclic=False):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=radius;d.bevel_resolution=3;s=d.splines.new('POLY');s.points.add(len(pts)-1)
 for p,(x,y) in zip(s.points,pts):p.co=(x,y,0,1)
 s.use_cyclic_u=cyclic;d.materials.append(mat);o=bpy.data.objects.new(name,d);col.objects.link(o);o.parent=parent;o.location.z=z;o.scale.z=.01;o.color=(1,1,1,1);return o
def circle(name,x,y,r,parent,col,mat,z=.001,stroke=False):
 pts=[(x+r*math.cos(k*math.tau/48),y+r*math.sin(k*math.tau/48)) for k in range(48)]
 return line(name,pts,parent,col,mat,z,w*.003,True) if stroke else mesh(name,pts,parent,col,mat,z)
def glyph(idx,parent,col,s):
 # Original minimal line/shape symbols, designed procedurally for this project.
 z=w*.0009;R=s*.27;lw=s*.035;pre=f'{parent.name}_Art';L=lambda pts,suffix='':line(pre+suffix,[(x*R,y*R) for x,y in pts],parent,col,white,z,lw)
 C=lambda x,y,r:circle(pre+str(x)+str(y),x*R,y*R,r*R,parent,col,white,z,True)
 if idx==0:
  L([(-1,-.75),(-1,.75),(1,.75),(1,-.75),(-1,-.75)]);L([(-.85,-.55),(-.2,.2),(.2,-.25),(.5,.05),(.9,-.5)]);C(.4,.35,.15)
 elif idx==1:
  L([(-1,-.65),(-1,.5),(-.55,.5),(-.35,.85),(.35,.85),(.55,.5),(1,.5),(1,-.65),(-1,-.65)]);C(0,-.05,.38)
 elif idx==2:L([(-.4,-.6),(-.4,.75),(.7,1),(.7,-.35)]);C(-.65,-.6,.25);C(.45,-.35,.25)
 elif idx==3:
  L([(-.8,-1),(-.8,1),(.8,1),(.8,-1),(-.8,-1)])
  for y in [.5,0,-.5]:L([(-.4,y),(.45,y)])
 elif idx==4:
  C(-.35,.35,.5);L([(-.75,-.5),(-.5,-.15),(.1,-.15),(.3,.15),(.7,.15),(1,-.5),(-.75,-.5)])
 elif idx==5:C(0,0,1);L([(0,.65),(0,0),(.5,-.25)])
 elif idx==6:L([(-1,-.7),(-1,.8),(-.2,.8),(.05,.5),(1,.5),(1,-.7),(-1,-.7)])
 elif idx==7:L([(-1,-.8),(-1,.7),(-.3,.95),(.3,.55),(1,.8),(1,-.7),(.3,-.95),(-.3,-.55),(-1,-.8)]);L([(-.3,-.55),(-.3,.95)]);L([(.3,-.95),(.3,.55)])
 elif idx==8:L([(-1,-.5),(-1,.7),(1,.7),(1,-.5),(-.3,-.5),(-.8,-.95),(-.7,-.5),(-1,-.5)]);L([(-.5,.15),(.5,.15)])
 elif idx==9:
  C(0,0,.4)
  for angle in range(0,360,45):a=math.radians(angle);L([(.65*math.cos(a),.65*math.sin(a)),(math.cos(a),math.sin(a))])
 elif idx==10:C(0,0,1);L([(-1,0),(1,0)]);L([(0,-1),(-.45,-.4),(-.45,.4),(0,1),(.45,.4),(.45,-.4),(0,-1)])
 else:
  L([(-.8,-1),(-.8,1),(.8,1),(.8,-1),(-.8,-1)]);L([(-.45,.5),(.45,.5)])
  for x in [-.35,.35]:
   for y in [-.1,-.55]:C(x,y,.08)
wall=mesh('UI_DisplayPresentation',outline,root,cols['DisplaySurface'],wallmat);home=empty('UI_HomeRoot',root,cols['HomeScreen']);home.location.z=w*.00012
text('UI_Brand','luma',-.40*w,.395*h,.065*w,home,cols['HomeScreen']);text('UI_StatusTime','09:41',-.43*w,.452*h,.033*w,home,cols['HomeScreen']);text('UI_StatusNetwork','|||   92%',.39*w,.452*h,.027*w,home,cols['HomeScreen'],align='RIGHT')
text('UI_Greeting','Make room',-.40*w,.31*h,.095*w,home,cols['HomeScreen']);text('UI_Intro','for the little things.',-.40*w,.265*h,.046*w,home,cols['HomeScreen'],muted)
rr('UI_SearchPill',0,-.412*h,.83*w,.12*w,.06*w,home,cols['HomeScreen'],card,.0004);text('UI_SearchText','Find something good',0,-.425*h,.034*w,home,cols['HomeScreen'],muted,.001,'CENTER');rr('UI_HomeIndicator',0,-.478*h,.23*w,.018*w,.009*w,home,cols['HomeScreen'],white,.0007)
names=['Gallery','Camera','Music','Notes','Weather','Clock','Files','Maps','Messages','Settings','Browser','Calculator'];colors=[(.38,.58,.53),(.32,.44,.57),(.61,.36,.42),(.66,.55,.34),(.38,.58,.68),(.44,.43,.62),(.33,.52,.59),(.50,.60,.41),(.40,.61,.54),(.48,.52,.57),(.39,.48,.65),(.62,.46,.35)];icons=[]
for i,name in enumerate(names):
 x=(i%3-1)*w*.30;y=(.16-(i//3)*.145)*h;size=w*.20;o=empty(f'UI_Icon_{i:02d}',home,cols['AppIcons']);o.location=(x,y,w*.0002);o['icon_id']=i;o['app_name']=name;o['pressed']=False;o['hit_region']=json.dumps({'center':[x,y],'size':[w*.22,w*.22],'radius':w*.052});mat=material('Icon'+name,colors[i]);rr(o.name+'_Tile',0,0,size,size,size*.25,o,cols['AppIcons'],mat,0);glyph(i,o,cols['AppIcons'],size);text(o.name+'_Label',name,0,-size*.75,w*.032,o,cols['AppIcons'],white,.001,'CENTER');icons.append({'id':i,'name':name,'object':o.name,'position':[x,y],'normalized':[x/w+.5,y/h+.5],'visual_size':size,'hit_size':[w*.22,w*.22],'hit_radius':w*.052,'material':mat.name})
appRoot=empty('UI_AppTransitionRoot',root,cols['Transitions']);appz=w*.0020;appRoot.location.z=appz
for icon in icons:
 i=icon['id'];name=icon['name'];ar=empty(f'UI_App_{i:02d}_Root',appRoot,cols['AppScreens']);rr(f'UI_App_{i:02d}_Background',0,0,w,h,w*.14,ar,cols['AppScreens'],paper,0)
 text(f'UI_App_{i:02d}_Brand','LUMA / '+name.upper(),-.40*w,.405*h,.030*w,ar,cols['AppScreens'],dark,.0008)
 text(f'UI_App_{i:02d}_Header','Little moments' if i==0 else name,-.40*w,.325*h,.085*w,ar,cols['AppScreens'],dark,.001)
 text(f'UI_App_{i:02d}_Subtitle','Your collection / 06 memories' if i==0 else 'A little space to make it yours.',-.40*w,.28*h,.034*w,ar,cols['AppScreens'],muted,.001)
 rr(f'UI_App_{i:02d}_Tab',-.27*w,.215*h,.27*w,.095*w,.047*w,ar,cols['AppScreens'],dark,.001);text(f'UI_App_{i:02d}_TabText','All photos' if i==0 else 'Overview',-.27*w,.205*h,.029*w,ar,cols['AppScreens'],white,.002,'CENTER');text(f'UI_App_{i:02d}_TabOther','Collections' if i==0 else 'Saved',.03*w,.205*h,.030*w,ar,cols['AppScreens'],dark,.002)
 if i==0:
  for k in range(6):
   x=(-.205 if k%2==0 else .205)*w;y=(.10-(k//2)*.19)*h;ww=.37*w;hh=.16*h;pm=material('GallerySky'+str(k),[(.46,.60,.61),(.64,.52,.43),(.42,.51,.64),(.55,.58,.45),(.64,.47,.51),(.47,.60,.56)][k]);rr('UI_GalleryPhoto_'+str(k),x,y,ww,hh,.025*w,ar,cols['AppScreens'],pm,.0015)
   # Contained abstract landscape silhouettes: original procedural placeholder artwork.
   circle('UI_GallerySun_'+str(k),x+ww*.23,y+hh*.20,ww*.10,ar,cols['AppScreens'],paper,.0018)
   terrain=material('GalleryTerrain'+str(k),[(.20,.34,.34),(.37,.30,.27),(.22,.29,.40),(.29,.35,.24),(.40,.26,.30),(.23,.37,.31)][k]);mesh('UI_GalleryLandscape_'+str(k),[(x-ww*.44,y-hh*.40),(x-ww*.44,y-hh*.04),(x-ww*.15,y+hh*.19),(x+ww*.14,y-hh*.13),(x+ww*.44,y+hh*.04),(x+ww*.44,y-hh*.40)],ar,cols['AppScreens'],terrain,.002)
 else:
  rr(f'UI_App_{i:02d}_HeroCard',0,.03*h,.80*w,.25*h,.045*w,ar,cols['AppScreens'],card,.0015);g=empty(f'UI_App_{i:02d}_Glyph',ar,cols['AppScreens']);g.location=(0,.035*h,.002);glyph(i,g,cols['AppScreens'],.36*w);text(f'UI_App_{i:02d}_CardTitle','A fresh perspective',0,-.19*h,.050*w,ar,cols['AppScreens'],dark,.002,'CENTER');text(f'UI_App_{i:02d}_Body','Thoughtfully simple. Entirely yours.',0,-.23*h,.032*w,ar,cols['AppScreens'],muted,.002,'CENTER')
 line(f'UI_App_{i:02d}_NavRule',[(-.4*w,-.385*h),(.4*w,-.385*h)],ar,cols['AppScreens'],muted,.002,w*.001)
 text(f'UI_App_{i:02d}_Nav','Library       Albums       Explore' if i==0 else 'Today       Saved       Profile',0,-.425*h,.033*w,ar,cols['AppScreens'],dark,.002,'CENTER');rr(f'UI_App_{i:02d}_HomeBar',0,-.478*h,.23*w,.018*w,.009*w,ar,cols['AppScreens'],dark,.002)
 icon['app_root']=ar.name;icon['app_objects']=[o.name for o in ar.children_recursive if o.type in ['MESH','FONT','CURVE']]
ripple=circle('UI_TouchRipple',0,0,w*.115,root,cols['InteractionFeedback'],white,w*.0015,True);debug=text('UI_DebugCancelled','',-.4*w,-.35*h,w*.03,root,cols['Debug'],white,.01)
# Camera-space technical captions stay outside the phone; never imitate an OS UI.
hudmat=bpy.data.materials.new('MAT_UI_TechnicalCaption');hudmat.use_nodes=True;n=hudmat.node_tree.nodes;n.clear();em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.66,.76,.78,1);out=n.new('ShaderNodeOutputMaterial');hudmat.node_tree.links.new(em.outputs[0],out.inputs[0]);hud=text('PREVIEW_07_Caption','',0,0,.1,None,studio,hudmat)
for attr in ['visible_diffuse','visible_glossy','visible_transmission','visible_shadow']:
 if hasattr(hud,attr):setattr(hud,attr,False)
def camera(name,target,direction,scale):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);studio.objects.link(o);o.parent=root;o.location=Vector(target)+Vector(direction).normalized()*h*6;b=(o.location-Vector(target)).normalized();r=Vector((0,1,0)).cross(b).normalized();u=b.cross(r);o.rotation_euler=Matrix((r,u,b)).transposed().to_euler();d.type='ORTHO';d.ortho_scale=scale;d.clip_start=.0001;d.clip_end=h*60;return o
front=camera('CAM_UI_Front',(0,0,0),(0,0,1),h*1.25);macro=camera('CAM_UI_Macro',(-.12*w,.12*h,0),(.12,-.12,1),h*.72);fingerCam=camera('CAM_UI_FingerInteraction',(0,0,0),(.22,-.14,1),h*1.30);transitionCam=camera('CAM_UI_AppTransition',(0,0,0),(.12,-.12,1),h*1.25)
cfg={'width':w,'height':h,'outline':outline,'source_polygon':manifest['screen_geometry'],'source_plane_residual':residual,'screen_reference':reference.name,'surface_offset':surface,'app_z':appz,'feedback_z':w*.0015,'control_object':ctrl.name,'home_root':home.name,'home_objects':[wall.name]+[o.name for o in home.children_recursive if o.type in ['MESH','CURVE','FONT']],'icons':icons,'app_root':appRoot.name,'ripple':ripple.name,'debug':debug.name,'hud':hud.name,'mask_image':maskimage.name,'cameras':[o.name for o in [front,macro,fingerCam,transitionCam]],'default_controls':props,'dependency_sha256':hashes,'source_meshes':source_meshes,'source_material_graphs':source_graphs,'source_armatures':source_arms,'source_parents':source_parents,'source_matrix_basis':source_matrices,'controller_generated_vertex_baselines':source_dynamic_vertices,'controller_presentation_baselines':source_presentation};root['ui_spec']=json.dumps(cfg)
api=load('07_animation_controls');api.initialize();controller=api.load('07_controller_adapter').controller();f=controller.adapter().field_api();integ=controller.adapter().load_module('05_field_integration');integ.bind_api(f)
# Isolated assembled display presentation: source data/parents/transforms are preserved.
keep={o['name'] for o in manifest['original_inventory']}|{o.name for o in bpy.data.objects if o.type=='LIGHT'}
for o in bpy.data.objects:
 if o.name in source_parents and o.type in ['MESH','CURVE','FONT']:o.hide_render=o.name not in keep
scene.camera=front;scene.render.resolution_x=540 if FINAL else 270;scene.render.resolution_y=960 if FINAL else 480;scene.render.resolution_percentage=100;scene.render.fps=30;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.render.engine='CYCLES';scene.cycles.samples=8 if FINAL else 4;scene.cycles.use_denoising=True;scene.cycles.max_bounces=8
# A separate approach helper moves the existing posed hand; no source bones/actions are edited.
motion=integ.create_preview_motion();motion.animation_data_clear();x,y=icons[0]['position'];near=f.config()['near_distance'];far=f.config()['far_distance']
for frame,d in [(1,far),(30,far),(60,near),(86,near),(106,far),(180,far)]:motion.location=integ.target_motion_location(x,y,d);motion.keyframe_insert(data_path='location',frame=frame,group='Disposable Task07 hand approach')
motion.animation_data.action.name='07_TEST_ExistingHandApproach'
act=motion.animation_data.action;curves=act.fcurves if hasattr(act,'fcurves') else act.layers[0].strips[0].channelbag(motion.animation_data.action_slot).fcurves
for curve in curves:
 for kp in curve.keyframe_points:kp.interpolation='BEZIER';kp.handle_left_type='AUTO_CLAMPED';kp.handle_right_type='AUTO_CLAMPED'
controller.control()['event_window_start']=61;controller.control()['event_window_end']=85;controller.control()['processing_stage']=6;controller.set_tracking_mode('FROM_SENSOR');controller.control()['show_annotations']=False;f.control()['show_captions']=False;f.control()['field_visibility']=0.;f.control()['show_coupling_indicator']=False
print('BAKING_REAL_CONTROLLER_EVENTS',flush=True);events=api.load('07_controller_adapter').bake_controller_track(1,180)
# The UI never fabricates a controller result or bypasses gesture validation.
assert next(e for e in events if e['frame']==61)['target']==0;assert next(e for e in events if e['frame']==86)['event']=='TOUCH_END'
api.set_track(events,'FROM_CONTROLLER',[{'frame':166,'command':'CLOSE_APP','source':'explicit preview reset command'}]);assert api.get_ui_state(135)['app_id']==0
baked=bpy.data.texts.new('07_CONTROLLER_PREVIEW_EVENTS.json');baked.write(json.dumps(events,indent=2));(BASE/'_build/07_controller_events.json').write_text(json.dumps(events,indent=2))
# During replay only the UI callback is needed. Controller event data is already persisted.
controller.remove_handlers();f.remove_handlers()
for o in bpy.data.objects:
 if o.name in source_parents and o.type in ['MESH','CURVE','FONT']:o.hide_render=o.name not in keep
for handler in list(bpy.app.handlers.frame_change_post):
 if handler.__name__=='_field_fx_frame_handler':bpy.app.handlers.frame_change_post.remove(handler)
proof=BASE/'previews' if FINAL else BASE/'_build/ui_proofs';proof.mkdir(parents=True,exist_ok=True);handnames=[o.name for o in bpy.data.collections[manifest['hand']['collection']].objects if o.type=='MESH']
def render(name,frame,cam,showhand=False):
 scene.frame_set(frame);scene.camera=cam;api.update_ui()
 for n in handnames:bpy.data.objects[n].hide_render=not showhand
 bpy.context.view_layer.update();scene.render.filepath=str(proof/(name+'.png'));print('UI_RENDER',name,flush=True)
 if '--reuse-previews' not in sys.argv:bpy.ops.render.render(write_still=True)
render('07_home_screen',1,front);render('07_icon_pressed',73,macro);render('07_app_opening',107,transitionCam);render('07_app_open',140,front);render('07_finger_integration',73,fingerCam,True)
originalTrack=root['event_track'];originalCommands=root['command_track'];api.set_interaction_mode('MANUAL');scene.frame_set(61);api.press_icon(0);scene.frame_set(68);api.receive_touch_event('TOUCH_MOVE',icons[4]['normalized'][0],icons[4]['normalized'][1]);scene.frame_set(86);api.receive_touch_event('TOUCH_END',icons[4]['normalized'][0],icons[4]['normalized'][1]);render('07_touch_cancelled',88,front);root['event_track']=originalTrack;root['command_track']=originalCommands;ctrl['interaction_mode']='FROM_CONTROLLER'
notes=bpy.data.texts.new('07_README');notes.write('LUMA / ORIGINAL FICTIONAL UI\nExact existing display outline, sensor notch and normalized bottom-left coordinates. UI XY units match screen local XY. Packed footprint shader clips every UI primitive, including expanding application panels, to the real aperture. Presentation sits '+str(surface)+' source units above the existing front display plane; educational layers and old FX are hidden only in this isolated assembled integration view. Original meshes, UVs, material graphs, hierarchy and local transforms remain unchanged.\nInput: unchanged Task06 TOUCH_OutputEvent, coordinates_valid, estimated normalized XY, and get_processing_state(). The Task06 event schedule remains a presentation model gated by sensor validity. Task07 never produces an integrated tap independently: stored records are captured from actual Task06 output. Selection comes from bounded hit testing; only a valid END after a qualifying BEGIN opens an app.\nPure deterministic replay; no mutable callback history. Manual test records are explicitly marked and blocked in FROM_CONTROLLER mode. Close/reset commands are explicit UI commands, not sensor events. Durations are animation design settings, not iOS claims.\nRun scripts/07_animation_controls.py after reopening to initialize the one non-persistent frame callback. update_ui() refreshes direct edits. Use bake_controller_events() after changing controller input; replay does not automatically rebake stale controller data. Main asset starts neutral. Test scene contains controller-derived input records and a disposable existing-hand motion helper.\n')
scripts=['07_build_ui.py','07_coordinate_adapter.py','07_hit_testing.py','07_controller_adapter.py','07_ui_state_machine.py','07_animation_controls.py','07_validate_ui.py']
for n in scripts:
 if (BASE/'scripts'/n).exists():t=bpy.data.texts.new(n);t.write((BASE/'scripts'/n).read_text())
if FINAL:
 # Main asset is neutral and has no preview hand motion or replacement source actions.
 api.reset_ui_state();integ.remove_preview_motion();scene.frame_set(1);scene.camera=front
 for n in handnames:bpy.data.objects[n].hide_render=True
 api.update_ui();restore_controller_generated_meshes();bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'assets/07_touch_response_ui.blend'))
 # Separate test scene stores the actual baked controller events and existing-hand helper action.
 motion=integ.create_preview_motion();motion.animation_data_create();motion.animation_data.action=act;api.set_track(events,'FROM_CONTROLLER',[{'frame':166,'command':'CLOSE_APP','source':'explicit preview reset command'}]);scene.frame_start=1;scene.frame_end=180;scene.frame_set(1);scene.camera=front;api.update_ui()
 # Home-screen camera keeps the UI readable; hand integration is demonstrated separately.
 try:scene.render.engine='INVALID_PROBE'
 except TypeError as e:
  import re
  scene.render.engine=next(x for x in re.findall(r"'([^']+)'",str(e)) if 'EEVEE' in x)
 scene.render.resolution_x=360;scene.render.resolution_y=640
 if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=8
 restore_controller_generated_meshes();bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'scenes/07_touch_response_test.blend'))
 manifest['touch_response_ui']={'file':'assets/07_touch_response_ui.blend','test_scene':'scenes/07_touch_response_test.blend','blender_version':bpy.app.version_string,'collection':asset.name,'collections':[c.name for c in cols.values()],'root':root.name,'control':ctrl.name,'control_properties':list(props),'screen':{'width':w,'height':h,'source_polygon':manifest['screen_geometry'],'outline':outline,'plane_residual':residual,'reference':reference.name,'surface_offset':surface,'mask_resolution':[W,H],'mask_image':maskimage.name,'integration':'Isolated assembled view: original wallpaper face already masked by existing reversible modifier; educational layers/FX hidden, original geometry/materials/local transforms unchanged.'},'coordinates':'Task06 bottom-left normalized XY -> actual SCREEN_Center local width/height -> world -> UI root inverse; local +Z outward. No coordinate clamping; exact polygon bounds reject notch/corners.','icons':icons,'controller_adapter':{'file':'scripts/07_controller_adapter.py','object':'TOUCH_OutputEvent','properties':['input_state','coordinates_valid','touch_x','touch_y','touch_detected'],'api':'06_animation_controls.get_processing_state / update_measurements','model':'Controller-derived baked event track, pure replay; explicit rebake required after changing controller inputs.'},'gesture_settings':api.settings(),'state_machine':{'states':['IDLE','PRESSED','DRAGGING','CANCELLED','RELEASED','OPENING','APP_OPEN','CLOSING'],'tap_validation':'valid BEGIN on icon; all motion within threshold; duration within threshold; valid END on same initial icon; no lost contact or cancellation','transition':'one origin-to-full-screen transition shared by all app IDs; close reverses it via explicit UI command'},'event_track':{'storage':'UI_AssemblyRoot[event_track] JSON; archived 07_CONTROLLER_PREVIEW_EVENTS.json text','fields':['frame','event','x','y','valid','detected','ui','target','source','estimate_valid'],'preview_records':len(events),'source':'captured unchanged Task06 controller with existing finger following a disposable motion helper','touch_begin':61,'touch_end':86,'close_command':166,'replay':'sorted absolute evaluation from track start to requested frame; no accumulating state'},'dependencies':{'sha256':hashes,'source_meshes':source_meshes,'source_material_graphs':source_graphs,'source_armatures':source_arms,'source_parents':source_parents,'source_matrix_basis':source_matrices,'controller_generated_vertex_baselines':source_dynamic_vertices,'controller_presentation_baselines':source_presentation},'cameras':cfg['cameras'],'scripts':['scripts/'+n for n in scripts],'previews':['previews/'+n+'.png' for n in ['07_home_screen','07_icon_pressed','07_touch_cancelled','07_app_opening','07_app_open','07_finger_integration']],'animation':{'output':'previews/07_touch_response_test.mp4','frames':180,'fps':30,'resolution':[360,640]},'initialization':'Run 07_animation_controls.py after reopen; initialize() registers one non-persistent frame handler. Pure replay supports headless update_ui().','known_limitations':['Fictional original UI and educational gesture model, not iOS firmware or timing.','Input inherits the Task06 scheduled preview event semantics and educational sensor model.','Controller changes require explicit rebaking; stored controller events are not a live OS driver.','Display clip uses the exact polygon plus a packed 1024x2048 footprint mask; mask edge quantization is under one texel.','Main asset is neutral; separate test scene stores controller-derived animation.','Closing is an explicit UI command; full scrolling, multitouch and real applications are outside scope.']};MFILE.write_text(json.dumps(manifest,indent=2))
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in hashes.items());print('TASK07_BUILD_COMPLETE',flush=True)

