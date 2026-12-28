"""Transkripsi VO -> timestamp kata (faster-whisper, dekode lewat FFmpeg)."""
import json, subprocess, numpy as np
from pathlib import Path
from faster_whisper import WhisperModel
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/"mie-ayam"/"voice over mie ayam.mp3"
raw=subprocess.run(["ffmpeg","-v","error","-i",str(SRC),"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
segs,_=WhisperModel("small",device="cpu",compute_type="int8").transcribe(np.frombuffer(raw,np.float32),language="id",word_timestamps=True)
out=[{"start":round(s.start,2),"end":round(s.end,2),"text":s.text.strip(),"words":[[round(w.start,2),round(w.end,2),w.word.strip()] for w in s.words]} for s in segs]
(Path(__file__).resolve().parents[1]/"audio"/"vo_words.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
for s in out: print(s["start"],s["end"],s["text"])
