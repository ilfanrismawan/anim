"""Create review-only comparisons; original rendered PNGs remain untouched."""
from pathlib import Path
import json,subprocess,importlib.util
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parents[1];ROOT=B/'previews/temporal_qa';FF=B/'_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
def load_encoder():
 sp=importlib.util.spec_from_file_location('qa_encoder',B/'scripts/10_encode_qa_previews.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def comparison(tag,left,right,first,last,labels):
 folder=ROOT/tag;folder.mkdir(exist_ok=True);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
 for f in range(first,last+1):
  panel=Image.new('RGB',(1080,1000),(18,22,27));d=ImageDraw.Draw(panel)
  for i,source in enumerate([left,right]):
   im=Image.open(ROOT/source/f'{f:04d}.png').convert('RGB').resize((540,960),Image.Resampling.LANCZOS);panel.paste(im,(i*540,40));d.text((i*540+10,8),labels[i]+f' / frame {f}',font=font,fill='white')
  panel.save(folder/f'{f:04d}.png')
 load_encoder().encode(tag,first,last)

def native_crop(name,left,right,frame,box,labels):
 images=[Image.open(ROOT/t/f'{frame:04d}.png').convert('RGB').crop(box) for t in [left,right]];w,h=images[0].size;panel=Image.new('RGB',(2*w,h+40),(18,22,27));d=ImageDraw.Draw(panel);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
 for i,im in enumerate(images):panel.paste(im,(i*w,40));d.text((i*w+5,9),labels[i],font=font,fill='white')
 panel.save(ROOT/name)

def main():
 enc=load_encoder();plan=json.loads((B/'reports/temporal_qa/test_plan.json').read_text())
 for c in plan['clips']:assert enc.encode('before_'+c['id']+'_32',c['start'],c['end'])
 assert enc.encode('after_shot04_approach_32',918,933);assert enc.encode('after_shot06_open_64',1269,1276)
 comparison('comparison_field_before_after','before_shot04_approach_32','after_shot04_approach_32',918,933,['Before /32','Field clarity /32'])
 comparison('comparison_ui_32_64','before_shot06_open_32','after_shot06_open_64',1269,1276,['Before /32','After /64'])
 native_crop('field_clarity_native_crop.png','before_shot04_approach_32','after_shot04_approach_32',922,(440,720,820,1140),['Before /32','Clearer field /32'])
 native_crop('ui_noise_native_crop.png','before_shot06_open_32','after_shot06_open_64',1272,(640,850,800,1030),['32 samples','64 samples'])
 tags=['before_'+c['id']+'_32' for c in plan['clips']]+['after_shot04_approach_32','after_shot06_open_64','comparison_field_before_after','comparison_ui_32_64'];validation={}
 for tag in tags:
  path=ROOT/f'{tag}.mp4';r=subprocess.run([str(FF),'-hide_banner','-loglevel','error','-i',str(path),'-f','null','-','-progress','pipe:1'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=True);props={}
  for line in r.stdout.splitlines():
   if '=' in line:k,v=line.split('=',1);props[k]=v
  validation[tag]={'decoded_frames':int(props['frame']),'decoded_end_seconds':int(props.get('out_time_us','0'))/1e6,'decode_errors':r.stderr.strip(),'path':str(path)}
 (B/'reports/temporal_qa/video_decode_validation.json').write_text(json.dumps(validation,indent=2));print(json.dumps(validation,indent=2))
if __name__=='__main__':main()
