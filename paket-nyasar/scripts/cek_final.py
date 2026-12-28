"""Cek MP4 per shot (ukuran, fps, frame) + lembar kontak dengan subtitle (hanya gambar uji) -> qa/final_*.png"""
import json,subprocess,shutil
from concurrent.futures import ThreadPoolExecutor as TP
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];S=json.loads((R/'scripts/shot.json').read_text());q=R/'qa/tmp';shutil.rmtree(q,ignore_errors=True);q.mkdir(parents=True)
HO=R/'postproduction/capcut_handoff'
def satu(s):
    f=R/'renders/final'/f"{s['id']}.mp4";p=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate,nb_frames,pix_fmt','-of','json',str(f)],capture_output=True,text=True).stdout)['streams'][0]
    salah=[] if (p['width'],p['height'],p['r_frame_rate'],int(p['nb_frames']),p['pix_fmt'])==(1080,1920,'60/1',s['n'],'yuv420p') else [p]
    d=s['n']/60
    for i,k in enumerate((.3,.85)):
        t=d*k;subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.3f}','-copyts','-i',str(f),'-vf',f"setpts=PTS+{s['a']}/TB,ass=subtitle_paketnyasar.ass,scale=270:480",'-frames:v','1',str(q/f"{s['id']}_{i}.png")],cwd=HO)
    return s['id'],salah
with TP(3) as e:H=list(e.map(satu,S))
print('shot:',len(H),'frame:',sum(s['n'] for s in S),'bermasalah:',[h for h in H if h[1]])
F=[q/f"{s['id']}_{i}.png" for s in S for i in (0,1)]
for k in range(0,len(F),24):
    im=Image.new('RGB',(8*275,3*485))
    for i,p in enumerate(F[k:k+24]):im.paste(Image.open(p),(i%8*275,i//8*485))
    im.save(R/f'qa/final_{k//24+1}.png')
