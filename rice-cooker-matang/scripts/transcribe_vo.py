"""Word-level transcription of the recorded VO (faster-whisper medium int8, CPU). Raw output only; matching to the
script happens in match_vo.py. python transcribe_vo.py "audio/voice over.mp3" postproduction/vo_alignment/whisper_words_raw.json"""
import sys, json, time
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
prompt = ("Rice cooker, magnet, logam khusus, per, mode hangat, gak, beliau. "
          "Setiap hari, rice cooker memasak nasi untuk kita.")
t = time.time()
model = WhisperModel("medium", device="cpu", compute_type="int8")
segs, info = model.transcribe(src, language="id", word_timestamps=True, vad_filter=False, beam_size=5,
                              initial_prompt=prompt, condition_on_previous_text=False)
res = {"source": src.split("/")[-1], "model": "faster-whisper medium int8", "language": info.language,
       "duration": info.duration, "segments": []}
for s in segs:
    res["segments"].append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(),
                            "words": [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                                       "prob": round(w.probability, 3)} for w in (s.words or [])]})
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text.strip()}", flush=True)
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("TRANSCRIBE_DONE", round(time.time() - t, 1), "s", flush=True)
