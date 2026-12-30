import subprocess, numpy as np
from faster_whisper import WhisperModel
b=subprocess.run(["ffmpeg","-v","error","-i","vo.mp3","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
a=np.frombuffer(b,np.float32); m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=4)
for t0,t1 in ((32,38),):
    s,_=m.transcribe(a[int(t0*16000):int(t1*16000)],language="id",word_timestamps=True)
    for g in s: print([(w.word.strip(),round(w.start+t0,2),round(w.end+t0,2)) for w in g.words])
