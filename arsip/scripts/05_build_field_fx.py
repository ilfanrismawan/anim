"""Task 05 builder: existing assets + sparse conceptual field FX.
blender -b --python scripts/05_build_field_fx.py [-- --final]
Default: low-res proofs. --final: save main FX + separate 120-frame preview .blend.
"""
import bpy,json,math,hashlib,sys,importlib.util
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1];MP=BASE/'asset_manifest.json';manifest=json.loads(MP.read_text());FINAL='--final' in sys.argv
source=BASE/manifest['capacitive_electrodes']['file'];hand_source=BASE/'assets/02_hand_phone_alignment.blend';dependencies=[BASE/f'assets/{f}' for f in ['01_existing_iphone_prepared.blend','02_human_hand.blend','03_touchscreen_layers.blend','04_capacitive_electrodes.blend']]+[hand_source,Path(manifest['source']['path'])]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p):sha(p) for p in dependencies}
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene;eroot=next(o for o in bpy.data.objects if o.get('capacitive_electrode_asset'));ecfg=json.loads(eroot['electrode_spec']);ec=bpy.data.objects[ecfg['control_object']];screenroot=bpy.data.objects[ecfg['screen_root']];explode=bpy.data.objects[ecfg['explode_controller']];cover=bpy.data.objects[manifest['touchscreen_layers']['front_to_back_order'][0]]
for name in ['SENSOR_IntegrationPoints',eroot.name,ec.name,screenroot.name,explode.name,cover.name]:assert name in bpy.data.collections or name in bpy.data.objects,name
with bpy.data.libraries.load(str(hand_source),link=False) as (src,dst):
 assert manifest['hand']['collection'] in src.collections;dst.collections=[manifest['hand']['collection']]
for coll in dst.collections:scene.collection.children.link(coll)
handcoll=dst.collections[0];rig=bpy.data.objects[manifest['hand']['rig_object']];finger=bpy.data.objects[manifest['hand']['fingertip_contact_object']];assert finger.parent_type=='VERTEX';bpy.context.view_layer.update()
# Source fingerprints: raw geometry, UV/material bindings, armature rest data, hierarchy.
def meshhash(o):
 m=o.data;return hashlib.sha256(repr(([tuple(v.co) for v in m.vertices],[(tuple(p.vertices),p.material_index) for p in m.polygons],[[tuple(x.uv) for x in l.data] for l in m.uv_layers],[x.name if x else None for x in m.materials])).encode()).hexdigest()
def armhash(o):return hashlib.sha256(repr([(b.name,b.parent.name if b.parent else None,[list(r) for r in b.matrix_local],tuple(b.head_local),tuple(b.tail_local)) for b in o.data.bones]).encode()).hexdigest()
def graphhash(m):return hashlib.sha256(repr(([(n.name,n.bl_idname) for n in m.node_tree.nodes],[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])).encode()).hexdigest() if m.node_tree else ''
original_objects=list(bpy.data.objects);source_meshes={o.name:meshhash(o) for o in original_objects if o.type=='MESH'};source_graphs={m.name:graphhash(m) for m in bpy.data.materials};source_armatures={o.name:armhash(o) for o in original_objects if o.type=='ARMATURE'};source_parents={o.name:o.parent.name if o.parent else None for o in original_objects}
for name in ['PREVIEW_TouchscreenStudio','PREVIEW_04_Studio','SCREEN_EducationalLabels']:
 if name in bpy.data.collections:bpy.data.collections[name].hide_render=True
