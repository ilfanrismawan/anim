"""Step 1: raw faster-whisper transcript of voice over.mp3 (word timestamps). Caches whisper_words_raw.json."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIO = ROOT / "voice over.mp3"
OUT = ROOT / "postproduction" / "vo_alignment"; OUT.mkdir(parents=True, exist_ok=True)
from faster_whisper import WhisperModel
model = WhisperModel("medium", device="cpu", compute_type="int8")
prompt = ("Bayangin, awak maneh leumpang sorangan, tapi lain maneh nu ngatur. Semut zombie, jamur, hutan tropis, "
          "sempoyongan, penggaris, tulang daun, rahangnya kekunci, otot, otak, INNAMMAA SYUDUDUU, spora, sireum.")
segs, info = model.transcribe(str(AUDIO), language="id", word_timestamps=True, vad_filter=False, initial_prompt=prompt, beam_size=5)
raw = {"source": AUDIO.name, "model": "faster-whisper medium int8", "language": "id", "duration": round(info.duration, 3), "segments": [], "words": []}
for s in segs:
    raw["segments"].append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
    for w in s.words:
        raw["words"].append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "prob": round(w.probability, 3)})
(OUT / "whisper_words_raw.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
for s in raw["segments"]: print(f'{s["start"]:6.2f}-{s["end"]:6.2f}  {s["text"]}')
