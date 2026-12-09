"""Task08 reusable environments, lighting and camera assets. No previous file is saved.
blender -b --python scripts/08_build_environments.py [-- --final] [--reuse-previews]
"""
import bpy,json,math,hashlib,importlib.util,sys
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1];FINAL='--final' in sys.argv;mp=BASE/'asset_manifest.json';manifest=json.loads(mp.read_text());source=BASE/manifest['touch_response_ui']['file']
def load(n):
 sp=importlib.util.spec_from_file_location('build08_'+n,BASE/'scripts'/f'{n}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
paths=[BASE/f'assets/{n}' for n in ['01_existing_iphone_prepared.blend','02_human_hand.blend','02_hand_phone_alignment.blend','03_touchscreen_layers.blend','04_capacitive_electrodes.blend','05_electric_field_fx.blend','06_touch_controller.blend','07_touch_response_ui.blend']]+[Path(manifest['source']['path'])]+list((BASE/'scripts').glob('0[1-7]*.py'));hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
# Append the actual existing scene into a new file; assets retain their existing datablocks.
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(source),link=False) as (src,dst):dst.scenes=[src.scenes[0]]
contextScene=dst.scenes[0];bpy.context.window.scene=contextScene
for sc in list(bpy.data.scenes):
 if sc!=contextScene:bpy.data.scenes.remove(sc)
contextScene.name='08_SOURCE_07_CONTEXT';oldnames={o.name for o in bpy.data.objects};sourceobjects=list(bpy.data.objects)
prior=load('06_validate_controller');source_meshes={o.name:prior.meshhash(o) for o in sourceobjects if o.type=='MESH'};source_parents={o.name:o.parent.name if o.parent else None for o in sourceobjects};source_arms={o.name:prior.armhash(o) for o in sourceobjects if o.type=='ARMATURE'};source_actions={a.name:len(a.layers) for a in bpy.data.actions};source_basis={o.name:[list(r) for r in o.matrix_basis] for o in sourceobjects if o.type in ['MESH','ARMATURE']}
def material_snapshot(m):
 if not m.node_tree:return {'diffuse':list(m.diffuse_color)}
 nt=m.node_tree;drivers={d.data_path for d in nt.animation_data.drivers} if nt.animation_data else set();inputs={}
 for n in nt.nodes:
  for i,x in enumerate(n.inputs):
   if hasattr(x,'default_value') and x.path_from_id('default_value') not in drivers:
    v=x.default_value;inputs[n.name+':'+str(i)]=float(v) if isinstance(v,(int,float)) else list(v) if hasattr(v,'__iter__') else str(v)
 return {'graph':prior.graphhash(m),'inputs':inputs,'drivers':sorted(drivers),'surface_method':getattr(m,'surface_render_method','')}
source_materials={m.name:material_snapshot(m) for m in bpy.data.materials};uiroot=bpy.data.objects['UI_AssemblyRoot'];ui_cfg=json.loads(uiroot['ui_spec']);ui_state={'events':uiroot['event_track'],'commands':uiroot['command_track']};field_cfg=json.loads(bpy.data.objects[manifest['electric_field_fx']['root']]['field_spec']);grid_cfg=json.loads(bpy.data.objects[manifest['capacitive_electrodes']['root_object']]['electrode_spec']);controller_cfg=json.loads(bpy.data.objects[manifest['touch_controller']['root']]['controller_spec']);w=ui_cfg['width'];h=ui_cfg['height'];ref=bpy.data.objects['SCREEN_Center'];phone_names=[i['name'] for i in manifest['original_inventory'] if i['type']=='MESH'];phone_pts=[ref.matrix_world.inverted()@bpy.data.objects[n].matrix_world@Vector(p) for n in phone_names for p in bpy.data.objects[n].bound_box];back=min(v.z for v in phone_pts);ground=back-w*.008
asset=bpy.data.collections.new('ASSET_CinematicEnvironment');cols={}
for name in ['ENV_EverydayDesk','ENV_ProductStudio','ENV_TechnicalStudio','LIGHT_Everyday','LIGHT_Product','LIGHT_Technical','LIGHT_Macro','CAM_HeroRig','CAM_MacroRig','CAM_CutawayRig','CAM_ScientificRig','CAM_ControllerRig','CAM_UIRig','CINEMATIC_Controls','CINEMATIC_Debug']:
 c=bpy.data.collections.new(name);asset.children.link(c);cols[name]=c