# Sensor-native reference; no existing parent is changed.
w=ecfg['width'];h=ecfg['height'];px=ecfg['tx_pitch'];py=ecfg['rx_pitch'];pitch=min(px,py);nodes=ecfg['nodes'];center=nodes[(ecfg['tx_count']//2)*ecfg['rx_count']+ecfg['rx_count']//2]['local_coordinate'][:2]
asset=bpy.data.collections.new('ASSET_ElectricFieldFX');scene.collection.children.link(asset);cols={}
for name in ['Baseline','FingerInteraction','ProximityTracking','SensorResponse','VisualizationHelpers','Controls']:
 c=bpy.data.collections.new('FIELD_'+name);asset.children.link(c);cols[name]=c
studio=bpy.data.collections.new('PREVIEW_05_Studio');scene.collection.children.link(studio)
def empty(name,parent=None,col=None):
 o=bpy.data.objects.new(name,None);(col or cols['VisualizationHelpers']).objects.link(o);o.parent=parent;o.empty_display_size=pitch*.10;return o
root=empty('FIELD_AssemblyRoot',eroot);root['electric_field_fx_asset']=True;ctrl=empty('FIELD_MasterControl',root,cols['Controls'])
far=pitch*5.2;near=pitch*.10
props={'field_visibility':1.,'finger_proximity':0.,'field_distortion':1.,'coupling_reduction':1.,'sensor_response':1.,'field_line_thickness':pitch*.016,'show_field_lines':True,'show_sensor_heatmap':True,'show_coupling_indicator':True,'tracking_mode':'MANUAL','touch_x':center[0]/w+.5,'touch_y':center[1]/h+.5,'manual_distance':far,'touch_strength':1.,'interaction_radius':pitch*2.35,'proximity_distance':pitch*1.55,'proximity_falloff':2.,'edge_fade':pitch*.25,'arc_count':8,'field_height_exaggeration':1.,'visualization_mode':1,'show_captions':True}
for k,v in props.items():ctrl[k]=v
for k in ['field_visibility','finger_proximity','field_distortion','coupling_reduction','sensor_response','touch_x','touch_y','touch_strength']:ctrl.id_properties_ui(k).update(min=0.,max=1.)
ctrl.id_properties_ui('field_line_thickness').update(min=pitch*.001,max=pitch*.05);ctrl.id_properties_ui('arc_count').update(min=1,max=16);ctrl.id_properties_ui('visualization_mode').update(min=0,max=2,description='0 CLEAN SCIENTIFIC; 1 EDUCATIONAL CINEMATIC; 2 DEBUG')
ctrl.id_properties_ui('finger_proximity').update(min=0.,max=1.,description='Manual normalized proximity input. FOLLOW_FINGER derives proximity from actual gap; see evaluated_finger_proximity.')
# Overlay materials are new; existing source shader data is never rewritten.
def material(name,color,emission=1.):
 m=bpy.data.materials.new(name);m.use_nodes=True;ns=m.node_tree.nodes;ns.clear();p=ns.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.42;p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission;tr=ns.new('ShaderNodeBsdfTransparent');info=ns.new('ShaderNodeObjectInfo');mix=ns.new('ShaderNodeMixShader');out=ns.new('ShaderNodeOutputMaterial');L=m.node_tree.links;L.new(info.outputs['Alpha'],mix.inputs[0]);L.new(tr.outputs[0],mix.inputs[1]);L.new(p.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],out.inputs[0]);return m
baseline_mat=material('MAT_FieldBaseline',(.055,.42,.67));dim_mat=material('MAT_FieldDimmed',(.045,.15,.28));inter_mat=material('MAT_FieldInteraction',(.08,.66,.49));text_mat=material('MAT_FieldAnnotation',(.64,.79,.84),.7);back_mat=material('MAT_FieldPanel',(.008,.015,.022),.3);debugmat=material('MAT_FieldDebug',(.65,.34,.12),.7)
# Camera-only annotation shaders: no reflections, illumination or material shine.
for mat,color in [(text_mat,(.64,.79,.84,1)),(back_mat,(.008,.015,.022,1))]:
 mat.node_tree.nodes.clear();em=mat.node_tree.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=color;em.inputs['Strength'].default_value=1.;out=mat.node_tree.nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(em.outputs[0],out.inputs[0])
# Three batched Bezier objects. 240 stable spline IDs each, at most arc_count active
# samples per group. Stable identities + continuous radius envelopes avoid cell jumps.
def curve_pool(name,col,mat):
 data=bpy.data.curves.new(name+'_Data','CURVE');data.dimensions='3D';data.resolution_u=20;data.render_resolution_u=32;data.bevel_depth=props['field_line_thickness'];data.bevel_resolution=2;data.use_fill_caps=True
 for node in nodes:
  s=data.splines.new('BEZIER');s.bezier_points.add(1)
  for p in s.bezier_points:p.handle_left_type='FREE';p.handle_right_type='FREE';p.radius=0.
 o=bpy.data.objects.new(name,data);col.objects.link(o);o.parent=root;o.data.materials.append(mat);o['role']='Sparse conceptual field overlay; not physical wire or current'
 for key in ['visible_glossy','visible_diffuse','visible_shadow']:
  if hasattr(o,key):setattr(o,key,False)
 return o
baseline=curve_pool('FIELD_BaselineArcs',cols['Baseline'],baseline_mat);dimmed=curve_pool('FIELD_AttenuatedCouplingArcs',cols['Baseline'],dim_mat);interaction=curve_pool('FIELD_FingerInteractionArcs',cols['FingerInteraction'],inter_mat)
projection=empty('FIELD_FingerProjection',root,cols['ProximityTracking']);nearest=empty('FIELD_NearestSensorNode',root,cols['ProximityTracking']);contact=empty('FIELD_ContactReference',root,cols['ProximityTracking']);viewfocus=empty('FIELD_ViewFocus',root);adapter=empty('FIELD_SensorResponseAdapter',root,cols['SensorResponse']);adapter['existing_node_collection']='ELECTRODE_Integration';adapter['existing_highlight_mesh']=ecfg['highlight_object'];adapter['method']='Call existing Task 04 set_touch_visualization; preserve nominal and channel highlights'
# Debug-only dots/cross, no new sensor nodes.
debug_objects=[]
for name,parent,mat in [('FIELD_DebugProjectionDot',projection,debugmat),('FIELD_DebugNearestDot',nearest,inter_mat)]:
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=pitch*.045);o=bpy.context.object
 for c in list(o.users_collection):c.objects.unlink(o)
 cols['VisualizationHelpers'].objects.link(o);o.name=name;o.parent=parent;o.location=(0,0,pitch*.025);o.data.materials.append(mat);debug_objects.append(o.name)
