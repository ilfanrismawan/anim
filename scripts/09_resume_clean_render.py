"""Durable supervisor for the explicitly requested full clean render, with live status."""
from pathlib import Path
import subprocess,json,time,os,struct,hashlib,sys
BASE=Path(__file__).resolve().parents[1]
BLENDER=Path('C:/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe')
STATUS=BASE/'reports/09_final_render_status.json';LOG=BASE/'renders/09_final_render.log'
def count_frames():
 result=[]
 for p in (BASE/'renders/final_frames').glob('touchscreen_*.png'):
  try:
   with p.open('rb') as f:h=f.read(24)
   if h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24])==(1080,1920):result.append(int(p.stem.split('_')[-1]))
  except (OSError,ValueError,struct.error):pass
 return sorted(result)
def write(d):
 tmp=STATUS.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2));tmp.replace(STATUS)
def main():
 if STATUS.exists():
  previous=json.loads(STATUS.read_text());pid=previous.get('blender_pid')
  if previous.get('state')=='rendering' and pid:
   live=subprocess.run(['tasklist','/FI',f'PID eq {int(pid)}','/FO','CSV','/NH'],capture_output=True,text=True)
   if 'blender.exe' in live.stdout.lower():raise RuntimeError('A clean final render is already active; do not start a duplicate worker.')
 scene=BASE/'scenes/09_final_animation_clean.blend';script=BASE/'scripts/09_render_final.py';start=time.time();state={'state':'starting','supervisor_pid':os.getpid(),'scene':str(scene),'scene_sha256':hashlib.sha256(scene.read_bytes()).hexdigest(),'overlay_enabled':False,'expected_frames':1800,'resolution':[1080,1920],'fps':30,'frame_directory':'renders/final_frames','log':str(LOG),'output':'renders/final_video.mp4','started_unix':start}
 command=[str(BLENDER),'-b',str(scene),'--python',str(script),'--','--start','1','--end','1800','--preset','FINAL','--encode'];state['command']=command
 with LOG.open('w') as log:
  process=subprocess.Popen(command,cwd=str(BASE),stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));state['blender_pid']=process.pid;state['state']='rendering';write(state)
  while process.poll() is None:
   frames=count_frames();state.update(completed_frames=len(frames),latest_frame=max(frames) if frames else None,elapsed_seconds=round(time.time()-start),updated_unix=time.time());write(state);time.sleep(20)
  state['process_exit_code']=process.returncode;frames=count_frames();state.update(completed_frames=len(frames),elapsed_seconds=round(time.time()-start),updated_unix=time.time())
  if len(frames)==1800 and (BASE/'renders/final_video.mp4').is_file() and (BASE/'reports/09_last_encode_validation.json').is_file():
   verify=json.loads((BASE/'reports/09_last_encode_validation.json').read_text());state['encode_validation']=verify;state['state']='completed' if verify['frames']==1800 and tuple(verify['metadata']['size'])==(1080,1920) else 'validation_failed'
  else:state['state']='stopped_incomplete';state['error_log_tail']=LOG.read_text(errors='replace')[-5000:]
  write(state)
 if state['state']=='completed':
  with (BASE/'reports/09_clean_final_validation.log').open('w') as out:subprocess.run([str(BLENDER),'-b',str(scene),'--python',str(BASE/'scripts/09_validate_final.py'),'--','--outputs'],cwd=str(BASE),stdout=out,stderr=subprocess.STDOUT)
  mf=BASE/'asset_manifest.json';m=json.loads(mf.read_text());entry=m['final_production'];entry['status']='Clean 1080p final video rendered and encode-validated; see final render status and validation report.';entry['final_output'].update(completed=True,genuine_1080p_frame_count=1800,pending=None);entry['final_output']['clean_scene']='scenes/09_final_animation_clean.blend';mf.write_text(json.dumps(m,indent=2))
if __name__=='__main__':main()
