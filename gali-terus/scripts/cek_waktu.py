"""Pembanding: transkrip ulang potongan sekitar tiap punchline dengan model lain."""
import subprocess, sys, numpy as np
from faster_whisper import WhisperModel
R=__file__.rsplit("scripts",1)[0]
raw=subprocess.run(["ffmpeg","-v","error","-i",R+"dark joke.mp3","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
a=np.frombuffer(raw,np.float32)
K=dict(galian=(5.7,8.4),loak=(17.2,20.3),makam=(27.4,31.0),lemari=(35.4,38.3),bayi=(43.8,46.7),napas=(56.7,59.35),kopi=(67.9,69.8),makan=(76.2,79.2),hutan=(84.1,88.3))
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8",cpu_threads=3)
for k in (sys.argv[2:] or K):
    s,e=K[k]; x=np.concatenate([np.zeros(4800,np.float32),a[int(s*16000):int(e*16000)],np.zeros(4800,np.float32)])
    g,_=m.transcribe(x,language="id",word_timestamps=True,beam_size=3)
    print(sys.argv[1],k,*[f"{w.word.strip()}@{w.start-.3+s:.2f}({w.probability:.1f})" for q in g for w in q.words],flush=True)
