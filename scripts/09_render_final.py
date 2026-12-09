"""Resumable PNG production renderer. No valid existing frame is overwritten silently."""
import bpy,json,sys,importlib.util,time,struct
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
PRESETS={'BLOCKING':(360,640,4),'PREVIEW':(540,960,8),'QUALITY':(720,1280,12),'FINAL':(1080,1920,16),'DRAFT':(270,480,4)}
def load(n):
 s=importlib.util.spec_from_file_location('render_'+n,BASE/'scripts'/f'{n}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def apply_preset(name,engine='CYCLES'):
 s=bpy.context.scene;w,h,samples=PRESETS[name];s.render.engine=engine;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.fps=30;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=70;s.render.use_sequencer=False
 if engine=='CYCLES':s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=True
 else:s.eevee.taa_render_samples=max(16,samples*4)
 return (w,h)
def valid_png(path,dimensions):
 if not path.is_file():return False
 try:
  from PIL import Image
  with Image.open(path) as im:im.verify()
 except ImportError:
  data=path.read_bytes();return data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==dimensions and data[-8:-4]==b'IEND'
 except Exception:return False
 return struct.unpack('>II',path.read_bytes()[16:24])==dimensions
def render_frames(frames,preset='FINAL',folder=None,prefix='touchscreen_',force=False):
 if 'ANIM_MasterRoot' not in bpy.data.objects:bpy.ops.wm.open_mainfile(filepath=str((BASE/'scenes/09_final_animation_clean.blend' if (BASE/'scenes/09_final_animation_clean.blend').exists() else BASE/'scenes/09_final_animation.blend')))
 a=load('09_assemble_scene');a.initialize();s=bpy.context.scene;dimensions=apply_preset(preset);folder=Path(folder or (BASE/'renders/final_frames' if preset=='FINAL' else BASE/'previews'/('09_'+preset.lower()+'_frames')));folder.mkdir(parents=True,exist_ok=True);results=[]
 for f in frames:
  import shutil
  if shutil.disk_usage(folder).free<700*1024*1024:raise RuntimeError('Render stopped safely: less than 700 MiB free disk space; resume after freeing space.')
  path=folder/f'{prefix}{f:04d}.png'
  if valid_png(path,dimensions) and not force:continue
  started=time.perf_counter();s.frame_set(f);s.render.filepath=str(path);bpy.ops.render.render(write_still=True);assert valid_png(path,dimensions),path;results.append({'frame':f,'seconds':time.perf_counter()-started,'path':str(path)});print('PRODUCTION09_FRAME',f,round(results[-1]['seconds'],2),flush=True)
 (BASE/'reports/09_last_render_batch.json').write_text(json.dumps({'preset':preset,'dimensions':dimensions,'results':results},indent=2));return results
def encode_video(folder,output,audio=True,pattern='touchscreen_%04d.png',input_fps=30):
 import subprocess
 if Path(output).name=='final_video.mp4':
  missing=[i for i in range(1,1801) if not valid_png(Path(folder)/f'touchscreen_{i:04d}.png',(1080,1920))]
  if missing:raise RuntimeError(f'Final encoding blocked: {len(missing)} missing or invalid 1080p frames; first={missing[:8]}')
 sys.path.insert(0,str(BASE/'_build/field_deps'));import imageio_ffmpeg
 args=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-framerate',str(input_fps),'-i',str(Path(folder)/pattern)]
 if audio:args+=['-i',str(BASE/'audio/09_voice_timed.wav')]
 args+=['-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-r','30','-t','60','-movflags','+faststart']
 if audio:args+=['-c:a','aac','-b:a','192k']
 args+=[str(output)];subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 count,duration=imageio_ffmpeg.count_frames_and_secs(str(output));assert count==1800 and abs(duration-60)<.02,(count,duration)
 reader=imageio_ffmpeg.read_frames(str(output),pix_fmt='rgb24');meta=next(reader);reader.close();assert abs(meta['fps']-30)<.01
 if Path(output).name=='final_video.mp4':assert tuple(meta['size'])==(1080,1920),meta
 (BASE/'reports/09_last_encode_validation.json').write_text(json.dumps({'file':str(output),'frames':count,'duration':duration,'metadata':meta},indent=2));return str(output)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int,default=1800);p.add_argument('--preset',choices=PRESETS,default='FINAL');p.add_argument('--force',action='store_true');p.add_argument('--encode',action='store_true');args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []);render_frames(range(args.start,args.end+1),args.preset,force=args.force)
 if args.encode:encode_video(BASE/'renders/final_frames',BASE/'renders/final_video.mp4')
