"""Encode only completed short QA PNG sequences; retain native-resolution source frames."""
from pathlib import Path
import json,subprocess,csv
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parents[1];FF=B/'_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
def encode(tag,first,last):
 folder=B/'previews/temporal_qa'/tag
 if not all((folder/f'{f:04d}.png').is_file() for f in range(first,last+1)):return False
 out=B/'previews/temporal_qa'/f'{tag}.mp4'
 if out.is_file() and (B/'previews/temporal_qa'/f'{tag}_slow4x.mp4').is_file() and (B/'previews/temporal_qa'/f'{tag}_all_frames.jpg').is_file():return True
 base=[str(FF),'-hide_banner','-loglevel','error','-y','-framerate','30','-start_number',str(first),'-i',str(folder/'%04d.png'),'-frames:v',str(last-first+1),'-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out)];subprocess.run(base,check=True)
 slow=B/'previews/temporal_qa'/f'{tag}_slow4x.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-i',str(out),'-vf','setpts=4*PTS,fps=30,tpad=stop_mode=clone:stop_duration=0.1','-frames:v',str((last-first+1)*4),'-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(slow)],check=True)
 frames=list(range(first,last+1));cols=min(8,len(frames));rows=(len(frames)+cols-1)//cols;sheet=Image.new('RGB',(cols*180,rows*350),(22,25,30));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
 for i,f in enumerate(frames):
  im=Image.open(folder/f'{f:04d}.png').convert('RGB').resize((180,320),Image.Resampling.LANCZOS);x=i%cols*180;y=i//cols*350;sheet.paste(im,(x,y+30));draw.text((x+4,y+5),f'Frame {f}',font=font,fill='white')
 sheet.save(B/'previews/temporal_qa'/f'{tag}_all_frames.jpg',quality=95);return True
if __name__=='__main__':
 plan=json.loads((B/'reports/temporal_qa/test_plan.json').read_text())
 for clip in plan['clips']:
  tag='before_'+clip['id']+'_32';print(tag,encode(tag,clip['start'],clip['end']),flush=True)
