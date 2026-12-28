from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,subprocess,csv
P=Path('D:/Anim/arsip/productions/wireless_story_v001');FX='D:/Anim/arsip/_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
UI=Path('D:/Anim/Assets/WirelessChargingUI/overlays');REV=Path('D:/Anim/arsip/reports/wireless_charging_60s/revision_02')
timeline=json.loads((P/'timeline.json').read_text(encoding='utf8'));shots=timeline['shots']
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',12);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',10)
titlefont=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',14)
labels=json.loads((UI.parent/'labels.json').read_text(encoding='utf8'))['labels']
def scene(f):return next((i,s) for i,s in enumerate(shots) if s['start_frame']<=f<=s['end_frame'])
def overlay(src,f):
    im=Image.open(src).convert('RGBA');i,s=scene(f);w,h=im.size
    card=Image.open(UI/(s['id']+'_label.png')).convert('RGBA');card.thumbnail((w,107));im.alpha_composite(card,(0,h-146))
    d=ImageDraw.Draw(im)
    # Reuse the existing card, adapting its type size for the low-resolution review copy.
    top=h-146+17
    d.rectangle((42,top+2,294,top+70),fill=(15,32,46,255))
    if labels[i]['conceptual']:d.text((50,top+5),'ILUSTRASI KONSEP',font=small,fill=(131,227,206))
    d.text((50,top+20),labels[i]['title'],font=titlefont,fill=(243,248,250))
    words=labels[i]['subtitle'].split();lines=['']
    for word in words:
        test=(lines[-1]+' '+word).strip()
        if d.textlength(test,font=small)>235:lines.append(word)
        else:lines[-1]=test
    for j,line in enumerate(lines):d.text((50,top+43+12*j),line,font=small,fill=(200,221,228))
    d.rounded_rectangle((13,20,w-13,49),radius=9,fill=(8,21,35,230));d.text((24,27),'WIRELESS CHARGING  /  '+s['id'],font=font,fill=(207,241,245))
    if 2<=i<=7:
        d.text((22,h-42),'Ilustrasi konsep | gerak bukan frekuensi nyata',font=small,fill=(220,234,240))
    if i in [0,8] and (f>=115 or i==8):
        badge=Image.open(UI/'charging_status.png').convert('RGBA');badge.thumbnail((220,55));im.alpha_composite(badge,(70,65))
    return im.convert('RGB')
def encode(folder,output,withaudio=True):
    frames=sorted(folder.glob('frame_*.png'));assert frames
    nums=[int(p.stem.split('_')[-1]) for p in frames];outdir=P/(folder.name+'_composited');outdir.mkdir(exist_ok=True)
    entries=[]
    for n,src in zip(nums,frames):
        dst=outdir/src.name;overlay(src,n).save(dst);entries.append(dst)
    end=2021 if withaudio else nums[-1]+5
    concat=P/(folder.name+'_concat.txt')
    lines=[]
    for j,(n,p) in enumerate(zip(nums,entries)):
        count=(nums[j+1] if j+1<len(nums) else end)-n
        lines.extend(["file '"+p.as_posix()+"'"]*count)
    concat.write_text('\n'.join(lines),encoding='utf8')
    cmd=[FX,'-y','-v','error','-r','30','-f','concat','-safe','0','-i',str(concat)]
    if withaudio:cmd+=['-i',str(REV/'Voice Over wireless charger.mp3')]
    cmd+=['-map','0:v:0']
    if withaudio:cmd+=['-map','1:a:0','-c:a','aac','-b:a','160k']
    cmd+=['-vf','fps=30','-frames:v',str(2020 if withaudio else end-nums[0]),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(output)]
    subprocess.run(cmd,check=True)
    return nums
import sys
mode=sys.argv[1] if len(sys.argv)>1 else 'full'
if mode=='motion':
    encode(P/'motion',P/'motion_test.mp4',False)
else:
    expected=sorted(set(range(1,2021,5))|{s['start_frame'] for s in shots})
    actual=sorted(int(p.stem.split('_')[-1]) for p in (P/'frames').glob('frame_*.png'))
    assert actual==expected, 'Preview frame sequence incomplete'
    nums=encode(P/'frames',P/'wireless_story_preview_360x640.mp4')
    board=Image.new('RGB',(1080,1920))
    for i,s in enumerate(shots):
        n=min(nums,key=lambda n:abs(n-(s['start_frame']+s['end_frame'])/2));board.paste(overlay(P/'frames'/f'frame_{n:04d}.png',n),((i%3)*360,(i//3)*640))
    board.save(P/'preview_storyboard.jpg',quality=92)
    with (P/'edit_decisions.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=['id','title','start_frame','end_frame','start_seconds','end_seconds','narration']);writer.writeheader();writer.writerows({k:s[k] for k in writer.fieldnames} for s in shots)
    # Decode every output frame. FFmpeg reports actual encoded stream metadata to the log.
    r=subprocess.run([FX,'-v','info','-i',str(P/'wireless_story_preview_360x640.mp4'),'-f','null','-'],capture_output=True,text=True)
    (P/'preview_decode_check.log').write_text(r.stderr,encoding='utf8');assert r.returncode==0
    import re
    decoded=re.findall(r'frame=\s*(\d+)',r.stderr)
    assert decoded and int(decoded[-1])==2020, 'Encoded frame count mismatch'
    report={'video':str(P/'wireless_story_preview_360x640.mp4'),'dimensions':[360,640],'container_fps':30,'timeline_frames':2020,'visual_samples':len(nums),'visual_sampling_fps':6,'duration_seconds':2020/30,'voice_original_speed':True,'full_decode_passed':r.returncode==0,'final_rendered':False}
    (P/'preview_validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('ENCODE_COMPLETE',mode,flush=True)