# Cameras parent only to the new FX root, so their coordinate convention follows sensor.
def aim(o,target,up=(0,0,1)):
 back=(o.location-Vector(target)).normalized();r=Vector(up).cross(back).normalized();u=back.cross(r);o.rotation_euler=Matrix((r,u,back)).transposed().to_euler()
def camera(name,pos,target,scale,ortho=True,up=(0,0,1)):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);studio.objects.link(o);o.parent=root;o.location=pos;aim(o,target,up);d.type='ORTHO' if ortho else 'PERSP';d.sensor_fit='AUTO' if ortho else 'HORIZONTAL';d.ortho_scale=scale;d.lens=48;d.clip_start=.0001;d.clip_end=h*100;d.dof.use_dof=True;d.dof.focus_object=viewfocus;d.dof.aperture_fstop=8.;return o
bpy.context.view_layer.update();gz=(root.matrix_world.inverted()@cover.matrix_world.translation).z;f=Vector((center[0],center[1],gz+pitch*.55))
macro=camera('CAM_Field_Macro',f+Vector((pitch*4,pitch*4.5,pitch*3.8)),f,pitch*6.8)
side=camera('CAM_Field_Side',f+Vector((pitch*5.8,pitch*.6,pitch*1.55)).normalized()*(h*2),f,pitch*5.8)
top=camera('CAM_Field_Top',f+Vector((0,0,h*2)),f,pitch*9.,True,(0,1,0));top.data.dof.use_dof=False;macro.data.dof.use_dof=False;side.data.dof.use_dof=False
hero=camera('CAM_Field_ThreeQuarter',(h*1.5,h*.8,h*2.2),(0,-h*.4,h*.3),h*1.8,False,(0,1,0))
for name,pos,power,size in [('Key',(-h,h,h*.9),420,h*.8),('Fill',(h,-h*.5,h),200,h),('Rim',(-h*.7,h,h*.7),400,h*.8)]:
 d=bpy.data.lights.new('PREVIEW_05_'+name,'AREA');o=bpy.data.objects.new(d.name,d);studio.objects.link(o);o.parent=root;o.location=pos;aim(o,(0,0,0),(0,1,0));d.energy=power;d.shape='DISK';d.size=size
