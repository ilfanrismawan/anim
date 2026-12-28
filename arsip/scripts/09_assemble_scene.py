"""Production assembly and absolute evaluation; no prior file/script overwritten."""
import bpy,json,importlib.util,sys,hashlib
from pathlib import Path
from mathutils import Quaternion
BASE=Path(__file__).resolve().parents[1];_CACHE={};_BUSY=False

def load(n):
 if n not in _CACHE:
  sp=importlib.util.spec_from_file_location('prod09_'+n,BASE/'scripts'/f'{n}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);_CACHE[n]=m
 return _CACHE[n]
def config():return json.loads(bpy.data.objects['ANIM_MasterRoot']['production_spec'])
def evaluate_frame(frame=None):
 global _BUSY
 if _BUSY:return
 _BUSY=True
 try:
  scene=bpy.context.scene;f=int(scene.frame_current if frame is None else frame);cfg=config();objects=load('09_animate_objects');tr=objects.apply_hand(f);idx=tr['shot']-1;shot=cfg['storyboard']['shots'][idx];t=(f-shot['start'])/max(1,shot['end']-shot['start']);control=bpy.data.objects['ANIM_MasterControl'];control['active_shot']=idx+1;control['normalized_event_time']=tr['normalized_event_time'];control['distance_from_glass']=tr['distance'];ex=bpy.data.objects['SCREEN_ExplodeControl'];ex['explode_factor']=.85*objects.smooth(t/.68) if idx==1 else 0.;ex['layer_opacity']=1.-objects.smooth((t-.06)/.16) if idx==2 else 1.;ex.update_tag();grid=bpy.data.objects[cfg['grid_control']];grid['grid_opacity']=1.;grid['educational_contrast']=1.;grid['tx_visibility']=objects.smooth((t-.12)/.3) if idx==2 else 1.;grid['rx_visibility']=objects.smooth((t-.43)/.3) if idx==2 else 1.;grid['touch_x']=tr['normalized_x'];grid['touch_y']=tr['normalized_y'];grid['touch_strength']=.8*objects.smooth((t-.7)/.15) if idx==2 else 0.;grid.update_tag();bpy.context.view_layer.update()
  science=None
  if idx in [3,4]:science=load('09_integrate_scientific_fx').update_scientific(f,1 if idx==4 and t<.2 else 3 if idx==4 and t<.48 else 6,idx==3,True)
  # Existing UI pure replay is the only source of app/pressed state.
  ui=load('09_integrate_ui').ui();ui.control()['show_annotations']=False;ui.update_ui()
  for i,name in enumerate(cfg['shot_collections']):load('09_animate_cameras').layer(scene.view_layers[0].layer_collection,name).exclude=i!=idx
  camera=load('09_animate_cameras').animate_camera(f,tr)
  # Shot5 has isolated subcollections; changes never globally hide shared source assets.
  for name,sub in cfg['signal_subcollections'].items():load('09_animate_cameras').layer(scene.view_layers[0].layer_collection,sub).exclude=idx!=4 or name!=camera['signal_subshot']
  bpy.context.view_layer.update();return {'frame':f,'trajectory':tr,'camera':camera,'sensor':science['estimate'] if science else None,'ui':ui.get_ui_state(f)}
 finally:_BUSY=False

def _production_frame_handler(scene,*args):
 if scene.get('production09'):evaluate_frame(scene.frame_current)
def initialize():
 # Only the production evaluator owns frame changes in this local assembly.
 for handlers in [bpy.app.handlers.frame_change_post,bpy.app.handlers.depsgraph_update_post,bpy.app.handlers.render_pre]:
  for h in list(handlers):
   if h.__name__.startswith(('_production_','_cinematic_','_field_fx_','_touch_processing_','_ui_frame_')):handlers.remove(h)
 bpy.app.handlers.frame_change_post.append(_production_frame_handler);return evaluate_frame()

def assemble():
 audit=json.loads((BASE/'reports/09_asset_audit.json').read_text());assert audit['passed'];story=json.loads((BASE/'reports/09_storyboard_timing.json').read_text());bpy.ops.wm.open_mainfile(filepath=str(BASE/'assets/08_cinematic_environment.blend'));cin=json.loads(bpy.data.objects['CINEMATIC_MasterRoot']['cinematic_spec']);original_scene=bpy.context.scene;source_objects=list(bpy.data.objects);source_names={o.name for o in source_objects};
 for obj in source_objects:obj.use_fake_user=True
 for world in bpy.data.worlds:world.use_fake_user=True
 ui_cfg=json.loads(bpy.data.objects['UI_AssemblyRoot']['ui_spec']);controller_cfg=json.loads(bpy.data.objects['TOUCH_ControllerRoot']['controller_spec']);grid_cfg=json.loads(bpy.data.objects['ELECTRODE_AssemblyRoot']['electrode_spec']);field_cfg=json.loads(bpy.data.objects['FIELD_AssemblyRoot']['field_spec']);scene=bpy.data.scenes.new('09_FINAL_PRODUCTION');scene['production09']=True;bpy.context.window.scene=scene;scene.frame_start=1;scene.frame_end=1800;scene.render.fps=30
 # Source Task08 environments and lights are reused, with production isolation via view layers.
 final=bpy.data.collections.new('FINAL_ANIMATION');scene.collection.children.link(final);cols={}
 for n in ['Assets','Environment','AnimationControls','Cameras','Lighting','ScientificFX','Transitions','Audio','Debug']:
  c=bpy.data.collections.new('FINAL_'+n);final.children.link(c);cols[n]=c
 for mode,d in cin['environments'].items():cols['Environment'].children.link(bpy.data.collections[d['collection']])
 for mode in cin['lights']:cols['Lighting'].children.link(bpy.data.collections['LIGHT_'+mode])
 dependencies=[o for o in source_objects if o.type in ['EMPTY','ARMATURE']]
 for o in dependencies:cols['Assets'].objects.link(o)
 root=bpy.data.objects.new('ANIM_MasterRoot',None);cols['AnimationControls'].objects.link(root);master=bpy.data.objects.new('ANIM_MasterControl',None);cols['AnimationControls'].objects.link(master);master.parent=root;master['active_shot']=1;master['normalized_event_time']=0.;master['distance_from_glass']=0.;master['production_frame']=1.;master.keyframe_insert(data_path='["production_frame"]',frame=1);master['production_frame']=1800.;master.keyframe_insert(data_path='["production_frame"]',frame=1800);master.animation_data.action.name='09_ProductionTime'
 phone=cin['shots']['ProductHero']['frame_targets'];hand=cin['shots']['HandInteraction']['source_objects'];hand=[n for n in hand if n.startswith(('HAND_','NAIL_'))];layers=json.loads(bpy.data.objects['SCREEN_AssemblyRoot']['assembly_spec'])['layers'];layers=[r['name'] for r in layers];grid=grid_cfg['tx_objects']+grid_cfg['rx_objects']+[grid_cfg['highlight_object']];ui_objects=[o.name for o in bpy.data.collections['ASSET_TouchResponseUI'].all_objects if o.type in ['MESH','CURVE','FONT'] and not o.name.startswith(('PREVIEW','UI_Debug'))];hero=phone+hand+ui_objects
 sets=[hero,phone+layers,grid+['SCREEN_TouchSensor','SCREEN_OLED_Substrate','PREVIEW_04_FootprintOutline'],grid+hand+[field_cfg['baseline_object'],field_cfg['dimmed_object']],[],hero,phone+ui_objects];shotcols=[];signalcols={}
 for i,desc in enumerate(story['shots']):
  col=bpy.data.collections.new(desc['name']);final.children.link(col);shotcols.append(col.name)
  for n in set(sets[i]):col.objects.link(bpy.data.objects[n]);bpy.data.objects[n].hide_render=False;bpy.data.objects[n].hide_viewport=False
  if i==4:
   subnames={'flow':cin['shots']['ControllerSignalFlow']['source_objects']+grid,'chip':cin['shots']['ControllerMacro']['source_objects'],'matrix':cin['shots']['ResponseMatrix']['source_objects'],'coordinate':phone+ui_cfg['home_objects']+[controller_cfg['position_marker']]}
   for mode,names in subnames.items():
    sub=bpy.data.collections.new('SHOT05_'+mode);col.children.link(sub);signalcols[mode]=sub.name
    for n in set(names):sub.objects.link(bpy.data.objects[n]);bpy.data.objects[n].hide_render=False;bpy.data.objects[n].hide_viewport=False
 # Independent camera instances copied from the existing Task08 rigs, never rebuilt.
 cams=[];targets=[]
 for i,mode in enumerate(['Hero','Cutaway','Scientific','Scientific','Controller','UI','Hero']):
  src=bpy.data.objects[cin['cameras'][mode]['camera']];cam=src.copy();cam.data=src.data.copy();cam.name=f'CAM09_SHOT_{i+1:02d}';cols['Cameras'].objects.link(cam);rig=bpy.data.objects.new(f'CAM09_SHOT_{i+1:02d}_Control',None);cols['Cameras'].objects.link(rig);rig.parent=root;cam.parent=rig;target=bpy.data.objects.new(f'CAM09_SHOT_{i+1:02d}_Target',None);cols['Cameras'].objects.link(target);target.parent=root
  for con in cam.constraints:
   if con.type in ['DAMPED_TRACK','TRACK_TO']:con.target=target
  cams.append(cam.name);targets.append(target.name);marker=scene.timeline_markers.new(story['shots'][i]['name'],frame=story['shots'][i]['start']);marker.camera=cam
  narration=scene.timeline_markers.new('VO_'+str(i+1),frame=story['shots'][i]['start'])
 # Editorial labels are permitted new text, not recreated product/UI assets.
 mat=bpy.data.materials.new('MAT09_Editorial');mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();em=nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.75,.84,.87,1);out=nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(em.outputs[0],out.inputs[0]);labels={}
 for name in ['title','subtitle']:
  d=bpy.data.curves.new('TEXT09_'+name,'FONT');d.materials.append(mat);o=bpy.data.objects.new(d.name,d);cols['Transitions'].objects.link(o);labels[name]=o.name
  for attr in ['visible_shadow','visible_diffuse','visible_glossy','visible_transmission']:
   if hasattr(o,attr):setattr(o,attr,False)
 panelmat=bpy.data.materials.new('MAT09_CaptionBacking');panelmat.use_nodes=True;ns=panelmat.node_tree.nodes;ns.clear();em=ns.new('ShaderNodeEmission');em.inputs[0].default_value=(.008,.015,.022,1);out=ns.new('ShaderNodeOutputMaterial');panelmat.node_tree.links.new(em.outputs[0],out.inputs[0]);me=bpy.data.meshes.new('TEXT09_Backing');me.from_pydata([(-1,.76,0),(1,.76,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);me.materials.append(panelmat);panel=bpy.data.objects.new('TEXT09_Backing',me);cols['Transitions'].objects.link(panel);labels['panel']=panel.name
 for attr in ['visible_shadow','visible_diffuse','visible_glossy','visible_transmission']:
  if hasattr(panel,attr):setattr(panel,attr,False)
 # Existing helper adds a local object constraint to the appended rig, no rest/source edits.
 science=load('09_integrate_scientific_fx');f=science.api().adapter().field_api();helper=load('05_field_integration');helper.bind_api(f);motion=helper.create_preview_motion();cols['AnimationControls'].objects.link(motion);motion['production_only']=True;rig=bpy.data.objects['HAND_Rig'];pose={n:list(rig.pose.bones[n].matrix_basis.to_quaternion()) for n in ['INDEX_Tip','HAND_Wrist']};x,y=ui_cfg['icons'][0]['position'];near=f.config()['near_distance'];far=f.config()['far_distance'];touchbegin=story['shots'][5]['start']+26;touchend=touchbegin+25
 cfg={'storyboard':story,'cinematic':cin,'shot_collections':shotcols,'signal_subcollections':signalcols,'shot_cameras':cams,'shot_targets':targets,'screen_reference':'SCREEN_Center','screen_width':ui_cfg['width'],'screen_height':ui_cfg['height'],'phone_objects':phone,'hand_rig':rig.name,'finger_reference':'FINGER_TouchPoint','hand_motion':motion.name,'hand_base_location':list(__import__('mathutils').Matrix(json.loads(motion['source_rig_matrix'])).translation),'pose_quaternions':pose,'touch_target':[x,y],'target_source':'existing Gallery icon UI_Icon_00 position; selection is hit-tested, not forced','near_distance':near,'far_distance':far,'touch_begin':touchbegin,'touch_end':touchend,'layers':layers,'grid_objects':grid,'grid_control':grid_cfg['control_object'],'labels':labels,'guide_objects':cin['guide_objects'],'source_hashes':audit['source_hashes'],'original_source_objects':sorted(source_names),'source_mesh_hashes':{n:d for n,d in cin['source_meshes'].items() if n not in cin['generated_output_meshes']},'source_armature_hashes':cin['source_armatures'],'source_materials':cin['source_materials'],'frame_rate':30,'renderer_compatibility':'CPU Cycles fallback for existing oblique blended UI; original source shaders preserved.'};root['production_spec']=json.dumps(cfg)
 # Audio is unchanged narration plus closing silence, stored as external production dependency.
 audio=BASE/'audio/09_voice_timed.wav';editor=scene.sequence_editor_create();editor.strips.new_sound('09_AuthoritativeVoice',str(audio),channel=1,frame_start=1);scene.render.use_sequencer=False;scene['narration_audio']=str(audio)
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.cycles.max_bounces=10;scene.cycles.transmission_bounces=8;scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.look='None';scene.view_settings.exposure=0.;scene.view_settings.gamma=1.;scene.view_settings.use_white_balance=True;scene.view_settings.white_balance_temperature=6500;scene.view_settings.white_balance_tint=0
 # Restrained pass-through compositor: AgX provides highlight rolloff, no bloom/distortion.
 try:
  tree=bpy.data.node_groups.new('09_RestrainedCompositor','CompositorNodeTree');tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');render=tree.nodes.new('CompositorNodeRLayers');output=tree.nodes.new('NodeGroupOutput');tree.links.new(render.outputs['Image'],output.inputs['Image']);scene.compositing_node_group=tree
 except Exception as e:scene['compositor_note']='AgX only; '+str(e)
 # Remove inherited preview scenes from production; source objects remain linked to source subsets.
 for s in list(bpy.data.scenes):
  if s!=scene:bpy.data.scenes.remove(s)
 # Before installing production handlers, derive the actual controller event track.
 for handlers in [bpy.app.handlers.frame_change_post,bpy.app.handlers.depsgraph_update_post,bpy.app.handlers.render_pre]:
  for h in list(handlers):
   if h.__name__.startswith(('_cinematic_','_field_fx_','_touch_processing_','_ui_frame_')):handlers.remove(h)
 scene.camera=bpy.data.objects[cams[0]];events=load('09_integrate_ui').bake_events();root['baked_controller_events']=json.dumps(events);trajectory=[load('09_animate_objects').trajectory(frame) for frame in range(1,1801)];(BASE/'reports/09_touch_trajectory.json').write_text(json.dumps({'policy':'One target; scientific sequence is explicit expanded replay of the same approach. Distance represents source units, not calibrated physical pressure.','frames':trajectory},indent=2));scene.frame_set(1);initialize()
 for n in ['09_audit_assets','09_assemble_scene','09_create_storyboard','09_animate_objects','09_animate_cameras','09_integrate_scientific_fx','09_integrate_ui','09_audio_timing','09_render_preview','09_render_final','09_validate_final']:
  p=BASE/'scripts'/f'{n}.py'
  if p.exists():t=bpy.data.texts.new(n+'.py');t.write(p.read_text())
 readme=bpy.data.texts.new('09_README');readme.write('Run scripts/09_assemble_scene.py with --initialize after reopening. Absolute per-frame evaluation uses existing Task05/06/07 logic. UI event track is baked from actual fingertip sensor responses. Master timeline: 1800 frames/30fps. Original narration at natural speed; revised chapter cuts and final silence hold. CPU Cycles fallback preserves original UI shaders. Render FINAL PNG sequence using 09_render_final.py. No source file is overwritten.\n')
 bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'scenes/09_final_animation.blend'));print('TASK09_ASSEMBLED',touchbegin,touchend,len(events),flush=True)
if __name__=='__main__':
 if '--initialize' in sys.argv:print(initialize())
 else:assemble()
