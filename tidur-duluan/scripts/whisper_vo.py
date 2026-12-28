"""Whisper word timing for tidur-duluan/voice over.mp3 -> postproduction/vo_alignment/whisper_words_raw.json.
faster-whisper (small, cpu, int8); audio decoded by FFmpeg to 16 kHz mono float32 (no PyAV)."""
import json, pathlib, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
ROOT = pathlib.Path(__file__).resolve().parents[1]
src = ROOT / "voice over.mp3"
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.float32)
model = WhisperModel(sys.argv[1] if len(sys.argv) > 1 else "small", device="cpu", compute_type="int8")
prompt = ("Maneh ulah molor! Yang tidur tiheula, mukanyah dicoret. Asep Stum, Abel Gehu, Jule, spidol, galon, helm, "
          "INNAMAA SYUDUDUU, As-samaku laa yalbasul khuudzah, wallahualam.")
segs, info = model.transcribe(audio, language="id", word_timestamps=True, initial_prompt=prompt, vad_filter=False)
out = []
for s in segs:
    out.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(),
                "words": [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for w in s.words]})
    print(f"{s.start:7.2f}-{s.end:7.2f} {s.text.strip()}", flush=True)
p = ROOT / "postproduction" / "vo_alignment" / "whisper_words_raw.json"
p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("saved", p)
