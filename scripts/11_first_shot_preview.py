"""Encode the completed first shot for early CapCut caption/style verification."""
from pathlib import Path
import json,time,os,subprocess,hashlib
B=Path(__file__).resolve().parents[1];R=B/'reports/11_final';EXPORT=B/'exports/11_final';FF=B/'_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe';ROOT=B/'renders/11_final';source=ROOT/'shot01_32s_0001_0223'
while not (source/'complete.json').is_file():
 if (R/'failure.json').is_file():raise SystemExit('Render failed; preview deferred')
 time.sleep(20)
assert json.loads((source/'complete.json').read_text())['verified_png_count']==223
folder=ROOT/'shot01_frames';folder.mkdir(exist_ok=True)
for frame in range(1,224):
 path=folder/f'{frame:04d}.png'
 if not path.exists():os.link(source/f'{frame:04d}.png',path)
output=EXPORT/'iphone_shot_01.mp4';command=[str(FF),'-hide_banner','-loglevel','error','-y','-framerate','30','-start_number','1','-i',str(folder/'%04d.png'),'-frames:v','223','-an','-c:v','libx264','-preset','medium','-crf','12','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(output)];subprocess.run(command,check=True,creationflags=0x4000)
p=subprocess.run([str(FF),'-hide_banner','-loglevel','error','-i',str(output),'-f','null','-','-progress','pipe:1'],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);progress=dict(line.split('=',1) for line in p.stdout.splitlines() if '=' in line);assert int(progress['frame'])==223 and not p.stderr.strip();metadata={'file':str(output),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'frames':223,'duration_seconds':223/30,'resolution':[1080,1920],'fps':30,'source':'Completed final PNG sequence, no temporary/proxy imagery.'};(EXPORT/'iphone_shot_01.verified.json').write_text(json.dumps(metadata,indent=2));(R/'first_shot_ready.json').write_text(json.dumps(metadata,indent=2))