world=bpy.data.worlds.new('FIELD_StudioWorld');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.035,.050,.071,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.4;scene.world=world
# Editable optional readout. All new HUD objects descend from sensor-parented cameras.
def text(name,body,parent,col=None):
 d=bpy.data.curves.new(name+'_Font','FONT');d.body=body;d.size=.02;d.space_line=1.25;o=bpy.data.objects.new(name,d);(col or cols['VisualizationHelpers']).objects.link(o);o.parent=parent;d.materials.append(text_mat);return o
def quad(name,parent,mat):
 me=bpy.data.meshes.new(name+'_Mesh');me.from_pydata([(0,0,0)]*4,[],[(0,1,2,3)]);me.update();o=bpy.data.objects.new(name,me);cols['VisualizationHelpers'].objects.link(o);o.parent=parent;me.materials.append(mat);return o
indicator=empty('FIELD_CouplingIndicator',macro);ind_label=text('FIELD_CouplingLabel','TX/RX COUPLING',indicator);ind_value=text('FIELD_CouplingValue','BASELINE 100% REF',indicator);ind_scope=text('FIELD_ConceptLabel','CONCEPTUAL VISUALIZATION',indicator);bar_bg=quad('FIELD_ReferenceBar',indicator,dim_mat);bar=quad('FIELD_RelativeCouplingBar',indicator,inter_mat);ind_back=quad('FIELD_IndicatorPanel',indicator,back_mat)
debugtext=text('FIELD_DebugReadout','',macro);debugback=quad('FIELD_DebugPanel',macro,back_mat);debug_objects +=[debugtext.name,debugback.name]
caption=text('PREVIEW_05_Title','',macro);subcaption=text('PREVIEW_05_Subtitle','',macro);capback=quad('PREVIEW_05_CaptionPanel',macro,back_mat)
# Actual footprint and matrix mapping are inherited from Task 04, not reconstructed.
xs=[n['local_coordinate'][0] for n in nodes];ys=[n['local_coordinate'][1] for n in nodes]
cfg={'master_control':ctrl.name,'width':w,'height':h,'tx_pitch':px,'rx_pitch':py,'tx_count':ecfg['tx_count'],'rx_count':ecfg['rx_count'],'nodes':nodes,'footprint':ecfg['source_footprint'],'active_bounds':[min(xs)-px*.45,max(xs)+px*.45,min(ys)-py*.45,max(ys)+py*.45],'default_focus':center,'far_distance':far,'near_distance':near,'default_controls':props,'maximum_relative_drop':.65,'electrode_root':eroot.name,'electrode_control':ec.name,'electrode_script':str(BASE/'scripts/04_electrode_controls.py'),'cover_object':cover.name,'screen_root':screenroot.name,'explode_controller':explode.name,'finger_reference':finger.name,'hand_rig':rig.name,'hand_collection':handcoll.name,'preview_collection':studio.name,'tx_plane':'ELECTRODE_TX_Plane','rx_plane':'ELECTRODE_RX_Plane','baseline_object':baseline.name,'dimmed_object':dimmed.name,'interaction_object':interaction.name,'debug_objects':debug_objects,'debug_text':debugtext.name,'indicator_objects':[o.name for o in [ind_label,ind_value,ind_scope,bar_bg,bar,ind_back]],'indicator_value':ind_value.name,'indicator_bar':bar.name,'source_meshes':source_meshes,'source_material_graphs':source_graphs,'source_armatures':source_armatures,'source_parents':source_parents,'dependency_sha256':hashes}
root['field_spec']=json.dumps(cfg)
def module(name):
 s=importlib.util.spec_from_file_location(name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
api=module('05_field_controls');integration=module('05_field_integration');integration.bind_api(api);api.initialize()
# Set display controls through existing interfaces, never by material reassignment.
ec['educational_contrast']=1.;ec['grid_opacity']=.55;ec['show_grid']=1.;explode['layer_opacity']=.30;explode['show_labels']=False;explode['explode_factor']=0.;ec.update_tag();explode.update_tag();bpy.context.view_layer.update()
scene.render.engine='CYCLES';scene.cycles.samples=12 if FINAL else 6;scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.07;scene.cycles.adaptive_min_samples=4;scene.cycles.max_bounces=12;scene.cycles.transmission_bounces=10;scene.cycles.transparent_max_bounces=12;scene.render.resolution_x=540 if FINAL else 270;scene.render.resolution_y=960 if FINAL else 480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.fps=30;scene.view_settings.view_transform='AgX'
proof=BASE/'previews' if FINAL else BASE/'_build/field_proofs';proof.mkdir(parents=True,exist_ok=True)
# HUD placement in camera space, measured from its true aspect and projection.
def setquad(ob,x0,y0,x1,y1,z):
 for v,co in zip(ob.data.vertices,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]):v.co=co
 ob.data.update()
