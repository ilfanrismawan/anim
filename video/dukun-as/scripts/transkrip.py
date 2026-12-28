"""Waktu kata dari rekaman VO: python video/dukun-as/scripts/transkrip.py"""
import json, subprocess
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
A = Path(__file__).resolve().parents[1]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(A / "voice over dukun orang hilang.mp3"), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                     capture_output=True, check=True).stdout
au = np.frombuffer(raw, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True)
seg, _ = m.transcribe(au, language="id", word_timestamps=True, condition_on_previous_text=False)
out = [dict(start=round(s.start, 2), end=round(s.end, 2), text=s.text.strip(),
            words=[[round(w.start, 2), round(w.end, 2), w.word.strip(), round(w.probability, 2)] for w in s.words]) for s in seg]
(A / "postproduction/vo_alignment/whisper_words_raw.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for s in out:
    print(f"[{s['start']}-{s['end']}]", " ".join(f"{w[2]}@{w[0]}" for w in s["words"]))
