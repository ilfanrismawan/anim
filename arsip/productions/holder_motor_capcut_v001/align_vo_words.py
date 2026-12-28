"""Forced-align the approved narration (per shot, from shot_plan_60fps.json) to the original VO.

Local faster-whisper small int8 alignment of the exact script words inside each shot window
(no transcript regeneration). Output: vo_word_alignment.json with one entry per script word.
Automatic timing; editorial review in CapCut is still expected.
"""
from pathlib import Path
import os, json, re, subprocess
os.environ['OMP_NUM_THREADS'] = '3'
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from faster_whisper.audio import pad_or_trim
import numpy as np

OUT = Path(__file__).parent
PLAN = Path('D:/Anim/arsip/productions/holder_motor_production_v001/shot_plan_60fps.json')
VO = Path('D:/Anim/Voice Over Holder Motor Bisa Merusak Kamera iPhone.mp3')
shots = json.loads(PLAN.read_text(encoding='utf-8'))['shots']
pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(VO), '-f', 'f32le', '-ar', '16000', '-ac', '1', 'pipe:1'])
audio = np.frombuffer(pcm, dtype=np.float32); total = len(audio) / 16000
model = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=3, local_files_only=True,
                     download_root='D:/Anim/arsip/_build/wireless_asr_models')
tok = Tokenizer(model.hf_tokenizer, model.model.is_multilingual, task='transcribe', language='id')
words = []
for s in shots:
    text = ' ' + ' '.join(s['narration'].split())
    left = max(0.0, float(s['start_seconds']) - .25); right = min(total, float(s['end_seconds_exclusive']) + .25)
    chunk = audio[round(left * 16000):round(right * 16000)]
    feats = model.feature_extractor(chunk); frames = feats.shape[-1]
    enc = model.encode(pad_or_trim(feats))
    al = model.find_alignment(tok, [tok.encode(text)], enc, frames)[0]
    assert ''.join(w['word'] for w in al) == text, (s['id'], text)
    pos = []; off = 0
    for w in al:
        pos.append((off, off + len(w['word']), w)); off += len(w['word'])
    for m in re.finditer(r'\S+', text):
        rel = [w for a, b, w in pos if a < m.end() and b > m.start()]
        st = left + min(float(w['start']) for w in rel); en = left + max(float(w['end']) for w in rel)
        words.append({'shot': s['id'], 'text': m.group(), 'start': round(st, 3), 'end': round(max(en, st + .06), 3),
                      'probability': round(min(float(w['probability']) for w in rel), 4)})
    print('ALIGNED', s['id'], len(words), flush=True)
# keep words strictly ordered / non-overlapping
for a, b in zip(words, words[1:]):
    if b['start'] < a['end']: a['end'] = max(a['start'] + .04, b['start'])
(OUT / 'vo_word_alignment.json').write_text(json.dumps({
    'method': 'Local faster-whisper small int8 forced alignment of the shot-plan narration, per shot window +/-0.25 s.',
    'vo': str(VO), 'duration_s': total, 'words': words}, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE', len(words), 'words; low-confidence:', sum(w['probability'] < .2 for w in words))