def layout(cam,title,subtitle):
 depth=pitch*.25
 if cam.data.type=='ORTHO':H=cam.data.ortho_scale;W=H*9/16
 else:W=depth*cam.data.sensor_width/cam.data.lens;H=W*16/9
 for ob in [caption,subcaption,capback,debugtext,debugback,indicator]:ob.parent=cam;ob.location=(0,0,0);ob.rotation_euler=(0,0,0)
 for ob,body,size,y in [(caption,title,.026,.455),(subcaption,subtitle,.013,.415)]:ob.data.body=body;ob.data.size=H*size;ob.location=(-W*.44,H*y,-depth)
 setquad(capback,-W/2,H*.392,W/2,H*.5,-depth-.0001)
 indicator.location=(0,0,-depth);ind_label.location=(-W*.44,-H*.34,0);ind_label.data.size=H*.020;ind_value.location=(-W*.44,-H*.378,0);ind_value.data.size=H*.014;ind_scope.location=(-W*.44,-H*.446,0);ind_scope.data.size=H*.013
 setquad(ind_back,-W/2,-H*.5,W/2,-H*.31,-.0001);setquad(bar_bg,-W*.44,-H*.418,W*.43,-H*.403,0);setquad(bar,0,-H*.418,W*.87,-H*.403,.0001);bar.location.x=-W*.44
 debugtext.location=(-W*.44,-H*.15,-depth+.0001);debugtext.data.size=H*.014;setquad(debugback,-W/2,-H*.32,W/2,-H*.12,-depth)
 for ob in [caption,subcaption,capback,debugtext,debugback,ind_label,ind_value,ind_scope,bar_bg,bar,ind_back]:
  for name in ['visible_glossy','visible_transmission','visible_diffuse','visible_shadow']:
   if hasattr(ob,name):setattr(ob,name,False)
 scene.camera=cam;bpy.context.view_layer.update()

def render(name,cam,distance,title,subtitle,hide_hand=False,mode=1):
 ctrl['visualization_mode']=mode;ctrl['show_field_lines']=name!='05_sensor_response';ctrl['show_coupling_indicator']=mode!=2;integration.set_preview_finger(center[0],center[1],distance);api.set_tracking_mode('FOLLOW_FINGER');handcoll.hide_render=hide_hand;api.update_field();layout(cam,title,subtitle);api.update_field();scene.render.filepath=str(proof/(name+'.png'));print('RENDER_START',name,flush=True)
 selected=None if '--only-preview' not in sys.argv else sys.argv[sys.argv.index('--only-preview')+1]
 if '--reuse-previews' not in sys.argv and (selected is None or selected==name):bpy.ops.render.render(write_still=True)
