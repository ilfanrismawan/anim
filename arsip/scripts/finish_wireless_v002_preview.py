from pathlib import Path
import json, subprocess, bisect
from PIL import Image

P=Path('D:/Anim/arsip/productions/wireless_story_v002')
FF='D:/Anim/arsip/_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
VO='D:/Anim/arsip/reports/wireless_charging_60s/revision_02/Voice Over wireless charger.mp3'
render=json.loads((P/'render_full.json').read_text())
frames=render['frames']
for f in frames:
    path=P/'preview_frames'/f'frame_{f:04d}.png'
    with Image.open(path) as im:
        assert im.size==(360,640), (path, im.size)
        im.verify()
out=P/'wireless_story_v002_preview_with_VO.mp4'
cmd=[FF,'-y','-f','rawvideo','-pixel_format','rgb24','-video_size','360x640','-framerate','30','-i','pipe:0','-i',VO,'-map','0:v:0','-map','1:a:0','-frames:v','2020','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(out)]
with (P/'preview_encode.log').open('wb') as log:
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=log,stderr=log)
    last=None
    for f in range(1,2021):
        src=frames[bisect.bisect_right(frames,f)-1]
        if src!=last:
            with Image.open(P/'preview_frames'/f'frame_{src:04d}.png') as im: data=im.convert('RGB').tobytes()
            last=src
        proc.stdin.write(data)
    proc.stdin.close();assert proc.wait()==0
probe=subprocess.run([FF,'-v','info','-i',str(out),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True,text=True)
assert probe.returncode==0
(P/'preview_decode_validation.log').write_text(probe.stderr)
report={'preview':str(out),'png_frames_verified':len(frames),'timeline_frames':2020,'fps':30,'duration_seconds':2020/30,'visual_sampling_fps':10,'dimensions':[360,640],'samples':8,'audio':'Original VO, unretimed','full_decode_passed':True,'final_rendered':False,'status':'Technical preview complete; editorial review pending'}
(P/'preview_validation.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