def empty(name,col,parent=None):
 o=bpy.data.objects.new(name,None);col.objects.link(o);o.parent=parent;o.empty_display_size=w*.04;return o
root=empty('CINEMATIC_MasterRoot',cols['CINEMATIC_Controls']);root.matrix_world=ref.matrix_world.copy();ctrl=empty('CINEMATIC_MasterControl',cols['CINEMATIC_Controls'],root)
props={'camera_mode':'Hero','lighting_mode':'Product','environment_mode':'Product','camera_orbit_angle':0.,'camera_distance':1.,'camera_height':0.,'camera_focus_distance':0.,'camera_dof_strength':0.,'lighting_intensity':1.,'lighting_temperature':6500.,'background_brightness':1.,'show_composition_guides':False,'active_shot':'ProductHero'}
for k,v in props.items():ctrl[k]=v
ctrl.id_properties_ui('camera_distance').update(min=.1,max=5,description='Multiplier of the recomputed geometric framing distance');ctrl.id_properties_ui('camera_dof_strength').update(min=0,max=1,description='0=deep technical hold; 1=artistic f/4');ctrl.id_properties_ui('camera_orbit_angle').update(min=-180,max=180,description='Degrees about the source screen up axis');ctrl.id_properties_ui('lighting_temperature').update(min=2500,max=10000,description='Kelvin offset around per-light temperature; 6500 leaves each light at its own base temperature')
def material(name,color,rough=.6,metal=0,wood=False):
 m=bpy.data.materials.new('MAT_ENV08_'+name);m.use_nodes=True;n=m.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if wood:
  tc=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(2,45,4);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3;noise.inputs['Detail'].default_value=3;ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=(.23,.13,.065,1);ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=(.33,.21,.12,1);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.06;b.inputs['Distance'].default_value=w*.0015;m.node_tree.links.new(tc.outputs['Generated'],mapping.inputs[0]);m.node_tree.links.new(mapping.outputs[0],noise.inputs['Vector']);m.node_tree.links.new(noise.outputs['Fac'],ramp.inputs[0]);m.node_tree.links.new(ramp.outputs[0],p.inputs['Base Color']);m.node_tree.links.new(noise.outputs[0],b.inputs['Height']);m.node_tree.links.new(b.outputs[0],p.inputs['Normal'])
 return m
wood=material('WarmOak',(.3,.17,.08),.62,wood=True);beige=material('WarmWall',(.47,.42,.35),.84);gray=material('ProductSweep',(.28,.32,.36),.64);pedestalmat=material('StageSatin',(.20,.245,.27),.42);graphite=material('Graphite',(.008,.012,.020),.65);ceramic=material('Stoneware',(.44,.46,.39),.34);paper=material('PaperEdge',(.68,.65,.57),.85);cloth=material('NotebookCloth',(.07,.18,.17),.79);coffee=material('Coffee',(.024,.009,.003),.23)
def mesh(name,verts,faces,col,mat):
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.materials.append(mat);o=bpy.data.objects.new(name,d);col.objects.link(o);o.parent=root;return o
def box(name,center,size,col,mat,bevel=.03):
 x,y,z=center;a,b,c=[s/2 for s in size];verts=[(x+sx*a,y+sy*b,z+sz*c) for sx,sy,sz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]];o=mesh(name,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col,mat)
 if bevel:be=o.modifiers.new('Soft manufactured edges','BEVEL');be.width=bevel;be.segments=4;o.modifiers.new('Weighted highlights','WEIGHTED_NORMAL')
 return o
def lathe(name,profile,center,col,mat):
 verts=[];faces=[];N=80
 for r,z in profile:
  for i in range(N):a=i*math.tau/N;verts.append((center[0]+r*math.cos(a),center[1]+r*math.sin(a),center[2]+z))
 for j in range(len(profile)-1):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;faces.append((a,b,b+N,a+N))
 o=mesh(name,verts,faces,col,mat)
 for p in o.data.polygons:p.use_smooth=True
 return o
def curve(name,points,col,mat,thickness):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=thickness;d.bevel_resolution=4;s=d.splines.new('POLY');s.points.add(len(points)-1)
 for p,co in zip(s.points,points):p.co=(*co,1)
 d.materials.append(mat);o=bpy.data.objects.new(name,d);col.objects.link(o);o.parent=root;return o
