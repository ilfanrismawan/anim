"""Encode verified final PNGs into high-quality 1080p30 editing clips and narrated master."""
from pathlib import Path
import json,subprocess,sys,ast,struct,zlib,os,shutil,time
B=Path(__file__).resolve().parents[1];ROOT=B/'renders/11_final';R=B/'reports/11_final';EXPORT=B/'exports/11_final';EXPORT.mkdir(parents=True,exist_ok=True);FF=B/'_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
tree=ast.parse((B/'scripts/09_render_optimized_shots.py').read_text(encoding='utf-8-sig'));fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='valid_png');scope={'struct':struct,'zlib':zlib};exec(compile(ast.Module(body=[fn],type_ignores=[]),'PNG_validator','exec'),scope);valid=scope['valid_png']
plan=json.loads((R/'render_plan.json').read_text());story=json.loads((B/'reports/09_storyboard_timing.json').read_text());lookup={f:Path(p['folder'])/f'{f:04d}.png' for p in plan['parts'] for f in range(p['first'],p['last']+1)};assert len(lookup)==1800 and all(valid(p,1080,1920) for p in lookup.values());encoded=[]
for shot in story['shots']:
 index=shot['index'];first,last=shot['start'],shot['end'];folder=ROOT/f'shot{index:02d}_frames';folder.mkdir(exist_ok=True)
 for frame in range(first,last+1):
  destination=folder/f'{frame:04d}.png'
  if destination.exists():assert valid(destination,1080,1920);continue
  try:os.link(lookup[frame],destination)
  except OSError:shutil.copy2(lookup[frame],destination)
 output=EXPORT/f'iphone_shot_{index:02d}.mp4';cached=EXPORT/f'iphone_shot_{index:02d}.verified.json';command=[str(FF),'-hide_banner','-loglevel','error','-y','-framerate','30','-start_number',str(first),'-i',str(folder/'%04d.png'),'-frames:v',str(last-first+1),'-an','-c:v','libx264','-preset','medium','-crf','12','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(output)];
 if not (output.is_file() and cached.is_file() and json.loads(cached.read_text()).get('frames')==last-first+1):subprocess.run(command,check=True)
 encoded.append({'shot':index,'first':first,'last':last,'frames':last-first+1,'duration_seconds':(last-first+1)/30,'file':str(output)});print('ENCODED_SHOT',index,str(output),flush=True)
concat=EXPORT/'concat_shots.txt';concat.write_text('\n'.join("file '"+x['file'].replace('\\','/')+"'" for x in encoded),encoding='utf-8');silent=EXPORT/'iphone_visual_master.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-c','copy','-movflags','+faststart',str(silent)],check=True);narration=B/'audio/09_voice_timed.wav';master=EXPORT/'iphone_narrated_master.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-i',str(silent),'-i',str(narration),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-t','60','-movflags','+faststart',str(master)],check=True)
verification={}
for file in [Path(x['file']) for x in encoded]+[master]:
 p=subprocess.run([str(FF),'-hide_banner','-loglevel','error','-i',str(file),'-map','0:v:0','-f','null','-','-progress','pipe:1'],check=True,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE);progress=dict(line.split('=',1) for line in p.stdout.splitlines() if '=' in line);verification[file.name]={'decoded_frames':int(progress['frame']),'decode_errors':p.stderr.strip()}
assert verification[master.name]['decoded_frames']==1800
for x in encoded:assert verification[Path(x['file']).name]['decoded_frames']==x['frames']
(R/'encoding_results.json').write_text(json.dumps({'shots':encoded,'visual_master':str(silent),'narrated_master':str(master),'verification':verification,'lossless_source':'All original RGB PNGs retained. MP4 editing files are high-quality CRF12 H.264; video encoding is not mathematically lossless.'},indent=2));(R/'pipeline_complete.json').write_text(json.dumps({'stage':'render_and_encoding_complete','updated_unix':time.time(),'narrated_master':str(master)},indent=2));print('ENCODING_COMPLETE',str(master),flush=True)
