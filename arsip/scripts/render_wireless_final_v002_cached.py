import bpy, json, sys, time, struct, zlib, hashlib, os, subprocess
from pathlib import Path
P=Path('D:/Anim/arsip/productions/wireless_final_v002');P.mkdir(exist_ok=True)
SRC=Path('D:/Anim/arsip/productions/wireless_story_v002/wireless_story_v002.blend')
PLAN=json.loads(SRC.with_name('shot_plan_v002.json').read_text(encoding='utf8'))
FF='D:/Anim/arsip/_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
def save(n,d):
    tmp=P/(n+'.tmp');tmp.write_text(json.dumps(d,indent=2),encoding='utf8');os.replace(tmp,P/n)
def valid(p):
    try:
        with p.open('rb') as f:
            if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
            while True:
                n,t=struct.unpack('>I4s',f.read(8));d=f.read(n);crc=struct.unpack('>I',f.read(4))[0]
                if len(d)!=n or zlib.crc32(t+d)&0xffffffff!=crc:return False
                if t==b'IHDR' and struct.unpack('>II',d[:8])!=(1080,1920):return False
                if t==b'IEND':return True
    except (OSError,struct.error):return False
bpy.ops.wm.open_mainfile(filepath=str(SRC),load_ui=False,use_scripts=False)
s=bpy.context.scene
assert s.render.engine=='CYCLES' or 'EEVEE' in s.render.engine
assert 'EEVEE' in s.render.engine
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30
s.eevee.taa_render_samples=32;s.eevee.use_raytracing=False;s.render.image_settings.file_format='PNG';s.render.image_settings.compression=15
before=hashlib.sha256(SRC.read_bytes()).hexdigest()
manifest=P/'render_manifest.json'
if manifest.exists():
    assert json.loads(manifest.read_text())['source_sha256']==before,'Source changed: do not mix frame versions'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
selected=[v for v in PLAN['shots'] if not args or v['id'] in args]
started=time.time();new=0;skipped=0
for sh in selected:
    directory=P/'frames'/sh['id'];directory.mkdir(parents=True,exist_ok=True)
    missing=[f for f in range(sh['start_frame'],sh['end_frame']+1) if not valid(directory/f'frame_{f:04d}.png')]
    skipped+=sh['end_frame']-sh['start_frame']+1-len(missing)
    ranges=[]
    for f in missing:
        if ranges and ranges[-1][1]+1==f:ranges[-1][1]=f
        else:ranges.append([f,f])
    last=[time.time()]
    def checkpoint(scene,*unused):
        global new
        f=scene.frame_current;dst=directory/f'frame_{f:04d}.png'
        if not valid(dst):raise RuntimeError('Invalid animation output '+str(dst))
        new+=1;now=time.time()
        save('progress.json',{'shot':sh['id'],'frame':f,'total_frames':2020,'new_frames_this_run':new,'resumed_frames':skipped,'elapsed_seconds':now-started,'last_frame_seconds':now-last[0],'source_sha256':before,'state':'rendering','render_method':'cached animation per contiguous shot range'})
        print('FINAL_V002_CACHED',sh['id'],f,'seconds',round(now-last[0],2),flush=True);last[0]=now
    bpy.app.handlers.render_write.append(checkpoint)
    try:
        for first,last_frame in ranges:
            s.frame_start=first;s.frame_end=last_frame;s.render.filepath=str(directory/'frame_');s.render.use_file_extension=True
            bpy.ops.render.render(animation=True)
    finally:bpy.app.handlers.render_write.remove(checkpoint)
    assert all(valid(directory/f'frame_{f:04d}.png') for f in range(sh['start_frame'],sh['end_frame']+1))
    output=P/'scenes'/f"{sh['id']}.mp4";output.parent.mkdir(exist_ok=True)
    with (P/f"encode_{sh['id']}.log").open('wb') as log:
        subprocess.run([FF,'-y','-framerate','30','-start_number',str(sh['start_frame']),'-i',str(directory/'frame_%04d.png'),'-frames:v',str(sh['end_frame']-sh['start_frame']+1),'-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],stdout=log,stderr=log,check=True)
    save(sh['id']+'_complete.json',{'shot':sh,'video':str(output),'frames_validated':sh['end_frame']-sh['start_frame']+1,'samples':32,'resolution':[1080,1920],'fps':30})
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==before
save('run_complete.json',{'shots_completed':[v['id'] for v in selected],'elapsed_seconds':time.time()-started,'new_frames':new,'resumed_frames':skipped,'source_unchanged':True})
print('FINAL_V002_RUN_COMPLETE',flush=True)