col=cols['ENV_EverydayDesk'];box('ENV08_OakDesktop',(0,0,ground-w*.08),(w*9,h*5,w*.16),col,wood,w*.04);box('ENV08_SoftBeigeWall',(0,h*2.1,w*3),(w*12,w*.13,w*7),col,beige,w*.03)
# A carefully limited set of everyday props, outside the mechanism's active area.
box('ENV08_NotebookPages',(w*1.55,h*.22,ground+w*.052),(w*.82,h*.40,w*.09),col,paper,w*.025);box('ENV08_NotebookCover',(w*1.55,h*.22,ground+w*.109),(w*.87,h*.415,w*.025),col,cloth,w*.025)
cx,cy=-w*1.50,h*.34;profile=[(0,0),(.22*w,0),(.28*w,.02*w),(.30*w,.08*w),(.32*w,.40*w),(.31*w,.45*w),(.285*w,.455*w),(.276*w,.40*w),(.26*w,.08*w),(0,.065*w)];lathe('ENV08_CeramicMug',profile,(cx,cy,ground),col,ceramic);lathe('ENV08_CoffeeSurface',[(0,.39*w),(.277*w,.39*w)],(cx,cy,ground),col,coffee);curve('ENV08_MugHandle',[(cx-.31*w-.145*w*math.cos(k*math.tau/64),cy,ground+.245*w+.18*w*math.sin(k*math.tau/64)) for k in range(65)],col,ceramic,w*.035)
col=cols['ENV_ProductStudio'];box('ENV08_ProductPedestal',(0,0,ground-w*.075),(w*1.65,h*1.20,w*.15),col,pedestalmat,w*.14)
def sweep(name,col,mat,z):
 cross=[(-h*5,z),(h*1.5,z)]
 for k in range(1,25):a=k*math.pi/2/24;cross.append((h*1.5+w*2*math.sin(a),z+w*2*(1-math.cos(a))))
 cross.append((h*1.5+w*2,z+w*8));verts=[(x,y,zz) for x in [-w*8,w*8] for y,zz in cross];L=len(cross);return mesh(name,verts,[(i,i+1,L+i+1,L+i) for i in range(L-1)],col,mat)
sweep('ENV08_ProductSeamlessSweep',col,gray,ground-w*.27);sweep('ENV08_TechnicalSeamlessSweep',cols['ENV_TechnicalStudio'],graphite,ground-w*.20)
presets=load('08_render_presets');environments={}
for mode,colname,mat,look in [('Everyday','ENV_EverydayDesk',beige,'LOOK_Everyday'),('Product','ENV_ProductStudio',gray,'LOOK_Product'),('Technical','ENV_TechnicalStudio',graphite,'LOOK_Technical')]:
 world=bpy.data.worlds.new('WORLD08_'+mode);world.use_nodes=True;p=presets.LOOKS[look];world.node_tree.nodes['Background'].inputs['Color'].default_value=(*p['world_color'],1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=p['world_strength'];environments[mode]={'collection':colname,'world':world.name,'world_strength':p['world_strength'],'look':look,'background_material':mat.name}
lights=load('08_build_lighting').build_lighting(root,ctrl,cols,w,h);cameras=load('08_build_cameras').build_cameras(root,cols,w,h)
# Viewport-only safe-area helpers are never present in renders.
guide=curve('CINEMATIC_CompositionGuide',[(-.42,-.38,0),(.42,-.38,0),(.42,.38,0),(-.42,.38,0),(-.42,-.38,0)],cols['CINEMATIC_Debug'],gray,.001);guide.hide_render=True;guide.hide_viewport=True;guide.display_type='WIRE';guide.parent=bpy.data.objects[cameras['Hero']['camera']];guide.location=(0,0,-1)
fapi=load('05_field_controls');rest_gap=fapi.get_field_state()['touch_local'][2];field_original_mode=fapi.control()['visualization_mode']
phone_ui=phone_names+ui_cfg['home_objects'];hand_names=[o.name for o in bpy.data.collections[manifest['hand']['collection']].objects if o.type=='MESH'];layers=manifest['touchscreen_layers']['front_to_back_order'];grid=grid_cfg['tx_objects']+grid_cfg['rx_objects']+[grid_cfg['highlight_object']];fields=[field_cfg[k] for k in ['baseline_object','dimmed_object','interaction_object']];chip=[o.name for c in ['CONTROLLER_IC','CONTROLLER_PCB'] for o in bpy.data.collections[c].objects if o.type in ['MESH','CURVE','FONT']];panel=bpy.data.objects[controller_cfg['panel_root']];matrix_names=[o.name for o in panel.children_recursive if o.type in ['MESH','CURVE','FONT']];flex=[p['object'] for p in controller_cfg['paths']]
# Render-only compatibility adapter: cull inactive zero-radius splines in the existing pool.
filtergroup=bpy.data.node_groups.new('CINEMATIC_ZeroRadiusRenderAdapter','GeometryNodeTree');filtergroup.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');filtergroup.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');inn=filtergroup.nodes.new('NodeGroupInput');out=filtergroup.nodes.new('NodeGroupOutput');radius=filtergroup.nodes.new('GeometryNodeInputRadius');lt=filtergroup.nodes.new('ShaderNodeMath');lt.operation='LESS_THAN';lt.inputs[1].default_value=.0001;delete=filtergroup.nodes.new('GeometryNodeDeleteGeometry');delete.domain='CURVE';filtergroup.links.new(radius.outputs[0],lt.inputs[0]);filtergroup.links.new(inn.outputs[0],delete.inputs['Geometry']);filtergroup.links.new(lt.outputs[0],delete.inputs['Selection']);filtergroup.links.new(delete.outputs[0],out.inputs[0])
for n in fields:
 mod=bpy.data.objects[n].modifiers.new('CINEMATIC_PREVIEW_ZeroRadiusFilter','NODES');mod.node_group=filtergroup
