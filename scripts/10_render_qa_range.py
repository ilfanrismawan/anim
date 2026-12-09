"""Bounded QA/render adapter reusing 09_render_optimized_shots.valid_png and resume binding.
No source files edited. Requires explicit --render, one shot, and an in-shot range.
"""
import bpy,argparse,json,sys,hashlib,importlib.util,time,csv
from pathlib import Path
B=Path(__file__).resolve().parents[1]
def load(name):
 sp=importlib.util.spec_from_file_location('temporal_'+name,B/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def observed(runtime,frame,shot):
 a=runtime.source();cfg=a.config();ui=a.load('09_integrate_ui').ui();field=a.load('09_integrate_scientific_fx').api().adapter().field_api();f=field.get_field_state();s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();finger=bpy.data.objects[cfg['finger_reference']].evaluated_get(dg).matrix_world.translation;cam=s.camera
 return {'frame':frame,'shot':shot,'trajectory':a.load('09_animate_objects').trajectory(frame),'actual_finger_world':list(finger),'ui':ui.get_ui_state(frame),'field':{k:f[k] for k in ['touch_local','finger_proximity','normalized_touch_response','valid_active_region','penetration_detected','nearest_node','affected_node_count','relative_coupling_change']},'camera':{'name':cam.name,'matrix':[v for r in cam.matrix_world for v in r],'lens':cam.data.lens,'ortho_scale':cam.data.ortho_scale,'near_clip':cam.data.clip_start},'ui_visible':{o.name:round(o.color[3],7) for o in bpy.context.view_layer.objects if o.name.startswith('UI_') and o.type in ['MESH','CURVE','FONT'] and not o.hide_render}}

def main():
 p=argparse.ArgumentParser();p.add_argument('--scene',default='scenes/09_final_animation_optimized.blend');p.add_argument('--runtime',default='09_optimized_runtime');p.add_argument('--shot',type=int,required=True,choices=range(1,8));p.add_argument('--start',type=int,required=True);p.add_argument('--end',type=int,required=True);p.add_argument('--samples',type=int,default=32,choices=[16,32,64]);p.add_argument('--tag',required=True);p.add_argument('--output-root',default='previews/temporal_qa');p.add_argument('--render',action='store_true');p.add_argument('--final-shot',action='store_true');args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 if not args.tag.replace('_','').replace('-','').isalnum():p.error('Use a simple output tag')
 scene=(B/args.scene).resolve();bpy.ops.wm.open_mainfile(filepath=str(scene));runtime=load(args.runtime);runtime.initialize();preset=runtime.apply_preset('FINAL',args.samples);s=bpy.context.scene;shot=runtime.source().config()['storyboard']['shots'][args.shot-1]
 if not shot['start']<=args.start<=args.end<=shot['end']:p.error('Range must be inside selected shot')
 if args.end-args.start+1>90 and not args.final_shot:p.error('QA range limited to90 frames. --final-shot is reserved for later authorized rendering.')
 old=load('09_render_optimized_shots');folder=(B/args.output_root/args.tag).resolve();binding={'scene_sha256':digest(scene),'runtime_sha256':digest(B/'scripts'/f'{args.runtime}.py'),'source_scripts':{str(x.relative_to(B)):digest(x) for x in sorted((B/'scripts').glob('0*.py'))},'preset':preset,'shot':args.shot,'output':str(folder),'fps':30};print('QA_PLAN',json.dumps(dict(binding,requested_range=[args.start,args.end],render=args.render)),flush=True)
 if not args.render:return
 folder.mkdir(parents=True,exist_ok=True);config=folder/'render_configuration.json'
 if config.exists() and json.loads(config.read_text())!=binding:raise RuntimeError('Settings/source mismatch with existing sequence; choose a new tag.')
 config.write_text(json.dumps(binding,indent=2));rows_path=folder/'render_times.json';rows=json.loads(rows_path.read_text()) if rows_path.exists() else [];rows_by={r['frame']:r for r in rows};states_path=folder/'observed_states.json';states=json.loads(states_path.read_text()) if states_path.exists() else {};rendered=skipped=0
 for frame in range(args.start,args.end+1):
  path=folder/f'{frame:04d}.png';begin=time.perf_counter();s.frame_set(frame);evaluation=time.perf_counter()-begin;states[str(frame)]=observed(runtime,frame,args.shot);states_path.write_text(json.dumps(states,indent=2))
  if old.valid_png(path,1080,1920) and frame in rows_by:skipped+=1;continue
  s.render.filepath=str(path);begin=time.perf_counter();bpy.ops.render.render(write_still=True);seconds=time.perf_counter()-begin
  if not old.valid_png(path,1080,1920):raise RuntimeError('Invalid rendered PNG '+str(path))
  row={'tag':args.tag,'shot':args.shot,'frame':frame,'samples':args.samples,'evaluation_seconds':evaluation,'render_seconds':seconds,'total_seconds':evaluation+seconds,'image':str(path)};rows_by[frame]=row;rows_path.write_text(json.dumps([rows_by[k] for k in sorted(rows_by)],indent=2));rendered+=1;print('QA_FRAME',json.dumps(row),flush=True)
 print('QA_RANGE_COMPLETE',args.tag,rendered,skipped,flush=True)
if __name__=='__main__':main()
