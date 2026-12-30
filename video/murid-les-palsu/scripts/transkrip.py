"""Transkrip VO per kata dengan faster-whisper (dekode lewat FFmpeg)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
P = Path(__file__).resolve().parents[1]
VO = P.parents[1] / "Assets/murid-les-palsu/vo/vo_murid_les_palsu.mp3"
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(VO), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy()
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=6)
seg, _ = m.transcribe(a, language="id", word_timestamps=True, beam_size=5, condition_on_previous_text=False, vad_filter=False)
w = []
for s in seg:
    print(f"{s.start:.2f}-{s.end:.2f} {s.text}", flush=True)
    w += [dict(start=round(x.start, 3), end=round(x.end, 3), word=x.word.strip(), p=round(x.probability, 2)) for x in s.words]
(P / "postproduction/vo_alignment/whisper_words_raw.json").write_text(json.dumps(dict(durasi=len(a) / 16000, kata=w), ensure_ascii=False, indent=1), encoding="utf-8")
