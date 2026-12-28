"""Transcribe vo_ketindihan.mp3 with word timestamps (faster-whisper, CPU int8).
Audio is decoded by FFmpeg to mono 16 kHz float32 PCM first (bypasses PyAV on Python 3.14).
Output: postproduction/vo_alignment/whisper_words_raw.json + transcript.txt
Usage: python scripts/transcribe_vo.py [--model medium|small]"""
import json
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIO = ROOT / "vo_ketindihan.mp3"
OUT = ROOT / "postproduction" / "vo_alignment"
OUT.mkdir(parents=True, exist_ok=True)
MODEL = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "medium"

# Vocabulary hint only (Sunda-Indo + names); timings come from the audio.
PROMPT = ("Maneh hudang tengah peuting, awak teu bisa gerak. Ningalian maneh. Ketindihan, eureup-eureup, "
          "Karabasan, Pandafeche, Turki, Italia. Para peneliti nyangka. INNAMAA SYUDUDUU. "
          "Al-qiththatu naa-imatun tahtas-sariir.")


def load_pcm(path):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


def main():
    from faster_whisper import WhisperModel
    audio = load_pcm(AUDIO)
    model = WhisperModel(MODEL, device="cpu", compute_type="int8")
    segs, info = model.transcribe(audio, language="id", word_timestamps=True, vad_filter=False,
                                  initial_prompt=PROMPT, beam_size=5)
    raw = {"source": AUDIO.name, "model": f"faster-whisper {MODEL} int8", "language": "id",
           "duration": round(len(audio) / 16000, 3), "segments": []}
    lines = []
    for s in segs:
        raw["segments"].append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(),
                                "words": [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                                           "prob": round(w.probability, 3)} for w in s.words]})
        lines.append(f"[{s.start:7.2f} - {s.end:7.2f}] {s.text.strip()}")
        print(lines[-1], flush=True)
    (OUT / "whisper_words_raw.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "transcript.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
