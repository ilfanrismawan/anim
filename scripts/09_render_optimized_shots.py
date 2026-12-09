"""Render ONE selected shot, explicitly opted in, to an isolated resumable PNG sequence.
Example: blender -b --python scripts/09_render_optimized_shots.py -- --shot 1 --preset FINAL --render
Without --render this only prints the plan. Never launches a full-film render itself.
"""
import bpy,argparse,sys,json,hashlib,struct,zlib,importlib.util,time
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def valid_png(path,w,h):
 try:
  with path.open('rb') as stream:
   if stream.read(8)!=b'\x89PNG\r\n\x1a\n':return False
   dimensions=None;data_seen=False
   while True:
    header=stream.read(8)
    if len(header)!=8:return False
    count,kind=struct.unpack('>I4s',header);data=stream.read(count);crc=stream.read(4)
    if len(data)!=count or len(crc)!=4 or zlib.crc32(kind+data)&0xffffffff!=struct.unpack('>I',crc)[0]:return False
    if kind==b'IHDR':dimensions=struct.unpack('>II',data[:8])
    if kind==b'IDAT':data_seen=True
    if kind==b'IEND':return dimensions==(w,h) and data_seen
 except (OSError,ValueError,struct.error):return False

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--shot',type=int,choices=range(1,8),required=True);parser.add_argument('--preset',choices=['DRAFT','PREVIEW','FINAL'],default='FINAL');parser.add_argument('--samples',type=int);parser.add_argument('--start',type=int);parser.add_argument('--end',type=int);parser.add_argument('--render',action='store_true');args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 if args.samples is not None and args.samples<1:parser.error('--samples must be positive')
 scene_path=BASE/'scenes/09_final_animation_optimized.blend';bpy.ops.wm.open_mainfile(filepath=str(scene_path));sp=importlib.util.spec_from_file_location('render_optimized_runtime',BASE/'scripts/09_optimized_runtime.py');runtime=importlib.util.module_from_spec(sp);sp.loader.exec_module(runtime);runtime.initialize();preset=runtime.apply_preset(args.preset,args.samples);s=bpy.context.scene;shot=runtime.source().config()['storyboard']['shots'][args.shot-1];first=args.start or shot['start'];last=args.end or shot['end']
 if not shot['start']<=first<=last<=shot['end']:parser.error('Range must remain inside the selected shot')
 folder=BASE/'renders/optimized'/f"{args.preset}_{preset['resolution'][0]}x{preset['resolution'][1]}_{preset['samples']}s"/f'shot_{args.shot:02d}';plan={'scene_sha256':digest(scene_path),'runtime_sha256':digest(BASE/'scripts/09_optimized_runtime.py'),'source_script_sha256':{p.name:digest(p) for p in sorted((BASE/'scripts').glob('*.py')) if p.name[:2] in ['05','06','07','08','09'] and p.name not in ['09_render_optimization_benchmark.py','09_audit_render_performance.py','09_validate_optimization.py','09_report_optimization.py']},'preset':preset,'shot':args.shot,'shot_range':[shot['start'],shot['end']],'fps':s.render.fps,'output':str(folder)}
 print('RENDER_PLAN',json.dumps(dict(plan,requested_range=[first,last],render_authorized_flag=args.render)),flush=True)
 if not args.render:return
 folder.mkdir(parents=True,exist_ok=True);binding=folder/'render_configuration.json'
 if binding.exists() and json.loads(binding.read_text())!=plan:raise RuntimeError('Existing PNG sequence uses different inputs/settings. Choose a new preset/sample count or archive that sequence before rendering.')
 binding.write_text(json.dumps(plan,indent=2));rendered=skipped=0
 for frame in range(first,last+1):
  destination=folder/f'{frame:04d}.png'
  if valid_png(destination,*preset['resolution']):skipped+=1;continue
  s.frame_set(frame);s.render.filepath=str(destination);start=time.perf_counter();bpy.ops.render.render(write_still=True)
  if not valid_png(destination,*preset['resolution']):raise RuntimeError(f'Invalid/incomplete render: {destination}')
  rendered+=1;print('FRAME_COMPLETE',frame,round(time.perf_counter()-start,3),flush=True)
 print('SHOT_COMPLETE',json.dumps({'shot':args.shot,'rendered':rendered,'skipped':skipped,'folder':str(folder)}),flush=True)
if __name__=='__main__':main()