render('05_baseline_field',macro,far,'BASELINE / REPRESENTATIVE FIELD','Sparse paths illustrate a continuous field',True)
render('05_finger_approach',macro,pitch*1.35,'FINGER APPROACH / REDISTRIBUTION','Remaining TX/RX paths and fingertip-related paths')
render('05_near_touch',macro,near,'NEAR GLASS / LOCAL INTERACTION','No sparks, conductive bridge, or current through glass')
render('05_sensor_response',top,near,'LOCAL SENSOR RESPONSE','Existing nodes | fingertip hidden for inspection',True)
render('05_field_side_view',side,near,'SIDE VIEW / INSULATED SENSOR','Field overlays above the existing glass and electrodes')
render('05_debug_view',macro,near,'DEBUG / SENSOR COORDINATES','Diagnostics only; hidden in educational modes',False,2)
# Remove disposable motion constraint before saving the independent FX asset.
api.remove_handlers();integration.remove_preview_motion();handcoll.hide_render=False
for k,v in props.items():ctrl[k]=v
ctrl['tracking_mode']='FOLLOW_FINGER';ctrl['show_coupling_indicator']=True;ctrl['show_field_lines']=True;explode['layer_opacity']=.45;explode.update_tag();api.initialize();layout(macro,'CONCEPTUAL FIELD / FINGERTIP PROXIMITY','Normalized illustration, not a solved electrostatic field');api.update_field()
notes=bpy.data.texts.new('05_README');notes.write('TASK 05 - CONCEPTUAL VISUALIZATION\nReuses the original phone, hand, screen layers and 240-node TX/RX matrix. No source meshes, shaders, rest bones, hierarchy or source actions are edited.\nREINITIALIZATION: after opening this blend, run embedded 05_field_controls.py and call initialize(), or use Blender --python scripts/05_field_integration.py. The test render CLI initializes automatically. Hand motion is never driven by field controls.\nRESPONSE: proximity = exp(-(max(gap,0)/proximity_distance)^proximity_falloff). Spatial weights = smoothstep(clamp(1-distance_xy/interaction_radius,0,1)). Active-border smoothstep gate suppresses responses outside the inset active area and original outline. touch_strength is illustrative intensity, not force. No pF values or measured iPhone response are claimed.\nMANUAL: set_finger_position(x,y,gap) sets virtual inputs and nonlinear finger_proximity, without moving the hand. FOLLOW_FINGER reads the evaluated vertex-parented FINGER_TouchPoint and actual cover surface normal via inverse transforms. A negative physical gap is flagged and suppresses response; it never moves the rig to hide penetration.\nFIELD: three batched Bezier curve groups keep stable per-node spline identities. At most arc_count representatives per group are visible via a continuous nearest-distance envelope; inactive splines collapse to zero radius. The direct paths remain distinct from attenuated paths and separate fingertip-related paths, which stop short of the finger. No particles, directional current pulses or sparks. Representative paths do not mean that field exists only along curves. Curve radius uses an artistic quartic envelope and square-root response for readability; radius/density are not solved field magnitude.\nINDICATOR: baseline 100% is a normalized reference. Relative coupling = 1 - 0.65 * coupling_reduction * normalized_response; the coefficient is an illustrative graphical range, not measured capacitance.\nMODES: 0 clean scientific, 1 educational cinematic, 2 debug. Numeric controls are keyframeable. initialize() installs one idempotent frame/depsgraph handler. Geometry is recomputed absolutely, with no accumulated transforms. The Task 04 API remains unchanged.\nTEST: scenes/05_proximity_test.blend has only a new independent hand-motion Empty action, 120 frames / 30 fps. Source hand actions are untouched.\nScientific reference: https://software-dl.ti.com/msp430/msp430_public_sw/mcu/msp430/MSP430Ware/3_70_00_05/exports/MSP430Ware_3_70_00_05/captivate/docs/users_guide/html/ch_basics.html\n')
for name in ['05_build_field_fx.py','05_field_controls.py','05_field_integration.py','05_validate_field_fx.py']:
 t=bpy.data.texts.new(name);t.write((BASE/'scripts'/name).read_text())
