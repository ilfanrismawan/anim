"""VO -> audio/vo_words.json (waktu per kata)."""
import json, subprocess
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
P = Path(__file__).resolve().parent.parent
raw = subprocess.run(["ffmpeg","-v","error","-i",str(P/"voice over.mp3"),"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
x = np.frombuffer(raw, "<f4").copy()
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=3)
seg,_ = m.transcribe(x, language="id", word_timestamps=True, beam_size=2, condition_on_previous_text=False,
  initial_prompt="Jule nyemil batu nisan, beuteungnyah, saeutik, babangusnyah, siga marmer, Wilujeung Enjing Kamari, kipas angin scroll Tiktok, nasi kuning, sein motor, aquarium, Lumut Julid, duyung dugong.")
S=[{"start":round(s.start,2),"end":round(s.end,2),"text":s.text.strip(),"words":[[w.word.strip(),round(w.start,2),round(w.end,2)] for w in s.words]} for s in seg]
json.dump(S,open(P/"audio/vo_words.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for s in S: print(s["start"],s["end"],s["text"])
