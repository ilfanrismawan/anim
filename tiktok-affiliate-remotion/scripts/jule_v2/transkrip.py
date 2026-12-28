"""Transkripsi rekaman VO asli + waktu per kata -> out/_vo_whisper.json"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg","-v","error","-i","out/jule_v2/voice over.mp3","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
x = np.frombuffer(raw,"<f4").copy()
m = WhisperModel(sys.argv[1] if len(sys.argv)>1 else "medium", device="cpu", compute_type="int8")
seg,_ = m.transcribe(x, language="id", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
  initial_prompt="Jangan pernah maneh scroll tiktok sambil nyemilin ban stum. Jule, Pak Wowo, speaker mesjid, godzilla, smongko, lampu sein, Avatar Aang, markondah, ajeb-ajeb, orowodol, BPJS, Indihome, tiang listrik.")
o=[[w.word.strip(),round(w.start,2),round(w.end,2),round(w.probability,2)] for s in seg for w in s.words]
json.dump(o,open("out/_vo_whisper.json","w"))
print(" ".join(f"{a}[{b}-{c}{'?' if p<.5 else ''}]" for a,b,c,p in o))
