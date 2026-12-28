from faster_whisper import WhisperModel
import json, pathlib, subprocess
import numpy as np

proj = pathlib.Path(r"D:\Anim\video\anneliese-michel")
audio_path = proj / "audio" / "vo_anneliese.mp3"
out_json = proj / "subtitles" / "vo_anneliese.json"
out_txt = proj / "subtitles" / "vo_segments.txt"

# Decode MP3 via FFmpeg ke PCM float32 mono 16kHz (bypass PyAV)
cmd = [
    "ffmpeg", "-v", "error", "-i", str(audio_path),
    "-f", "f32le", "-ac", "1", "-ar", "16000", "-"
]
pcm = subprocess.run(cmd, capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, dtype=np.float32).copy()
duration = round(len(audio) / 16000, 3)

model = WhisperModel("small", device="cpu", compute_type="int8")
segments, _ = model.transcribe(audio, language="id", word_timestamps=True)

data = {"duration": duration, "segments": []}
lines = []

for seg in segments:
    s, e, t = round(seg.start, 2), round(seg.end, 2), seg.text.strip()
    data["segments"].append({
        "start": round(seg.start, 3),
        "end": round(seg.end, 3),
        "text": t,
        "words": [
            {"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
            for w in (seg.words or [])
        ]
    })
    line = f"[{s:06.2f} -> {e:06.2f}] {t}"
    lines.append(line)
    print(line)

out_json.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
out_txt.write_text("\n".join(lines), encoding="utf-8")
print(f"\nSELESAI | Durasi: {duration} dtk | Total segmen: {len(data['segments'])}")
