"""Task 06 automated validation. Run in background against the saved test scene."""
import bpy,json,math,hashlib,importlib.util,struct
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1]
def load(name):
 s=importlib.util.spec_from_file_location(name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def meshhash(o):
 m=o.data;return hashlib.sha256(repr(([tuple(v.co) for v in m.vertices],[(tuple(p.vertices),p.material_index) for p in m.polygons],[[tuple(x.uv) for x in l.data] for l in m.uv_layers],[x.name if x else None for x in m.materials])).encode()).hexdigest()
def graphhash(m):return hashlib.sha256(repr(([(n.name,n.bl_idname) for n in m.node_tree.nodes],[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])).encode()).hexdigest() if m.node_tree else ''
def armhash(o):return hashlib.sha256(repr([(b.name,b.parent.name if b.parent else None,[list(r) for r in b.matrix_local],tuple(b.head_local),tuple(b.tail_local)) for b in o.data.bones]).encode()).hexdigest()

def validate_controller(outputs=False):
 api=load('06_animation_controls');api.initialize();api.initialize();cfg=api.config();c=api.control();ad=api.adapter();f=ad.field_api();scene=bpy.context.scene;saved={k:c[k] for k in c.keys()};old_field_mode=f.control()['tracking_mode'];oldframe=scene.frame_current;action=c.animation_data.action if c.animation_data else None
 if action:c.animation_data.action=None
 assert sum(h.__name__=='_touch_processing_frame_handler' for h in bpy.app.handlers.frame_change_post)==1
 assert all(name in bpy.data.collections for name in ['ASSET_TouchController']+['CONTROLLER_'+n for n in ['IC','PCB','Connections','SignalVisualization','Baseline','ResponseMatrix','PositionEstimator','Controls','Debug']])
 assert all(name in bpy.data.objects for name in ['TOUCH_IC_Body','TOUCH_IC_TopSurface','TOUCH_IC_Contacts','TOUCH_IC_Marking','TOUCH_PCB_Substrate','TOUCH_PCB_Traces','TOUCH_PCB_Contacts','TOUCH_PCB_Connector','TOUCH_ControllerConnector'])
 assert len(cfg['paths'])==cfg['tx_count']+cfg['rx_count']
 api.set_processing_stage(6);c['coordinate_visibility']=1.;c['matrix_visibility']=1.;c['measurement_response']=1.
 records=api.update_measurements()['matrix']['records'];assert len(records)==cfg['tx_count']*cfg['rx_count'];assert len({r['id'] for r in records})==len(records);assert all(bpy.data.objects[r['id']].type=='EMPTY' for r in records)
 assert all(abs(r['baseline']-r['current']-r['change'])<1e-9 for r in records)
 assert api.get_processing_state()['matrix']['shape']==[12,20]
 for i in range(cfg['tx_count']):assert api.set_selected_tx_channel(i)['selected_tx_channel']==i
 for i in range(cfg['rx_count']):assert api.set_selected_rx_channel(i)['selected_rx_channel']==i
 for func,index in [(api.set_selected_tx_channel,cfg['tx_count']),(api.set_selected_rx_channel,-1)]:
  try:func(index);raise AssertionError('invalid index accepted')
  except IndexError:pass
 api.set_selected_tx_channel(cfg['tx_count']//2);api.set_selected_rx_channel(cfg['rx_count']//2);api.set_signal_progress(.5);assert abs(bpy.data.objects[cfg['pulse_objects']['TX']].data.bevel_factor_end-.5)<1e-6
 nodes=cfg['nodes'];positions=[('center',0.,0.)]
 for label,tx,rx in [('upper_left',1,cfg['rx_count']-2),('upper_right',cfg['tx_count']-2,cfg['rx_count']-2),('lower_left',1,1),('lower_right',cfg['tx_count']-2,1)]:
  n=next(n for n in nodes if n['tx_index']==tx and n['rx_index']==rx);positions.append((label,*n['local_coordinate'][:2]))
 estimates=[]
 for label,x,y in positions:
  s=api.set_manual_touch(x/cfg['width']+.5,y/cfg['height']+.5,f.config()['near_distance']);e=s['estimate'];assert e['valid'];err=math.hypot(e['x_normalized']-(x/cfg['width']+.5),e['y_normalized']-(y/cfg['height']+.5));assert err<.03;estimates.append({'location':label,'source_normalized':[x/cfg['width']+.5,y/cfg['height']+.5],'estimate_normalized':[e['x_normalized'],e['y_normalized']],'normalized_error':err})
 s=api.set_manual_touch(1.,1.,0.);assert not s['estimate']['valid'];s=api.set_manual_touch(.5,.5,f.config()['far_distance']);assert not s['estimate']['valid'];assert s['selected_measurement']['current']>.999
 # Existing finger in FOLLOW mode, not a second proximity model.
 integ=ad.load_module('05_field_integration');integ.bind_api(f);had_motion=bpy.data.objects.get('PREVIEW_HandMotion') is not None;motion=integ.create_preview_motion();oldmotion=motion.location.copy();ma=motion.animation_data.action if motion.animation_data else None
 if ma:motion.animation_data.action=None
 api.set_tracking_mode('FROM_SENSOR');follow_errors=[]
 for label,x,y in positions:
  integ.set_preview_finger(x,y,f.config()['near_distance']);s=api.update_measurements();e=s['estimate'];assert e['valid'];actual=s['matrix']['source_state']['touch_local'];err=math.hypot(e['x_normalized']-(actual[0]/cfg['width']+.5),e['y_normalized']-(actual[1]/cfg['height']+.5));assert err<.03;follow_errors.append({'location':label,'normalized_error':err})
 # Smooth estimate through a cell boundary.
 a=api.set_manual_touch(.5-1e-4,.5,f.config()['near_distance'])['estimate'];b=api.set_manual_touch(.5+1e-4,.5,f.config()['near_distance'])['estimate'];smooth_delta=math.hypot(a['x_normalized']-b['x_normalized'],a['y_normalized']-b['y_normalized']);assert smooth_delta<.002
 api.reset_response_visualization();mesh=bpy.data.objects[cfg['matrix_object']].data;assert max(v.value for v in mesh.attributes['response_value'].data)==0.;api.update_response_visualization()
 # Root independence and exact source-to-controller transforms.
 root=api.root();old=root.matrix_world.copy();root.matrix_world=Matrix.Translation((.2,-.3,.4))@Matrix.Rotation(.3,4,'Z')@old;bpy.context.view_layer.update();s=api.update_measurements();bpy.context.view_layer.update();path_errors=[]
 for path in cfg['paths']:
  ob=bpy.data.objects[path['object']];point=ob.data.splines[0].bezier_points[-1 if path['family']=='TX' else 0].co;world=ob.matrix_world@point;expected=bpy.data.objects[path['source_port']].matrix_world.translation;err=(world-expected).length;assert err<1e-5;path_errors.append(err)
 e=s['estimate'];R,origin,normal,gz,scale=f.glass_frame();expected=R@Vector((e['x_local'],e['y_local'],gz+cfg['marker_clearance']));actual=bpy.data.objects[cfg['position_marker']].matrix_world.translation;assert (actual-expected).length<1e-5;assert (actual-origin).dot(normal)>0;root.matrix_world=old;bpy.context.view_layer.update()
 proc=ad.load_module('06_signal_processing');valid=s['estimate'];eventstates=[proc.preview_event(fr,6,valid,121,150)['input_state'] for fr in [120,121,122,150,151,152]];assert eventstates==['NO_TOUCH','TOUCH_BEGIN','TOUCH_MOVE','TOUCH_MOVE','TOUCH_END','NO_TOUCH'];invalid={**valid,'valid':False};assert proc.preview_event(151,6,invalid,121,150)['input_state']=='NO_TOUCH'
 # Previous source data, hierarchy and files remain unchanged.
 for name,digest in cfg['source_meshes'].items():assert meshhash(bpy.data.objects[name])==digest,name
 for name,digest in cfg['source_material_graphs'].items():assert graphhash(bpy.data.materials[name])==digest,name
 for name,digest in cfg['source_armatures'].items():assert armhash(bpy.data.objects[name])==digest,name
 for name,parent in cfg['source_parents'].items():assert (bpy.data.objects[name].parent.name if bpy.data.objects[name].parent else None)==parent,name
 for path,digest in cfg['dependency_sha256'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,path
 for mat in bpy.data.materials:
  if mat.node_tree:assert any(n.type=='OUTPUT_MATERIAL' and n.is_active_output and n.inputs['Surface'].is_linked for n in mat.node_tree.nodes),mat.name
 for im in bpy.data.images:
  if im.source=='FILE':assert im.packed_file or Path(bpy.path.abspath(im.filepath)).exists(),im.name
 if ma:motion.animation_data.action=ma
 else:motion.location=oldmotion
 if not had_motion:integ.remove_preview_motion()
 for key,val in saved.items():c[key]=val
 if action:c.animation_data.action=action
 f.set_tracking_mode(old_field_mode)
 signatures={};scrub=False
 if action:
  for frame in [1,121,70,150,151,180,100,121,70,1]:
   scene.frame_set(frame);before=api.get_processing_state();api.update_measurements();after=api.get_processing_state();e=after['estimate'];sig=(tuple(round(v,6) for row in after['matrix']['matrix_tx_major'] for v in row),e['valid'],round(e['x_normalized'] or 0.,6),round(e['y_normalized'] or 0.,6),after['event']['input_state']);assert before['event']==after['event']
   if frame in signatures:assert sig==signatures[frame],('frame drift',frame)
   signatures[frame]=sig
  assert signatures[121][-1]=='TOUCH_BEGIN' and signatures[151][-1]=='TOUCH_END' and not signatures[180][1], {fr:(v[1],v[-1]) for fr,v in signatures.items()};scrub=True
 scene.frame_set(oldframe);api.update_measurements()
 report={'passed':True,'matrix_shape_tx_major':[cfg['tx_count'],cfg['rx_count']],'node_count':len(records),'baseline_sign_convention_test':True,'all_valid_channel_indices_tested':True,'invalid_channels_rejected':True,'manual_position_tests':estimates,'follow_finger_position_errors':follow_errors,'maximum_normalized_position_error':max(r['normalized_error'] for r in estimates+follow_errors),'smooth_bisector_estimate_delta':smooth_delta,'zero_response_rejected_without_division':True,'outside_active_rejected':True,'root_independent_source_path_max_error':max(path_errors),'marker_above_glass':True,'preview_event_sequence':eventstates,'handler_registration_idempotent':True,'timeline_scrub_test':scrub,'original_mesh_material_armature_hierarchy_preserved':True,'original_asset_hashes_unchanged':True,'scope':'Errors are against this educational Task 05 model only, not real iPhone accuracy.'}
 if outputs:
  p=BASE/'asset_manifest.json';m=json.loads(p.read_text());entry=m['touch_controller'];checks={}
  for name in [entry['file'],entry['test_scene']]+entry['scripts']+entry['previews']:
   path=BASE/name;assert path.is_file() and path.stat().st_size>0,name;checks[name]={'bytes':path.stat().st_size}
   if path.suffix=='.png':checks[name]['resolution']=list(struct.unpack('>II',path.read_bytes()[16:24]))
  movie=BASE/entry['animation']['output'];assert movie.is_file() and movie.stat().st_size>0;checks[entry['animation']['output']]={'bytes':movie.stat().st_size};report['outputs']=checks;entry['validation']=report;p.write_text(json.dumps(m,indent=2))
 return report
if __name__=='__main__':
 if not any(o.get('touch_controller_asset') for o in bpy.data.objects):bpy.ops.wm.open_mainfile(filepath=str(BASE/'scenes/06_signal_processing_test.blend'))
 r=validate_controller(True);(BASE/'_build/controller_validation.json').write_text(json.dumps(r,indent=2));print('TASK06_VALIDATION_PASSED',json.dumps(r),flush=True)
