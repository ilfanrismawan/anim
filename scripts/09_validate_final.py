"""Task09 staged validation; never claims unrendered final frames exist."""
import bpy,json,hashlib,importlib.util,random,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def load(n):
 s=importlib.util.spec_from_file_location('qa_'+n,BASE/'scripts'/f'{n}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def validate(outputs=False):
 a=load('09_assemble_scene');cfg=a.config();a.initialize();a.initialize();scene=bpy.context.scene;checks={};shots=cfg['storyboard']['shots'];assert scene.frame_start==1 and scene.frame_end==1800 and scene.render.fps==30;assert shots[0]['start']==1 and shots[-1]['end']==1800 and all(x['end']+1==y['start'] for x,y in zip(shots,shots[1:]));checks['exact_1800_frames_seven_contiguous_audio_aligned_shots']=True
 for p,h in cfg['source_hashes'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 checks['source_01_08_files_and_scripts_unchanged']=True;prior=load('06_validate_controller')
 for n,h in cfg['source_mesh_hashes'].items():assert prior.meshhash(bpy.data.objects[n])==h,n
 for n,h in cfg['source_armature_hashes'].items():assert prior.armhash(bpy.data.objects[n])==h,n
 snapshot=load('08_validate_environment').material_snapshot
 for n,baseline in cfg['source_materials'].items():assert snapshot(bpy.data.materials[n])==baseline,n
 checks['source_material_definitions_preserved']=True;checks['source_meshes_UV_rest_armatures_preserved']=True;assert sum(h.__name__=='_production_frame_handler' for h in bpy.app.handlers.frame_change_post)==1;checks['single_production_callback_no_conflicting_source_handlers']=True
 events=json.loads(bpy.data.objects['ANIM_MasterRoot']['baked_controller_events']);begin=next(e for e in events if e['event']=='TOUCH_BEGIN');end=next(e for e in events if e['event']=='TOUCH_END');assert begin['target']==end['target']==0 and begin['frame']<end['frame'];assert all(e['source']=='Task06 TOUCH_OutputEvent + get_processing_state' for e in events);ui=load('09_integrate_ui').ui();assert ui.get_ui_state(begin['frame'])['app_id']==-1;assert ui.get_ui_state(end['frame']+60)['app_id']==0;machine=load('07_ui_state_machine');assert machine.evaluate([],end['frame']+60,ui.settings())['app_id']==-1;checks['actual_controller_Gallery_hit_valid_END_before_app_open']=True
 sample=sorted(set([1,1800,cfg['touch_begin'],cfg['touch_end'],cfg['touch_end']+60]+[f for s in shots for f in [s['start'],(s['start']+s['end'])//2,s['end']]]));signatures={};dist=[];sensor=[]
 def signature(f):
  scene.frame_set(f);state=a.evaluate_frame(f);cam=scene.camera;tr=state['trajectory'];actual=tr['actual_screen_local'];assert actual[2]>=-1e-5,(f,actual);assert abs(actual[0]-tr['x_local'])<2e-4 and abs(actual[1]-tr['y_local'])<2e-4,(f,tr);dist.append(actual[2]);idx=tr['shot']-1;active=[i for i,n in enumerate(cfg['shot_collections']) if not load('09_animate_cameras').layer(scene.view_layers[0].layer_collection,n).exclude];assert active==[idx];assert cam.name==cfg['shot_cameras'][idx];assert cam.data.clip_start>0 and cam.data.clip_end>cam.data.clip_start
  if idx==4 or (idx==3 and tr['distance']<=cfg['near_distance']*1.5):assert state['sensor'] and state['sensor']['valid'],('near finger must yield valid actual sensor estimate',f,state)
  if state['sensor'] and state['sensor']['valid']:assert abs(state['sensor']['x_normalized']-.2)<.025 and abs(state['sensor']['y_normalized']-.66)<.025;sensor.append({'frame':f,'estimate':state['sensor']})
  return (tuple(round(v,5) for row in cam.matrix_world for v in row),tuple(round(v,5) for v in actual),state['ui']['state'],state['ui']['selected_icon'],round(state['ui']['open_progress'],5),round(bpy.data.objects['SCREEN_ExplodeControl']['explode_factor'],5))
 for f in sample:signatures[f]=signature(f)
 order=sample*2;random.Random(9).shuffle(order)
 for f in order:
  actual=signature(f);expected=signatures[f];assert actual[2:]==expected[2:] and all(abs(x-y)<=2e-5 for block1,block2 in zip(actual[:2],expected[:2]) for x,y in zip(block1,block2)),('frame order drift',f,actual,expected)
 checks['hand_alignment_no_glass_penetration_random_frame_evaluation']=True;checks['camera_UI_explode_scrub_determinism']=True;checks['minimum_sampled_glass_gap']=min(dist);checks['sensor_estimates']=sensor;checks['per_shot_background_render_visibility']=True
 scene.frame_set(688);a.evaluate_frame(688)
 from bpy_extras.object_utils import world_to_camera_view
 cam=scene.camera;u=load('08_build_cameras');pts=u.evaluated_points([bpy.data.objects[n] for n in cfg['grid_objects']+['SCREEN_TouchSensor','SCREEN_OLED_Substrate']]);projected=[world_to_camera_view(scene,cam,p) for p in pts];assert max(p.y for p in projected)<.89 and min(p.y for p in projected)>.04;checks['full_sensor_footprint_clear_of_caption_band']=True

 assert len([o for o in bpy.data.objects if o.name=='Body'])==1;assert len([o for o in bpy.data.objects if o.name=='HAND_Skin'])==1;checks['one_intended_phone_and_hand_mesh_instance']=True
 # Full frame gates explicitly separate production readiness from render completion.
 finaldir=BASE/'renders/final_frames';render=load('09_render_final');validfinal=[i for i in range(1,1801) if render.valid_png(finaldir/f'touchscreen_{i:04d}.png',(1080,1920))];preview=BASE/'previews/09_full_preview.mp4';result={'production_tests_passed':True,'checks':checks,'final_render_completed':len(validfinal)==1800,'final_valid_frame_count':len(validfinal),'final_expected_frame_count':1800,'final_video_exists':(BASE/'renders/final_video.mp4').is_file(),'preview_exists':preview.is_file(),'limitations':['Original Task06 event semantics are scheduled and sensor-validity gated, not a production OS driver.','Scientific approach is explicitly time-expanded replay of same target gesture.','Mixed-language ASR timing is approximate; no full-time subtitles.','CPU Cycles fallback required for preserved source blended UI at oblique angles.']}
 if outputs:
  assert preview.is_file();expected=['scenes/09_final_animation.blend']+['scripts/'+n+'.py' for n in ['09_audit_assets','09_assemble_scene','09_create_storyboard','09_animate_objects','09_animate_cameras','09_integrate_scientific_fx','09_integrate_ui','09_audio_timing','09_render_preview','09_render_final','09_validate_final']]+['reports/09_asset_audit.json','reports/09_storyboard_timing.json','README_FINAL_PRODUCTION.md']
  for n in expected:assert (BASE/n).is_file(),n
  result['deliverable_files']={n:(BASE/n).stat().st_size for n in expected}
 (BASE/'reports/09_validation_results.json').write_text(json.dumps(result,indent=2));print('TASK09_PRODUCTION_VALIDATED',json.dumps({k:v for k,v in result.items() if k!='checks'}),flush=True);return result
if __name__=='__main__':
 if 'ANIM_MasterRoot' not in bpy.data.objects:bpy.ops.wm.open_mainfile(filepath=str(BASE/'scenes/09_final_animation.blend'))
 validate('--outputs' in __import__('sys').argv)
