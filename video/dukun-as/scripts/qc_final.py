"""python scripts/qc_final.py S01 S03 ... : 4 gambar per MP4 renders/baru -> qa/final_<shot pertama>.png"""
import sys,subprocess,json
from PIL import Image,ImageDraw
W={s['shot']:s['frame_end']-s['frame_start']+1 for s in json.load(open('shot_timing.json',encoding='utf8'))}; S=sys.argv[1:]; K=max(1,min(2,len(S))); g=Image.new('RGB',(K*4*240,-(-len(S)//K)*427))
for i,s in enumerate(S):
    n=W[s]; sel='+'.join(f'eq(n\\,{int(n*q)})' for q in(.02,.35,.65,.97))
    b=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',f'renders/baru/{s}.mp4','-vf',f"select={sel},scale=240:427",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    for k in range(len(b)//(240*427*3)):
        a=Image.frombytes('RGB',(240,427),b[k*307440:(k+1)*307440]); ImageDraw.Draw(a).text((4,3),s,fill='yellow'); g.paste(a,((i%K*4+k)*240,i//K*427))
assert g.getbbox(), 'lembar kosong'; g.save(f'qa/final_{S[0]}.png'); print(len(S),g.size)
