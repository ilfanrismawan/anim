"""Task07 validation: meaningful interaction cases, actual controller capture, preservation."""
import bpy,json,math,hashlib,importlib.util,random,struct
from pathlib import Path
from mathutils import Matrix
BASE=Path(__file__).resolve().parents[1]
def load(name):
 s=importlib.util.spec_from_file_location('validate_'+name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def validate_ui(outputs=False):
 api=load('07_animation_controls');api.initialize();api.initialize();cfg=api.config();c=api.control();r=api.root();scene=bpy.context.scene;oldframe=scene.frame_current;stored=r['event_track'];cmd=r['command_track'];saved={k:c[k] for k in c.keys()};checks={}
 assert sum(h.__name__=='_ui_frame_handler' for h in bpy.app.handlers.frame_change_post)==1
 for n,basis in cfg['source_matrix_basis'].items():assert max(abs(a-b) for row1,row2 in zip(bpy.data.objects[n].matrix_basis,basis) for a,b in zip(row1,row2))<1e-6,n
 assert len(cfg['icons'])==12 and len({i['id'] for i in cfg['icons']})==12
 assert all(n in bpy.data.collections for n in ['ASSET_TouchResponseUI']+['UI_'+x for x in ['DisplaySurface','HomeScreen','AppIcons','InteractionFeedback','AppScreens','Transitions','Controls','Debug']])
 coords=load('07_coordinate_adapter');hit=load('07_hit_testing');machine=load('07_ui_state_machine');settings=api.settings()
 def event(frame,kind,x,y):
  m=coords.controller_to_ui(x,y);valid=m['valid'] and kind!='NO_TOUCH';ui=[m['ui_x'],m['ui_y']] if valid else None
  return {'frame':frame,'event':kind,'x':x,'y':y,'ui':ui,'valid':valid,'target':hit.get_icon_at_position(*ui) if valid else None,'source':'EXPLICIT_MANUAL_TEST'}
 def tap(icon,start=10,end=20):x,y=icon['normalized'];return [event(start,'TOUCH_BEGIN',x,y),event(end,'TOUCH_END',x,y)]
 def play(events,frame=100,commands=()):
  api.set_track(events,'MANUAL',commands);scene.frame_set(frame);return api.update_ui()
 # A: centers and any-icon reusable opening. Includes actual scene transforms/material state.
 for icon in cfg['icons']:
  x,y=icon['normalized'];m=coords.controller_to_ui(x,y);assert m['valid'] and hit.get_icon_at_position(m['ui_x'],m['ui_y'])==icon['id'];assert hit.get_icon_at_position(icon['position'][0]+icon['hit_size'][0]*.49,icon['position'][1])==icon['id']
  s=play(tap(icon));assert s['app_id']==icon['id'] and s['state']=='APP_OPEN';assert abs(bpy.data.objects[cfg['app_root']].scale.x-1)<1e-6
 checks['A_all_12_center_taps_and_transitions']=True
 icon=cfg['icons'][0];x,y=icon['normalized'];ev=tap(icon);s=play(ev,13);assert s['state']=='PRESSED' and s['app_id']==-1;assert .94<bpy.data.objects[icon['object']].scale.x<1.;assert bpy.data.objects[cfg['icons'][1]['object']].scale.x==1.;checks['touch_down_does_not_open_and_feedback_is_local']=True
 # B: gap midpoint is not snapped to the nearest icon.
 gap=(cfg['icons'][0]['position'][0]+cfg['icons'][1]['position'][0])/2;gy=cfg['icons'][0]['position'][1];gx=gap/cfg['width']+.5;gy=gy/cfg['height']+.5;assert hit.get_icon_at_position(gap,(gy-.5)*cfg['height']) is None;s=play([event(10,'TOUCH_BEGIN',gx,gy),event(20,'TOUCH_END',gx,gy)]);assert s['app_id']==-1;checks['B_between_icons_no_open']=True
 # C: movement cancellation cannot regain tap eligibility by returning.
 x2,y2=cfg['icons'][4]['normalized'];s=play([event(10,'TOUCH_BEGIN',x,y),event(15,'TOUCH_MOVE',x2,y2),event(19,'TOUCH_MOVE',x,y),event(20,'TOUCH_END',x,y)]);assert s['app_id']==-1 and not s['tap_eligible'];checks['C_movement_cancel_irreversible']=True
 # D: invalid coordinates and real cutout/corner exclusion, no clamping.
 invalid=[(-.1,.5),(1.1,.5),(.5,1.),(0.,0.),(float('nan'),.5),(None,None)]
 for xx,yy in invalid:assert not coords.controller_to_ui(xx,yy)['valid']
 s=play([event(10,'TOUCH_BEGIN',-.1,.5),event(20,'TOUCH_END',-.1,.5)]);assert s['app_id']==-1;checks['D_invalid_notch_corners_rejected']=True
 # E: no release retargeting, even if movement threshold is deliberately permissive.
 e=[event(10,'TOUCH_BEGIN',x,y),event(20,'TOUCH_END',*cfg['icons'][1]['normalized'])];s=machine.evaluate(e,100,{**settings,'tap_movement_threshold':cfg['width']*10});assert s['app_id']==-1;checks['E_release_elsewhere_no_unintended_app']=True
 # Duration, missing END, invalid release, and orphan MOVE/END are rejected.
 for evv in [tap(icon,10,100),[event(10,'TOUCH_BEGIN',x,y),event(20,'NO_TOUCH',None,None)],[event(10,'TOUCH_BEGIN',x,y),event(20,'TOUCH_END',None,None)],[event(10,'TOUCH_MOVE',x,y),event(20,'TOUCH_END',x,y)]]:assert play(evv,150)['app_id']==-1
 checks['gesture_duration_contact_loss_orphan_events_rejected']=True
 # F: smooth close restores original home objects.
 s=play(tap(icon),120,[{'frame':100,'command':'CLOSE_APP'}]);assert s['state']=='IDLE' and s['app_id']==-1 and s['open_progress']==0.;assert abs(bpy.data.objects[cfg['home_objects'][0]].color[3]-1.)<1e-6;checks['F_close_returns_home']=True
 s=play(tap(icon)+tap(cfg['icons'][2],130,140),180,[{'frame':100,'command':'CLOSE_APP'}]);assert s['app_id']==2 and s['state']=='APP_OPEN';checks['repeated_open_close_open_cycle']=True
 # G: actual Task06 estimates sample every original icon, using unchanged controller code.
 ad=api.load('07_controller_adapter');controller=ad.controller();cc=controller.control();field=controller.adapter().field_api();csaved={k:cc[k] for k in cc.keys()};fsaved={k:field.control()[k] for k in ['tracking_mode','manual_x','manual_y','manual_distance','touch_strength'] if k in field.control()};controller_hits=[];scene.frame_set(61);cc['event_window_start']=61;cc['event_window_end']=85;cc['processing_stage']=6
 integration=controller.adapter().load_module('05_field_integration');integration.bind_api(field);motion=integration.create_preview_motion();motion_position=motion.location.copy();motion_action=motion.animation_data.action if motion.animation_data else None
 if motion_action:motion.animation_data.action=None
 controller.set_tracking_mode('FROM_SENSOR')
 for icon in cfg['icons']:
  xx,yy=icon['position'];integration.set_preview_finger(xx,yy,field.config()['near_distance']);e=ad.read_controller_event();assert e['valid'] and e['target']==icon['id'],(icon['id'],e);controller_hits.append({'requested':icon['id'],'actual_target':e['target'],'estimated_normalized':[e['x'],e['y']],'input_mode':'actual existing fingertip / FOLLOW_FINGER'})
 motion.location=motion_position
 if motion_action:motion.animation_data.action=motion_action
 checks['G_existing_fingertip_controller_coordinates_hit_all_12_icons']=controller_hits
 # I: no actual response -> no valid event -> no UI interaction.
 cc['measurement_response']=0.;e=ad.read_controller_event();assert not e['valid'];api.set_track([e],'FROM_CONTROLLER');scene.frame_set(100);assert api.update_ui()['app_id']==-1
 try:api.receive_touch_event('TOUCH_BEGIN',x,y);raise AssertionError('manual injection allowed')
 except RuntimeError:pass
 checks['I_invalid_controller_neutral_and_manual_injection_blocked']=True
 for k,v in csaved.items():cc[k]=v
 for k,v in fsaved.items():field.control()[k]=v
 # Input track retains actual source event validity and is not an opening-at-frame trigger.
 actual=json.loads(bpy.data.texts['07_CONTROLLER_PREVIEW_EVENTS.json'].as_string());assert len(actual)==180;assert actual[60]['event']=='TOUCH_BEGIN' and actual[85]['event']=='TOUCH_END';assert all(e['source']=='Task06 TOUCH_OutputEvent + get_processing_state' for e in actual);api.set_track(actual,'FROM_CONTROLLER',[{'frame':166,'command':'CLOSE_APP'}]);assert api.get_ui_state(70)['app_id']==-1 and api.get_ui_state(140)['app_id']==0
 assert machine.evaluate([],140,settings)['app_id']==-1;checks['integrated_track_requires_valid_completed_tap']=True
 # H: repeated absolute UI state AND geometry/material signatures after random scrubs.
 def signature(frame):
  scene.frame_set(frame);s=api.update_ui();bpy.context.view_layer.update();names=[cfg['app_root']]+[i['object'] for i in cfg['icons']]+cfg['home_objects'];return (json.dumps(s,sort_keys=True),tuple((n,tuple(round(v,6) for row in bpy.data.objects[n].matrix_basis for v in row),round(bpy.data.objects[n].color[3],6),bpy.data.objects[n].hide_render) for n in names))
 frames=[1,65,73,86,95,107,140,166,174,180];expected={f:signature(f) for f in frames};order=frames*2;random.Random(7).shuffle(order)
 for fr in order:assert signature(fr)==expected[fr],fr
 checks['H_random_frame_state_geometry_opacity_deterministic']=True
 # Coordinate transform invariance under a rotated/scaled/translated phone parent.
 phone=bpy.data.objects['PHONE_AnimationRoot'];old=phone.matrix_world.copy();phone.matrix_world=Matrix.Translation((.4,-.2,.3))@Matrix.Rotation(.4,4,'Y')@Matrix.Diagonal((1.2,.8,1.1,1.))@old;bpy.context.view_layer.update();m=coords.controller_to_ui(*cfg['icons'][0]['normalized']);assert m['valid'] and math.hypot(m['ui_x']-cfg['icons'][0]['position'][0],m['ui_y']-cfg['icons'][0]['position'][1])<1e-5;phone.matrix_world=old;bpy.context.view_layer.update();checks['rotated_scaled_parent_mapping']=True
 for n,basis in cfg['source_matrix_basis'].items():bpy.data.objects[n].matrix_basis=Matrix(basis)
 for n,baseline in cfg['controller_presentation_baselines'].items():
  o=bpy.data.objects[n];o.parent=bpy.data.objects.get(baseline['parent']);o.matrix_basis=Matrix(baseline['matrix_basis'])
  if o.type=='FONT':o.data.body=baseline['body'];o.data.size=baseline['size']
 for n,baseline_vertices in cfg['controller_generated_vertex_baselines'].items():
  for vertex,co in zip(bpy.data.objects[n].data.vertices,baseline_vertices):vertex.co=co
  bpy.data.objects[n].data.update()
 checks['controller_owned_generated_vertex_outputs_restored_after_sampling']=True
 prior=load('06_validate_controller')
 for n,d in cfg['source_meshes'].items():assert prior.meshhash(bpy.data.objects[n])==d,n
 for n,d in cfg['source_material_graphs'].items():assert prior.graphhash(bpy.data.materials[n])==d,n
 for n,d in cfg['source_armatures'].items():assert prior.armhash(bpy.data.objects[n])==d,n
 for n,p in cfg['source_parents'].items():assert (bpy.data.objects[n].parent.name if bpy.data.objects[n].parent else None)==p,n
 for n,m in cfg['source_matrix_basis'].items():assert max(abs(a-b) for row1,row2 in zip(bpy.data.objects[n].matrix_basis,m) for a,b in zip(row1,row2))<1e-6,n
 for p,d in cfg['dependency_sha256'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==d,p
 checks['original_files_mesh_uv_material_graphs_armature_parents_local_transforms_unchanged']=True
 assert cfg['surface_offset']>cfg['source_plane_residual']*100;assert bpy.data.images[cfg['mask_image']].packed_file;assert all(coords.point_in_polygon(*p,cfg['outline']) for i in cfg['icons'] for p in [i['position']]);assert bpy.data.objects[cfg['debug']].hide_render
 for mat in bpy.data.materials:
  if mat.node_tree:assert any(n.type=='OUTPUT_MATERIAL' and n.inputs['Surface'].is_linked for n in mat.node_tree.nodes),mat.name
 for im in bpy.data.images:
  if im.source=='FILE':assert im.packed_file or Path(bpy.path.abspath(im.filepath)).exists(),im.name
 checks['screen_alignment_surface_separation_packed_clip_material_dependencies']=True
 # All script modules compile and import without triggering scene mutations.
 scripts=['07_build_ui.py','07_coordinate_adapter.py','07_hit_testing.py','07_controller_adapter.py','07_ui_state_machine.py','07_animation_controls.py','07_validate_ui.py']
 for name in scripts:compile((BASE/'scripts'/name).read_text(),name,'exec')
 for name in scripts[1:]:load(name[:-3])
 checks['all_seven_scripts_compile_support_modules_import']=True
 r['event_track']=stored;r['command_track']=cmd
 for k,v in saved.items():c[k]=v
 scene.frame_set(oldframe);api.update_ui()
 report={'passed':True,'tests':checks,'scope':'Educational original UI; synthetic gesture cases explicitly manual; integrated preview and hit samples use actual Task06 outputs.'}
 if outputs:
  mf=BASE/'asset_manifest.json';m=json.loads(mf.read_text());e=m['touch_response_ui'];out={}
  for n in [e['file'],e['test_scene']]+e['scripts']+e['previews']+[e['animation']['output']]:
   p=BASE/n;assert p.is_file() and p.stat().st_size>0,n;out[n]={'bytes':p.stat().st_size}
   if p.suffix=='.png':out[n]['resolution']=list(struct.unpack('>II',p.read_bytes()[16:24]))
  old=json.loads((BASE/'_build/07_manifest_before.json').read_text());assert all(m[k]==v for k,v in old.items() if k!='touch_response_ui');checks['previous_manifest_entries_preserved']=True;report['outputs']=out;e['validation']=report;mf.write_text(json.dumps(m,indent=2))
 return report
if __name__=='__main__':
 if not any(o.get('touch_response_ui_asset') for o in bpy.data.objects):bpy.ops.wm.open_mainfile(filepath=str(BASE/'scenes/07_touch_response_test.blend'))
 report=validate_ui(True);(BASE/'_build/07_validation.json').write_text(json.dumps(report,indent=2));print('TASK07_VALIDATION_PASSED',json.dumps(report),flush=True)
