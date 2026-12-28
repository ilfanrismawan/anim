"""Stage-gated representative shots, complex motion tests and economical full draft."""
import bpy,json,importlib.util,sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def load(n):
 s=importlib.util.spec_from_file_location('preview_'+n,BASE/'scripts'/f'{n}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def storyboard():
 r=load('09_render_final');a=load('09_assemble_scene');a.initialize();cfg=a.config();frames=[s['start']+int((s['end']-s['start'])*(.73 if i!=5 else .8)) for i,s in enumerate(cfg['storyboard']['shots'])];result=r.render_frames(frames,'BLOCKING',BASE/'previews/09_storyboard','shot_frame_');(BASE/'reports/09_storyboard_render_frames.json').write_text(json.dumps(frames));return result
def motion_tests():
 r=load('09_render_final');cfg=json.loads(bpy.data.objects['ANIM_MasterRoot']['production_spec']);out={}
 for i in [0,1,3,4,5]:
  s=cfg['storyboard']['shots'][i];start=s['start']+max(0,int((s['end']-s['start'])*(.32 if i in [0,1] else .08 if i==5 else .35)));stop=min(s['end'],start+59);frames=[f for f in range(start,stop+1) if (f-1)%6==0];folder=BASE/f'previews/09_motion_tests/shot_{i+1:02d}';r.render_frames(frames,'DRAFT',folder,'motion_');out[str(i+1)]={'frames':frames,'directory':str(folder),'sample_fps':5,'scope':'short critical-motion window before full draft'}
 (BASE/'reports/09_motion_tests.json').write_text(json.dumps(out,indent=2));return out
def full_preview(step=3):
 r=load('09_render_final');folder=BASE/'_build/09_preview_frames';r.render_frames(range(1,1801,step),'DRAFT',folder,'source_');ordered=BASE/'_build/09_preview_ordered';ordered.mkdir(exist_ok=True)
 # Draft-only holds preserve the 30fps container and 60s audio. Final renderer renders all frames.
 import shutil
 for i,f in enumerate(range(1,1801,step),1):
  target=ordered/f'draft_{i:04d}.png'
  source=folder/f'source_{f:04d}.png'
  import hashlib
  if not target.exists() or hashlib.sha256(source.read_bytes()).digest()!=hashlib.sha256(target.read_bytes()).digest():shutil.copyfile(source,target)
 return r.encode_video(ordered,BASE/'previews/09_full_preview.mp4',pattern='draft_%04d.png',input_fps=30/step)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--stage',choices=['storyboard','motion','full'],default='storyboard');p.add_argument('--step',type=int,default=3);args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 if 'ANIM_MasterRoot' not in bpy.data.objects:bpy.ops.wm.open_mainfile(filepath=str(BASE/'scenes/09_final_animation.blend'))
 if args.stage=='storyboard':storyboard()
 elif args.stage=='motion':motion_tests()
 else:full_preview(args.step)