if FINAL:
 bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'assets/05_electric_field_fx.blend'))
 # Separate disposable integration preview; only the new motion Empty receives keyframes.
 integration.create_test_animation();layout(macro,'TECHNICAL TEST / FINGER PROXIMITY','120 frames | 30 fps | conceptual normalized response');api.update_field();integration.configure_lowres_animation();scene.frame_set(1);api.update_field();(BASE/'scenes').mkdir(exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'scenes/05_proximity_test.blend'))
 manifest['electric_field_fx']={'file':'assets/05_electric_field_fx.blend','test_scene':'scenes/05_proximity_test.blend','blender_version':bpy.app.version_string,'collection':asset.name,'collections':[c.name for c in cols.values()],'root':root.name,'master_control':ctrl.name,'control_properties':list(props),'coordinate_mapping':{'parent':eroot.name,'basis':'sensor-local X width / Y height / Z outward normal','glass_surface':cover.name,'finger_reference':finger.name,'distance':'dot(tip_world-cover_origin,cover_normal) divided by sensor normal-axis world scale','manual_xy':'normalized full-screen bounds, matching Task 04'},'sensor_dependency':{'file':str(source),'nodes':len(nodes),'control':ec.name,'API':str(BASE/'scripts/04_electrode_controls.py')},'response_model':{'proximity':'exp(-(max(gap,0)/distance_scale)^falloff_power)','distance_scale':props['proximity_distance'],'falloff_power':props['proximity_falloff'],'spatial':'smoothstep(clamp(1-distance_xy/radius,0,1))','radius':props['interaction_radius'],'active_bounds':cfg['active_bounds'],'coupling_indicator':'1 - 0.65 * coupling_reduction * response','units':'normalized illustrative response, no physical capacitance values'},'curve_objects':[baseline.name,dimmed.name,interaction.name],'curve_pool':{'batched_objects':3,'stable_splines_per_object':len(nodes),'maximum_visible_samples_per_group':props['arc_count'],'reason':'Stable node identities and continuous radius envelope prevent nearest-cell popping'},'cameras':[macro.name,side.name,top.name,hero.name],'preview_resolution':[540,960],'preview_files':['previews/'+n+'.png' for n in ['05_baseline_field','05_finger_approach','05_near_touch','05_sensor_response','05_field_side_view','05_debug_view']],'animation':{'frames':120,'fps':30,'resolution':[270,480],'output':'previews/05_proximity_test.mp4','sequence':'_build/field_animation_frames','source_actions_modified':False},'scripts':['scripts/'+n for n in ['05_build_field_fx.py','05_field_controls.py','05_field_integration.py','05_validate_field_fx.py']],'dependencies':{'sha256':hashes,'hand_integration_source':str(hand_source),'source_mesh_hashes':source_meshes,'source_material_graphs':source_graphs,'source_armatures':source_armatures,'source_parents':source_parents},'reinitialization':'Import scripts/05_field_controls.py and call initialize() after reopening; headless use scripts/05_field_integration.py. No automatic script execution is enabled.','known_limitations':['Conceptual sparse field geometry, not FEM or an Apple hardware reproduction.','Nonlinear distance and spatial kernels are artistic explanatory functions, not measured sensor data.','100% coupling is a normalized graphical reference; no pF values are assigned.','Field handlers require explicit initialization after reopening, documented in the embedded README and integration CLI.','Sparse field curves are overlays, not physical wires, current paths, or emitted sensor light.'],'scientific_reference':'https://software-dl.ti.com/msp430/msp430_public_sw/mcu/msp430/MSP430Ware/3_70_00_05/exports/MSP430Ware_3_70_00_05/captivate/docs/users_guide/html/ch_basics.html'};MP.write_text(json.dumps(manifest,indent=2))
assert all(sha(Path(p))==v for p,v in hashes.items());print('TASK05_BUILD_COMPLETE',flush=True)

