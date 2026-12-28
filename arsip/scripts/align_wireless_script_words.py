from pathlib import Path
import os,json,re,subprocess
os.environ['OMP_NUM_THREADS']='2';os.environ['OPENBLAS_NUM_THREADS']='2'
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from faster_whisper.audio import pad_or_trim
import numpy as np
P=Path('D:/Anim/arsip/productions/capcut_wireless_edit_v001');S=Path('D:/Anim/arsip/productions/wireless_story_v001');F=Path('D:/Anim/arsip/productions/wireless_final_v001')
captions=json.loads((F/'CapCut_Editing_Package/03_Subtitles/captions.json').read_text(encoding='utf8'))
texts=[c['text'].replace('Penyearah','Penye-arah') for c in captions]
original=Path('D:/Anim/arsip/reports/wireless_charging_60s/revision_02/NASKAH_PENGGUNA.txt').read_text(encoding='utf8')
assert ' '.join(original.split())==' '.join(' '.join(texts).split())
ff='D:/Anim/arsip/_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
pcm=subprocess.check_output([ff,'-v','error','-i',str(F/'CapCut_Editing_Package/02_Audio_VO/Voice Over wireless charger.mp3'),'-f','f32le','-ar','16000','-ac','1','pipe:1'])
audio=np.frombuffer(pcm,dtype=np.float32)
model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3,local_files_only=True,download_root='D:/Anim/arsip/_build/wireless_asr_models')
tok=Tokenizer(model.hf_tokenizer,model.model.is_multilingual,task='transcribe',language='id')
out=[];raw=[];issues=[]
for first,last,left,right in [(0,10,0,23.6),(10,18,23.6,47.66),(18,26,47.66,len(audio)/16000)]:
    text=' '+' '.join(texts[first:last]);chunk=audio[round(left*16000):round(right*16000)]
    features=model.feature_extractor(chunk);frames=features.shape[-1]
    encoded=model.encode(pad_or_trim(features))
    alignment=model.find_alignment(tok,[tok.encode(text)],encoded,frames)[0]
    reconstructed=''.join(w['word'] for w in alignment)
    assert reconstructed==text,(repr(reconstructed),repr(text))
    positions=[];offset=0
    for w in alignment:
        n=len(w['word']);positions.append((offset,offset+n,w));offset+=n
        raw.append({**{k:float(w[k])+left for k in ['start','end']},'word':w['word'],'probability':float(w['probability'])})
    for match in re.finditer(r'\S+',text):
        relevant=[w for a,b,w in positions if a<match.end() and b>match.start()]
        start=left+min(float(w['start']) for w in relevant);end=left+max(float(w['end']) for w in relevant)
        row={'text':match.group(),'start':round(start,3),'end':round(end,3),'probability':round(min(float(w['probability']) for w in relevant),4)}
        if end<=start:issues.append(row)
        out.append(row)
    print('FORCED_ALIGNMENT_CHUNK',first,last,len(out),flush=True)
assert [w['text'] for w in out]==original.split()
(P/'script_word_alignment_raw.json').write_text(json.dumps({'method':'Local Whisper small int8 forced alignment of the exact approved script; no transcript regeneration and no equal-duration guessing. Automatic timing requires editorial review.','words':out,'token_words':raw,'zero_duration_words':issues},indent=2,ensure_ascii=False),encoding='utf8')
print('WORD_ALIGNMENT_COMPLETE',len(out),'zero_duration',len(issues),flush=True)
