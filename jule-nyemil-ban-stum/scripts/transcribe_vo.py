"""Decode voice over.mp3 via FFmpeg to 16kHz float32 PCM and transcribe with faster-whisper."""
import json
import pathlib
import subprocess
import numpy as np
from faster_whisper import WhisperModel

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIO = ROOT / "voice over.mp3"
OUT = ROOT / "postproduction" / "vo_alignment"
OUT.mkdir(parents=True, exist_ok=True)


def decode_ffmpeg_f32(path: pathlib.Path) -> np.ndarray:
    cmd = [
        "ffmpeg", "-nostdin", "-threads", "0", "-i", str(path),
        "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", "16000", "-"
    ]
    proc = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(proc.stdout, dtype=np.float32)


def main():
    pcm = decode_ffmpeg_f32(AUDIO)
    duration = round(len(pcm) / 16000.0, 3)
    model = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, info = model.transcribe(
        pcm,
        language="id",
        word_timestamps=True,
        vad_filter=False, initial_prompt="Jangan pernah maneh scroll tiktok sambil nyemilin ban stum. Jule, Pak Wowo, speaker masjid, Iron Man, Godzilla, abang Kusmongko, lampu sein, Avatar, Markondah, ajeb-ajeb, Orowodol, BPJS, IndiHome, tiang listrik.",
        condition_on_previous_text=False,
        beam_size=5,
    )
    raw = {
        "source": AUDIO.name,
        "model": "faster-whisper small int8, ffmpeg f32le 16kHz, prompt naskah",
        "language": "id",
        "duration": duration,
        "segments": [],
        "words": [],
    }
    for s in segs:
        raw["segments"].append({
            "start": round(s.start, 3),
            "end": round(s.end, 3),
            "text": s.text.strip(),
        })
        for w in s.words:
            raw["words"].append({
                "word": w.word.strip(),
                "start": round(w.start, 3),
                "end": round(w.end, 3),
                "prob": round(w.probability, 3),
            })
    out_file = OUT / "whisper_words_raw.json"
    out_file.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Duration: {duration}s | Segments: {len(raw['segments'])} | Words: {len(raw['words'])}")
    for seg in raw["segments"]:
        print(f"[{seg['start']:06.2f} -> {seg['end']:06.2f}] {seg['text']}")


if __name__ == "__main__":
    main()
