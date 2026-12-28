"""Waktu per kata dari VO -> postproduction/kata_whisper.json"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
R = Path(__file__).resolve().parents[1]
raw = subprocess.run(["ffmpeg","-v","error","-i",str(R/"vo.mp3"),"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
a = np.frombuffer(raw, np.float32)
m = WhisperModel(sys.argv[1] if len(sys.argv)>1 else "small", device="cpu", compute_type="int8", cpu_threads=4)
seg,_ = m.transcribe(a, language="id", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
out=[]
for s in seg:
    print(f"[{s.start:.2f}-{s.end:.2f}] "+" ".join(f"{w.word.strip()}@{w.start:.2f}" for w in s.words))
    out += [dict(kata=w.word.strip(),mulai=round(w.start,3),selesai=round(w.end,3),p=round(w.probability,2)) for w in s.words]
(R/f"postproduction/kata_whisper{sys.argv[2] if len(sys.argv)>2 else str()}.json").write_text(json.dumps(dict(durasi=len(a)/16000,kata=out),ensure_ascii=False,indent=1),encoding="utf-8")
print("durasi",len(a)/16000)
