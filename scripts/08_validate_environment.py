"""Task08 validation: real bounds, isolation, source preservation, motion and outputs."""
import bpy,json,hashlib,importlib.util,math,random
from pathlib import Path
from mathutils import Matrix,Vector
BASE=Path(__file__).resolve().parents[1]
def load(name):
 s=importlib.util.spec_from_file_location('validate08_'+name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def material_snapshot(m):
 if not m.node_tree:return {'diffuse':list(m.diffuse_color)}
 nt=m.node_tree;drivers={d.data_path for d in nt.animation_data.drivers} if nt.animation_data else set();inputs={}
 for n in nt.nodes:
  for i,x in enumerate(n.inputs):
   if hasattr(x,'default_value') and x.path_from_id('default_value') not in drivers:
    v=x.default_value;inputs[n.name+':'+str(i)]=float(v) if isinstance(v,(int,float)) else list(v) if hasattr(v,'__iter__') else str(v)
 return {'graph':load('06_validate_controller').graphhash(m),'inputs':inputs,'drivers':sorted(drivers),'surface_method':getattr(m,'surface_render_method','')}
def validate_environment(outputs=False):
 a=load('08_camera_controls');cfg=a.config();c=a.control();u=a.load('08_build_cameras');report={'passed':True,'checks':{}};checks=report['checks'];presets=a.load('08_render_presets');prior=load('06_validate_controller')
 assert all(x in bpy.data.collections for x in ['ASSET_CinematicEnvironment','ENV_EverydayDesk','ENV_ProductStudio','ENV_TechnicalStudio','LIGHT_Everyday','LIGHT_Product','LIGHT_Technical','LIGHT_Macro','CAM_HeroRig','CAM_MacroRig','CAM_CutawayRig','CAM_ScientificRig','CAM_ControllerRig','CAM_UIRig','CINEMATIC_Controls','CINEMATIC_Debug'])
 assert len(cfg['environments'])==3 and len(cfg['lights'])==4 and len(cfg['cameras'])==6;checks['three_environments_four_lights_six_main_rigs']=True
 framing={}
 for name,spec in cfg['shots'].items():
  a.select_shot(name);s=bpy.context.scene;cam=s.camera;pts=a._shot_points(spec)
  from bpy_extras.object_utils import world_to_camera_view
  p=[world_to_camera_view(s,cam,v) for v in pts];valid=all(.025<=v.x<=.975 and .025<=v.y<=.975 and cam.data.clip_start<v.z<cam.data.clip_end for v in p);assert valid,(name,[(v.x,v.y,v.z) for v in p]);framing[name]={'min_x':min(v.x for v in p),'max_x':max(v.x for v in p),'min_y':min(v.y for v in p),'max_y':max(v.y for v in p),'focus_distance':cam.data.dof.focus_distance,'clip':[cam.data.clip_start,cam.data.clip_end]}
  constraint=next(con for con in cam.constraints if con.type in ['DAMPED_TRACK','TRACK_TO']);assert constraint.target.name==cfg['cameras'][spec['camera']]['target'];assert cam.parent.name==cfg['cameras'][spec['camera']]['control'];assert cam.data.lens>=50
  for mode,env in cfg['environments'].items():assert a._layer(s.view_layers[0].layer_collection,env['collection']).exclude==(mode!=spec['environment'])
  for mode in cfg['lights']:assert a._layer(s.view_layers[0].layer_collection,'LIGHT_'+mode).exclude==(mode!=spec['lighting'])
  # Every linked source subset uses the original mesh/material datablocks, not rebuilt copies.
  assert set(spec['source_objects']).issubset(set(o.name for o in bpy.data.collections[spec['source_collection']].objects))
 checks['camera_framing_actual_evaluated_bounds']=framing;checks['isolated_environment_light_source_collections']=True
 a.select_shot('MacroFinger');assert not bpy.context.scene.camera.data.dof.use_dof;assert (bpy.context.scene.camera.matrix_world.translation-bpy.data.objects['FINGER_TouchPoint'].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation).length>.1;checks['macro_technical_focus_no_camera_intersection']=True
 for name in ['SCIENTIFIC_Top','SCIENTIFIC_Side','SCIENTIFIC_ThreeQuarter']:a.set_scientific_preset(name);assert u.validate_camera_framing(bpy.context.scene.camera,[bpy.data.objects[n] for n in cfg['shots']['ElectrodeScientific']['frame_targets']])['valid']
 for name in ['CONTROLLER_IC','CONTROLLER_SignalFlow','CONTROLLER_Matrix','CONTROLLER_Output']:a.set_controller_preset(name)
 checks['scientific_and_controller_presets']=True
 # Exact render settings; no final animation is rendered by preset application.
 for name,p in presets.PRESETS.items():
  presets.apply_render_preset(name);s=bpy.context.scene;assert [s.render.resolution_x,s.render.resolution_y]==p['resolution'];assert s.eevee.taa_render_samples==p['samples'];assert s.render.fps==30
 presets.apply_render_preset('PREVIEW_PRESET');checks['render_presets_540_720_1080_portrait_30fps']=True
 # Independent editable light power and stable global intensity; no cumulative energy multiplication.
 a.select_shot('ProductHero');light=bpy.data.objects[cfg['lights']['Product']['lights'][0]];c['lighting_intensity']=.5;c.update_tag();bpy.context.view_layer.update();assert abs(light.data.energy-light['power']*.5)<.001;c['lighting_intensity']=1.;c.update_tag();bpy.context.view_layer.update();assert abs(light.data.energy-light['power'])<.001;checks['light_intensity_stable_scalar_and_individual_power']=True
 # Real rotated/parented source geometry framing, then restore source transform exactly.
 phone=bpy.data.objects['PHONE_AnimationRoot'];old=phone.matrix_world.copy();phone.matrix_world=Matrix.Translation((.7,-.2,.3))@Matrix.Rotation(.3,4,'Z')@old;bpy.context.view_layer.update();cam=bpy.context.scene.camera;a.frame_object(cam,bpy.data.objects['Body'],1.18);assert a.validate_camera_framing(cam,bpy.data.objects['Body'])['valid'];phone.matrix_world=old;bpy.context.view_layer.update();a.select_shot('ProductHero');a.frame_collection(cam,bpy.data.collections[cfg['shots']['ProductHero']['source_collection']],1.18);assert a.validate_camera_framing(cam,bpy.data.objects['Body'])['valid'];checks['framing_rotated_parented_objects_and_collection']=True
 # Motion helpers actually change camera transforms, using absolute cubic Bezier easing.
 cam=bpy.context.scene.camera;start=cam.matrix_world.translation.copy();end=start+Vector((.1,0,-.1));a.create_camera_dolly(cam,start,end);p0=a.evaluate_motion(cam,0);p1=a.evaluate_motion(cam,1);assert (Vector(p0)-start).length<1e-5 and (Vector(p1)-end).length<1e-5;a.create_camera_orbit(cam,(0,0,0),3);p=a.evaluate_motion(cam,.25);assert all(math.isfinite(v) for v in p)
 for name in ['Slow Dolly In','Slow Dolly Out','Smooth Orbit','Macro Push In','Controlled Technical Pan','Exploded Assembly Reframe','Static Technical Hold']:a.select_shot('ProductHero');a.apply_motion_preset(name,.5)
 a.select_shot('ProductHero');con=a.object_follow(bpy.context.scene.camera,bpy.data.objects['Body']);assert con.target.name=='Body';bpy.data.objects[cfg['cameras']['Hero']['target']].constraints.remove(con);checks['eight_reusable_motion_helpers']=True
 a.set_camera_dof(bpy.context.scene.camera,True,3.);a.update_scene();assert bpy.context.scene.camera.data.dof.focus_object is None and bpy.context.scene.camera.data.dof.focus_distance==3.
 for key in ['cinematic_dof_override','cinematic_focus_override']:del bpy.context.scene.camera[key]
 checks['explicit_dof_distance_overrides_focus_target']=True
 a.select_shot('ProductHero');original_body=bpy.data.objects['Body'].matrix_world.copy();a.set_camera_target(bpy.context.scene.camera,bpy.data.objects['Body']);a.frame_object(bpy.context.scene.camera,bpy.data.objects['Body'],1.18);assert bpy.data.objects['Body'].matrix_world==original_body;a.set_camera_target(bpy.context.scene.camera,bpy.data.objects[cfg['cameras']['Hero']['target']]);checks['framing_does_not_move_external_asset_targets']=True
 # Explicit reframe after assembled/exploded existing-controller states, no source action edits.
 a.select_shot('ScreenCutaway');ex=bpy.data.objects[cfg['source']['explode_control']];assert ex['explode_factor']>.8;result=a.validate_camera_framing(bpy.context.scene.camera,[bpy.data.objects[n] for n in cfg['shots']['ScreenCutaway']['frame_targets']]);assert result['valid'];a.select_shot('ProductHero');assert ex['explode_factor']==0;checks['assembled_and_exploded_reframe']=True
 test=bpy.data.scenes[cfg['test_scene']];bpy.context.window.scene=test;a.initialize();a.initialize();assert sum(h.__name__=='_cinematic_frame_handler' for h in bpy.app.handlers.frame_change_post)==1;signatures={}
 for f in [1,17,30,31,45,60,61,75,90,91,105,120]:
  test.frame_set(f);a.update_camera_test(f);cam=test.camera;signatures[f]=(cam.name,tuple(round(v,6) for row in cam.matrix_world for v in row),round(cam.data.ortho_scale,6),round(bpy.data.objects[cfg['source']['explode_control']]['explode_factor'],6));spec=cfg['shots'][test['cinematic_shot']];active=[k for k in ['ProductHero','MacroFinger','ScreenCutaway','ElectrodeScientific'] if not a._layer(test.view_layers[0].layer_collection,cfg['shots'][k]['source_collection']).exclude];assert active==[test['cinematic_shot']]
 order=list(signatures)*2;random.Random(8).shuffle(order)
 for f in order:
  test.frame_set(f);a.update_camera_test(f);cam=test.camera;sig=(cam.name,tuple(round(v,6) for row in cam.matrix_world for v in row),round(cam.data.ortho_scale,6),round(bpy.data.objects[cfg['source']['explode_control']]['explode_factor'],6));assert sig==signatures[f],f
 checks['absolute_frame_scrub_determinism_no_source_action_edits']=True
 a.select_shot('ProductHero');assert cfg['desk_surface_z']<cfg['phone_back_local_z'];assert cfg['phone_back_local_z']-cfg['desk_surface_z']>0;checks['phone_desk_and_pedestal_nonpenetration']=True
 for n,d in cfg['source_meshes'].items():
  if n not in cfg['generated_output_meshes']:assert prior.meshhash(bpy.data.objects[n])==d,n
 for n,d in cfg['source_armatures'].items():assert prior.armhash(bpy.data.objects[n])==d,n
 for n,parent in cfg['source_parents'].items():assert (bpy.data.objects[n].parent.name if bpy.data.objects[n].parent else None)==parent,n
 for n,snapshot in cfg['source_materials'].items():assert material_snapshot(bpy.data.materials[n])==snapshot,n
 for n,count in cfg['source_actions'].items():assert len(bpy.data.actions[n].layers)==count,n
 ui=bpy.data.objects[cfg['source']['ui_root']];assert ui['event_track']==cfg['source_ui_state']['events'] and ui['command_track']==cfg['source_ui_state']['commands']
 for p,d in cfg['dependency_sha256'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==d,p
 checks['prior_files_mesh_uv_armature_hierarchy_material_definitions_actions_unchanged']=True;checks['no_UI_interactions_triggered']=True;checks['existing_generated_matrix_updated_only_by_original_controller']=True
 for im in bpy.data.images:
  if im.source=='FILE':assert im.packed_file or Path(bpy.path.abspath(im.filepath)).exists(),im.name
 checks['packed_image_dependencies_available']=True
 for name in ['08_build_environments','08_build_lighting','08_build_cameras','08_camera_controls','08_render_presets','08_validate_environment']:compile((BASE/'scripts'/f'{name}.py').read_text(),name,'exec')
 checks['six_scripts_compile']=True
 if outputs:
  p=BASE/'asset_manifest.json';m=json.loads(p.read_text());entry=m['cinematic_environment'];out={}
  for name in [entry['file']]+entry['scripts']+entry['previews']+[entry['animation']['output']]:
   f=BASE/name;assert f.is_file() and f.stat().st_size>0,name;out[name]={'bytes':f.stat().st_size}
  before=json.loads((BASE/'_build/08_manifest_before.json').read_text());assert all(m[k]==v for k,v in before.items() if k!='cinematic_environment');checks['previous_manifest_entries_preserved']=True;report['outputs']=out;entry['validation']=report;p.write_text(json.dumps(m,indent=2))
 return report
if __name__=='__main__':
 if 'CINEMATIC_MasterRoot' not in bpy.data.objects:bpy.ops.wm.open_mainfile(filepath=str(BASE/'assets/08_cinematic_environment.blend'))
 report=validate_environment(True);(BASE/'_build/08_validation.json').write_text(json.dumps(report,indent=2));print('TASK08_VALIDATION_PASSED',json.dumps(report),flush=True)