shots={}
def shot(name,filename,camera,environment,lighting,profile,visible,targets,direction,**kw):
 shots[name]={'scene':'08_'+name,'filename':filename,'camera':camera,'environment':environment,'lighting':lighting,'profile':profile,'source_objects':sorted(set(visible)),'frame_targets':list(targets),'direction':direction,**kw}
shot('EverydayDesk','08_everyday_desk','Hero','Everyday','Everyday','assembled',phone_ui,phone_names,[.48,-1.15,2.8],margin=1.43,dof=.12)
shot('HandInteraction','08_hand_interaction','Hero','Everyday','Everyday','assembled',phone_ui+hand_names,phone_names+hand_names,[.65,-.9,2.5],margin=1.18,dof=.08)
shot('ProductHero','08_product_hero','Hero','Product','Product','assembled',phone_ui,phone_names,[.7,-.95,2.7],margin=1.20,dof=.08)
shot('MacroFinger','08_macro_finger','Macro','Everyday','Macro','assembled',phone_ui+hand_names,['FINGER_TouchPoint'],[.4,1.4,1.2],region='finger',margin=1.20,dof=0.)
shot('ScreenCutaway','08_screen_cutaway','Cutaway','Technical','Technical','cutaway',phone_names+layers,phone_names+layers,[1.4,-1.5,.85],up=[0,0,1],margin=1.20)
shot('ElectrodeScientific','08_electrode_scientific','Scientific','Technical','Technical','grid',grid,grid,[0,0,1],projection='ORTHO',margin=1.20)
shot('ElectricField','08_electric_field','Scientific','Technical','Technical','field',grid+fields[:2]+hand_names,['FINGER_TouchPoint'],[1.3,.45,.9],region='field',margin=1.15)
shot('ControllerMacro','08_controller_macro','Controller','Technical','Macro','assembled',chip,['TOUCH_IC_Body','TOUCH_IC_Contacts'],[.28,-.60,1.3],margin=1.65)
shot('ResponseMatrix','08_response_matrix','Controller','Technical','Technical','matrix',matrix_names,matrix_names,[0,0,1],projection='ORTHO',margin=1.16)
shot('UIFront','08_ui_front','UI','Product','Product','assembled',phone_ui,phone_names,[.04,-.03,1],margin=1.18)
shot('ControllerSignalFlow',None,'Controller','Technical','Technical','assembled',phone_names+chip+flex,phone_names+chip,[.4,-.2,1.5],margin=1.18)
shot('ControllerOutput',None,'Controller','Technical','Technical','matrix',phone_ui+[controller_cfg['position_marker']],phone_names,[0,0,1],margin=1.18)
# Each preview scene has its own linked source-object subset and environment/light exclusions.
# No mesh, material or armature is duplicated to fabricate a new asset.
dependencies=[o for o in sourceobjects if o.type in ['EMPTY','ARMATURE']]
for name,spec in shots.items():
 s=bpy.data.scenes.new(spec['scene']);s.collection.children.link(asset);sc=bpy.data.collections.new('PREVIEW08_Source_'+name);s.collection.children.link(sc)
 for o in dependencies+[bpy.data.objects[n] for n in spec['source_objects']]:
  if o.name not in sc.objects:sc.objects.link(o)
 for n in spec['source_objects']:bpy.data.objects[n].hide_render=False;bpy.data.objects[n].hide_viewport=False
 s['cinematic_shot']=name;presets.apply_render_preset('PREVIEW_PRESET',s);s.camera=bpy.data.objects[cameras[spec['camera']]['camera']];spec['source_collection']=sc.name
