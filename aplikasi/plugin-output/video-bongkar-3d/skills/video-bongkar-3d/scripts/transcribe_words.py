#!/usr/bin/env python3
"""Transkrip VO ke timestamp per kata (faster-whisper).

  pip install faster-whisper
  python transcribe_words.py audio/vo.wav words.json [--model small] [--prompt script.md]

--prompt: berikan naskah agar ejaan istilah (nat, plint, glasir, dll.) lebih akurat.
Setelah itu tetap cek & koreksi words.json secara manual.
"""
import argparse, json
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("audio"); ap.add_argument("out")
ap.add_argument("--model", default="small")
ap.add_argument("--prompt", default=None, help="file teks naskah sebagai initial prompt")
a = ap.parse_args()

prompt = open(a.prompt, encoding="utf-8").read()[:800] if a.prompt else None
model = WhisperModel(a.model, compute_type="int8")
segs, _ = model.transcribe(a.audio, language="id", word_timestamps=True,
                           vad_filter=True, initial_prompt=prompt)
words = []
for s in segs:
    for w in s.words:
        words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
json.dump(words, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(words)} kata -> {a.out}")
