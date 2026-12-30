"""Waktu kata dari VO final (dua potongan supaya bagian akhir tidak terpotong)."""
import json,subprocess,sys,numpy as np
from pathlib import Path
from faster_whisper import WhisperModel
P=Path(__file__).resolve().parents[1]; s,e=float(sys.argv[1]),float(sys.argv[2])
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(s),"-t",str(e-s),"-i",str(P/"voice over.mp3"),"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=2)
W=[[w.word.strip(),round(w.start+s,2),round(w.end+s,2)] for g in m.transcribe(a,language="id",word_timestamps=True)[0] for w in g.words]
(P/f"timing/kata_{int(s)}.json").write_text(json.dumps(W,ensure_ascii=False),encoding="utf8")