# The test scene links the union of the four needed source subsets; it changes only presentation inputs.
test=bpy.data.scenes.new('08_CAMERA_TEST');test.collection.children.link(asset)
for key in ['ProductHero','MacroFinger','ScreenCutaway','ElectrodeScientific']:test.collection.children.link(bpy.data.collections[shots[key]['source_collection']])
test['cinematic_test']=True;test['cinematic_shot']='ProductHero';test.frame_start=1;test.frame_end=120;presets.apply_render_preset('PREVIEW_PRESET',test)
source_presentation={}
for n in controller_cfg['hud_objects']:
 o=bpy.data.objects[n];source_presentation[n]={'parent':o.parent.name if o.parent else None,'matrix_basis':[list(row) for row in o.matrix_basis]}
source_header_vertices={controller_cfg['hud_panel']:[list(v.co) for v in bpy.data.objects[controller_cfg['hud_panel']].data.vertices]}
cfg={'screen_width':w,'screen_height':h,'phone_back_local_z':back,'desk_surface_z':ground,'source':{'file':str(source),'phone_root':'PHONE_AnimationRoot','screen_reference':'SCREEN_Center','hand_rig':'HAND_Rig','finger_reference':'FINGER_TouchPoint','screen_root':'SCREEN_AssemblyRoot','electrode_root':manifest['capacitive_electrodes']['root_object'],'electrode_control':grid_cfg['control_object'],'explode_control':manifest['touchscreen_layers']['explode_controller'],'field_control':field_cfg['master_control'],'controller_root':manifest['touch_controller']['root'],'ui_root':uiroot.name,'hand_rest_gap':rest_gap,'field_original_mode':field_original_mode},'environments':environments,'lights':lights,'cameras':cameras,'shots':shots,'test_scene':test.name,'guide_objects':[guide.name],'field_render_adapter':filtergroup.name,'default_controls':props,'dependency_sha256':hashes,'source_meshes':source_meshes,'source_materials':source_materials,'source_parents':source_parents,'source_armatures':source_arms,'source_actions':source_actions,'source_basis':source_basis,'source_ui_state':ui_state,'source_presentation':source_presentation,'source_header_vertices':source_header_vertices,'generated_output_meshes':[controller_cfg['matrix_object'],controller_cfg['hud_panel']]};root['cinematic_spec']=json.dumps(cfg)
api=load('08_camera_controls');api.select_shot('ProductHero');api.initialize();proof=BASE/'previews' if FINAL else BASE/'_build/environment08_proofs';proof.mkdir(parents=True,exist_ok=True)
for key,spec in shots.items():
 if not spec['filename']:continue
 print('ENV08_RENDER_START',key,flush=True);api.select_shot(key);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12 if FINAL else 4;s.cycles.use_denoising=True;s.cycles.max_bounces=10;s.cycles.transmission_bounces=8;s.render.resolution_x=540 if FINAL else 270;s.render.resolution_y=960 if FINAL else 480;s.render.filepath=str(proof/(spec['filename']+'.png'))
 if '--reuse-previews' not in sys.argv:bpy.ops.render.render(write_still=True)
 print('ENV08_RENDER_DONE',key,flush=True)
