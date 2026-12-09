"""Task 05 automated validation. Run against main or test blend in background Blender."""
import bpy,json,math,hashlib,importlib.util,struct
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1]
def module(name):
 s=importlib.util.spec_from_file_location(name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def meshhash(o):
 m=o.data;return hashlib.sha256(repr(([tuple(v.co) for v in m.vertices],[(tuple(p.vertices),p.material_index) for p in m.polygons],[[tuple(x.uv) for x in l.data] for l in m.uv_layers],[x.name if x else None for x in m.materials])).encode()).hexdigest()
def armhash(o):return hashlib.sha256(repr([(b.name,b.parent.name if b.parent else None,[list(r) for r in b.matrix_local],tuple(b.head_local),tuple(b.tail_local)) for b in o.data.bones]).encode()).hexdigest()
def graphhash(m):return hashlib.sha256(repr(([(n.name,n.bl_idname) for n in m.node_tree.nodes],[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])).encode()).hexdigest() if m.node_tree else ''

def signature(a):
 s=a.get_field_state();cfg=a.config();points=[]
 for name in [cfg['baseline_object'],cfg['dimmed_object'],cfg['interaction_object']]:
  for spline in bpy.data.objects[name].data.splines:
   points.extend((tuple(round(float(x),6) for x in p.co),round(p.radius,6),tuple(round(float(x),6) for x in p.handle_right)) for p in spline.bezier_points)
 return (round(s['normalized_touch_response'],6),tuple(round(x,6) for x in s['touch_local']),hashlib.sha256(repr(points).encode()).hexdigest())

def validate_field_fx(outputs=False):
 a=module('05_field_controls');i=module('05_field_integration');i.bind_api(a);cfg=a.config();c=a.control();a.initialize();a.initialize();assert sum(f.__name__=='_field_fx_frame_handler' for f in bpy.app.handlers.frame_change_post)==1
 assert sum(f.__name__=='_field_fx_depsgraph_handler' for f in bpy.app.handlers.depsgraph_update_post)==1
 saved={k:c[k] for k in c.keys()};scene=bpy.context.scene;oldframe=scene.frame_current;root=a.root();assert root.parent.name==cfg['electrode_root']
 assert all(name in bpy.data.collections for name in ['ASSET_ElectricFieldFX','FIELD_Baseline','FIELD_FingerInteraction','FIELD_ProximityTracking','FIELD_SensorResponse','FIELD_VisualizationHelpers','FIELD_Controls'])
 for key in ['baseline_object','dimmed_object','interaction_object']:
  ob=bpy.data.objects[cfg[key]];assert ob.type=='CURVE' and len(ob.data.splines)==len(cfg['nodes']);assert all(s.type=='BEZIER' for s in ob.data.splines)
 rig=bpy.data.objects[cfg['hand_rig']];rig_before=rig.matrix_world.copy();poses={b.name:tuple(b.rotation_euler) for b in rig.pose.bones};tests=[]
 positions=[('center',0.,0.)]
 for label,tx,rx in [('upper_left',1,cfg['rx_count']-2),('upper_right',cfg['tx_count']-2,cfg['rx_count']-2),('lower_left',1,1),('lower_right',cfg['tx_count']-2,1)]:
  n=next(n for n in cfg['nodes'] if n['tx_index']==tx and n['rx_index']==rx);positions.append((label,*n['local_coordinate'][:2]))
 for label,x,y in positions:
  values=[]
  for distance in [cfg['far_distance'],min(cfg['tx_pitch'],cfg['rx_pitch'])*1.35,cfg['near_distance'],0.]:
   s=a.set_finger_position(x,y,distance);assert s['valid_active_region'] and not s['penetration_detected'];values.append(s['normalized_touch_response']);tests.append({'location':label,'xy':[x,y],'gap':distance,'response':s['normalized_touch_response'],'affected_nodes':s['affected_node_count']})
  assert values==sorted(values) and values[0]<1e-4 and values[-1]>.999
 assert max(abs(rig.matrix_world[j][k]-rig_before[j][k]) for j in range(4) for k in range(4))<1e-6
 assert poses=={b.name:tuple(b.rotation_euler) for b in rig.pose.bones}
 s=a.set_finger_position(cfg['width']/2,cfg['height']/2,0.);assert s['normalized_touch_response']==0
 # Every public control function changes real scene state.
 a.set_finger_position(*cfg['default_focus'],cfg['near_distance']);a.set_field_visibility(0.);assert bpy.data.objects[cfg['baseline_object']].hide_render;a.set_field_visibility(1.)
 a.set_field_distortion(0.);assert max(p.radius for sp in bpy.data.objects[cfg['interaction_object']].data.splines for p in sp.bezier_points)==0.;a.set_field_distortion(1.)
 a.set_coupling_reduction(0.);assert a.get_field_state()['illustrative_effective_coupling']==1.;a.set_coupling_reduction(1.);assert a.get_field_state()['illustrative_effective_coupling']<.5
 a.set_sensor_response(0.);assert a.load_electrode_api().controller()['touch_strength']==0.;a.set_sensor_response(1.);assert a.load_electrode_api().controller()['touch_strength']>.9
 reset=a.reset_field_state();assert reset['normalized_touch_response']==0. and reset['tracking_mode']=='MANUAL'
 # Smooth response across a node bisector, not discrete nearest-node switching.
 x,y=cfg['default_focus'];s1=a.set_finger_position(x+cfg['tx_pitch']*.5-1e-5,y,cfg['near_distance']);s2=a.set_finger_position(x+cfg['tx_pitch']*.5+1e-5,y,cfg['near_distance']);delta=max(abs(s1['node_weights'][n]-s2['node_weights'][n]) for n in s1['node_weights']);assert delta<.002
 # FOLLOW mode: actual existing reference moves only through the disposable integration helper.
 had_motion=bpy.data.objects.get('PREVIEW_HandMotion') is not None
 motion=i.create_preview_motion();old_motion=motion.location.copy();had_action=motion.animation_data.action if motion.animation_data else None
 if had_action:motion.animation_data.action=None
 a.set_tracking_mode('FOLLOW_FINGER');follow=[];tip_gaps=[]
 def tip_gap():
  tip=bpy.data.objects[cfg['finger_reference']];skin=tip.parent;ev=skin.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh();R,origin,normal,gz,scale=a.glass_frame()
  try:return min(((ev.matrix_world@mesh.vertices[int(k)].co)-origin).dot(normal)/scale for k in skin['index_distal_vertex_ids'])
  finally:ev.to_mesh_clear()
 for label,xx,yy in positions:
  s=i.set_preview_finger(xx,yy,cfg['near_distance']);assert abs(s['touch_local'][0]-xx)<1e-5 and abs(s['touch_local'][1]-yy)<1e-5 and abs(s['touch_local'][2]-cfg['near_distance'])<1e-5;follow.append({'location':label,'reported_local':s['touch_local']});gap=tip_gap();assert gap>=-1e-5;tip_gaps.append(gap)
 # Explicit surface-contact and retraction checks, evaluated from real vertex-parented target.
 s=i.set_preview_finger(x,y,0.);assert s['touch_local'][2]>=-1e-5 and s['finger_proximity']>.999;gap=tip_gap();assert gap>=-1e-5;tip_gaps.append(gap)
 s=i.set_preview_finger(x,y,cfg['far_distance']);assert s['normalized_touch_response']<1e-4
 # Rotation/translation: inverse mapping and normal must remain correct (never world-Z-only).
 sr=bpy.data.objects[cfg['screen_root']];oldmat=sr.matrix_world.copy();sr.matrix_world=Matrix.Translation((.2,-.1,.3))@Matrix.Rotation(.35,4,'X')@oldmat;bpy.context.view_layer.update();s=i.set_preview_finger(x,y,cfg['far_distance']);assert abs(s['touch_local'][2]-cfg['far_distance'])<1e-5;assert abs(s['screen_normal_world'][1])>.2;sr.matrix_world=oldmat;bpy.context.view_layer.update()
 # Parent alignment also remains exact during the inherited exploded transform.
 explode=bpy.data.objects[cfg['explode_controller']];oldexplode=explode['explode_factor'];alignment=[]
 for factor in [0.,.5,1.]:
  explode['explode_factor']=factor;explode.update_tag();bpy.context.view_layer.update();error=max(abs(root.matrix_world[r][k]-bpy.data.objects[cfg['electrode_root']].matrix_world[r][k]) for r in range(4) for k in range(4));assert error<1e-6;alignment.append({'explode_factor':factor,'matrix_error':error})
 explode['explode_factor']=oldexplode;explode.update_tag();bpy.context.view_layer.update()
 # All source data stays intact, including materials, rest bones and parenting.
 for name,digest in cfg['source_meshes'].items():assert meshhash(bpy.data.objects[name])==digest,name
 for name,digest in cfg['source_material_graphs'].items():assert graphhash(bpy.data.materials[name])==digest,name
 for name,digest in cfg['source_armatures'].items():assert armhash(bpy.data.objects[name])==digest,name
 for name,parent in cfg['source_parents'].items():assert (bpy.data.objects[name].parent.name if bpy.data.objects[name].parent else None)==parent,name
 for path,digest in cfg['dependency_sha256'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,path
 if had_action:motion.animation_data.action=had_action
 else:motion.location=old_motion
 timeline={}
 if had_action:
  c['tracking_mode']='FOLLOW_FINGER'
  for frame in [1,80,35,110,55,20,80,35,1]:
   scene.frame_set(frame);before=signature(a);a.update_field();sig=signature(a);assert before==sig,('handler did not settle on scrub',frame)
   if frame in timeline:assert sig==timeline[frame],('frame drift',frame,sig,timeline[frame])
   timeline[frame]=sig
  assert timeline[80][0]>.9 and timeline[1][0]<1e-4
 if not had_motion:i.remove_preview_motion()
 for k,v in saved.items():c[k]=v
 scene.frame_set(oldframe);a.update_field()
 result={'passed':True,'manual_location_distance_tests':tests,'follow_finger_tests':follow,'manual_controls_do_not_move_or_deform_hand':True,'public_api_scene_control_tests':True,'minimum_physical_fingertip_glass_gap':min(tip_gaps),'outside_active_response_zero':True,'spatial_bisector_max_weight_delta':delta,'screen_rotation_normal_test':True,'exploded_parent_alignment':alignment,'source_mesh_material_rest_armature_hierarchy_unchanged':True,'original_files_sha256_unchanged':True,'handler_registration_idempotent':True,'no_accumulated_transforms':True,'out_of_order_frame_signatures':{str(k):v for k,v in timeline.items()},'timeline_scrub_test':bool(timeline),'scope':'Normalized conceptual illustration; no electrostatic solution or physical capacitance values'}
 if outputs:
  mp=BASE/'asset_manifest.json';m=json.loads(mp.read_text());entry=m['electric_field_fx'];paths=[entry['file'],entry['test_scene']]+entry['scripts']+entry['preview_files'];checks={}
  for name in paths:
   p=BASE/name;assert p.exists() and p.stat().st_size>0,name;checks[name]={'bytes':p.stat().st_size}
   if p.suffix=='.png':checks[name]['resolution']=list(struct.unpack('>II',p.read_bytes()[16:24]))
  movie=BASE/entry['animation']['output'];sequence=BASE/entry['animation']['sequence'];framefiles=[sequence/f'{f:04d}.png' for f in range(1,121)];assert all(p.is_file() and p.stat().st_size>0 for p in framefiles)
  assert movie.is_file() and movie.stat().st_size>0
  checks[entry['animation']['output']]={'bytes':movie.stat().st_size};result['rendered_animation_frame_count']=len(framefiles);result['headless_frame_rendering']=True
  result['outputs']=checks;entry['validation']=result;mp.write_text(json.dumps(m,indent=2))
 return result
if __name__=='__main__':
 if not any(o.get('electric_field_fx_asset') for o in bpy.data.objects):bpy.ops.wm.open_mainfile(filepath=str(BASE/'scenes/05_proximity_test.blend'))
 r=validate_field_fx(True);(BASE/'_build/field_validation.json').write_text(json.dumps(r,indent=2));print('TASK05_VALIDATION_PASSED',json.dumps(r),flush=True)
