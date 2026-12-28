from pathlib import Path
import json,os
import faulthandler
faulthandler.dump_traceback_later(45,repeat=True)
os.environ['OMP_NUM_THREADS']='2'
os.environ['OPENBLAS_NUM_THREADS']='2'
ROOT=Path('D:/Anim/arsip/productions/wireless_story_v001');ROOT.mkdir(parents=True,exist_ok=True)
os.environ['HF_HOME']='D:/Anim/arsip/_build/wireless_huggingface'
os.environ['HF_HUB_DISABLE_XET']='1'
from faster_whisper import WhisperModel
print('Loading local model',flush=True)
model=WhisperModel('small',device='cpu',compute_type='int8',download_root='D:/Anim/arsip/_build/wireless_asr_models',cpu_threads=3,local_files_only=True)
print('Model loaded; decoding audio',flush=True)
import subprocess,numpy as np
pcm=subprocess.check_output(['D:/Anim/arsip/_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe','-v','error','-i','D:/Anim/arsip/reports/wireless_charging_60s/revision_02/Voice Over wireless charger.mp3','-f','f32le','-ac','1','-ar','16000','pipe:1'])
print('PCM decoded',len(pcm),flush=True)
segs,info=model.transcribe(np.frombuffer(pcm,dtype=np.float32),language='id',beam_size=1,word_timestamps=True,initial_prompt='Wireless charging iPhone, kumparan, penyearah, arus bolak-balik, arus searah, medan magnet, MagSafe. Narasi bahasa Indonesia dan Sunda.')
data=[]
for s in segs:
    row=dict(start=s.start,end=s.end,text=s.text,words=[dict(start=w.start,end=w.end,word=w.word,probability=w.probability) for w in s.words])
    data.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
(ROOT/'voice_alignment_asr.json').write_text(json.dumps(dict(language=info.language,duration=info.duration,method='Local faster-whisper small int8; machine alignment, not authoritative transcript. User script remains authoritative.',segments=data),indent=2,ensure_ascii=False),encoding='utf-8')