api.select_shot('ProductHero');presets.apply_render_preset('PREVIEW_PRESET');bpy.context.scene.render.engine='CYCLES';bpy.context.scene.cycles.samples=12;bpy.context.scene.cycles.use_denoising=True;notes=bpy.data.texts.new('08_README');notes.write('TASK08 / REUSABLE CINEMATIC ENVIRONMENTS\nSource assets appended from '+str(source)+' into this new file. Original files are never saved. Preview scenes link selected existing objects and their original mesh/material/armature datablocks; no phone, hand, layer, grid, field, controller or UI reconstruction.\nRun scripts/08_camera_controls.py after reopening. select_shot(name) selects an isolated preview scene and applies its existing asset-controller presentation inputs. update_scene() recomputes framing from evaluated geometry. All scenes share original asset datablocks: their assembled/exploded and field presentation inputs are applied on selection/render, not baked into duplicate assets. No previous actions or UI interactions are created or edited.\nFour area-light rigs with independent per-light power and temperature controls. Master intensity is a stable scalar driver; global temperature is an offset around each light base. AgX/None, exposure 0, gamma 1, white balance 6500K/tint0, saturation1 for all three looks. World tint/key/fill palettes distinguish the environments.\nRender presets: editable Eevee 540x960/16, 720x1280/32, 1080x1920/64, 30fps. Proof/final stills use CPU Cycles with denoising for reliable transparent layer inspection. The optional camera test is a 270x480/4-sample CPU Cycles draft, 120 frames. No final storytelling timeline.\nScientific top/side/three-quarter and controller IC/flow/matrix/output presets are available through the camera-control API. Technical DOF is off by default; artistic DOF maps f/32 to f/4. New viewport-only guides never render.\n')
files=['08_build_environments.py','08_build_lighting.py','08_build_cameras.py','08_camera_controls.py','08_render_presets.py','08_validate_environment.py']
for n in files:
 if (BASE/'scripts'/n).exists():t=bpy.data.texts.new(n);t.write((BASE/'scripts'/n).read_text())
if FINAL:
 bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'assets/08_cinematic_environment.blend'))
 manifest['cinematic_environment']={'file':'assets/08_cinematic_environment.blend','blender_version':bpy.app.version_string,'collection':asset.name,'collections':list(cols),'root':root.name,'control':ctrl.name,'control_properties':props,'environments':environments,'lights':lights,'cameras':cameras,'shots':shots,'test_scene':test.name,'framing_functions':['frame_object','frame_collection','set_camera_target','set_camera_dof','create_camera_orbit','create_camera_dolly','validate_camera_framing'],'motion_helpers':['Slow Dolly In','Slow Dolly Out','Smooth Orbit','Macro Push In','Controlled Technical Pan','Exploded Assembly Reframe','Object Follow','Static Technical Hold'],'scientific_presets':['SCIENTIFIC_Top','SCIENTIFIC_Side','SCIENTIFIC_ThreeQuarter'],'controller_presets':['CONTROLLER_IC','CONTROLLER_SignalFlow','CONTROLLER_Matrix','CONTROLLER_Output'],'render_presets':presets.PRESETS,'color_management':{n:{'view_transform':'AgX','look':'None','exposure':0,'gamma':1,'white_balance_kelvin':6500,'white_balance_tint':0,'saturation':1,**v} for n,v in presets.LOOKS.items()},'hardware':json.loads((BASE/'_build/08_inspection.json').read_text()),'dependencies':{'sha256':hashes,'source_meshes':source_meshes,'source_materials':source_materials,'source_armatures':source_arms,'source_parents':source_parents,'source_actions':source_actions},'scripts':['scripts/'+n for n in files],'previews':['previews/'+s['filename']+'.png' for s in shots.values() if s['filename']],'animation':{'output':'previews/08_camera_test.mp4','frames':120,'fps':30,'resolution':[270,480],'source':'four-stage technical camera test only'},'initialization':'Run 08_camera_controls.py after reopen. select_shot(name) applies scene-specific presentation inputs. Explicit recompute is required for shared-source poses; render/frame callbacks are non-persistent and idempotent.','known_limitations':['Source dimensions remain uncalibrated source Blender units; lighting powers are art-directed, not real-world measurements.','Preview scenes share source object datablocks. Their pose/display inputs are applied explicitly or by initialized callbacks on render; they are not independent edited duplicates.','Original source material definitions are preserved; existing layer/grid/field controller inputs are used for technical presentation.','A render-only zero-radius-spline Geometry Nodes filter is attached to imported field curves; base curve data and materials are preserved.','Angled blended source UI uses CPU Cycles for reliable sorting in previews/test; editable Eevee presets remain available.','Camera test is a low-resolution technical draft, not the final educational timeline.','Optional cinematic DOF is disabled for critical technical closeups.']};mp.write_text(json.dumps(manifest,indent=2))
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in hashes.items());print('TASK08_BUILD_COMPLETE',flush=True)
