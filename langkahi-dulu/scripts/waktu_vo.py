"""Waktu per kata dari vo.mp3: Whisper medium, awal kata sesudah jeda digeser ke ujung hening (silencedetect)."""
import json, re, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[1]
DUR = 73.9527
SAMA = {'5':'lima','1':'satu','catering':'katering','malam':'malem','pakai':'pake','kanibal':'kanibul'}
def norm_kata(w):
    w = re.sub(r'[^\w]', '', w.lower()); return SAMA.get(w, w)
def kata():
    K = json.loads((R/'postproduction/kata_whisper.json').read_text(encoding='utf-8'))['kata']
    out = []
    for k in K:
        if k['kata'].startswith('-'):                       # "bun" + "-bun"
            out[-1]['kata'] += k['kata'][1:]; out[-1]['selesai'] = k['selesai']
        else: out.append(dict(k))
    log = subprocess.run(['ffmpeg','-hide_banner','-i',str(R/'vo.mp3'),'-af','silencedetect=noise=-35dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    A = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]; B = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    for a, b in zip(A, B):
        i = min(range(len(out)), key=lambda i: abs(out[i]['mulai']-b))
        if i and abs(out[i]['mulai']-b) < .3:
            out[i]['mulai'] = round(b, 3); out[i-1]['selesai'] = round(min(out[i-1]['selesai'], a+.05), 3)
    for p, q in zip(out, out[1:]):
        p['selesai'] = min(p['selesai'], q['mulai']); assert p['mulai'] < p['selesai'], (p, q)
    return out
