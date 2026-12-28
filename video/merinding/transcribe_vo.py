import json
import subprocess
import numpy as np
from pathlib import Path
from faster_whisper import WhisperModel

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
AUDIO_PATH = PROJECT_DIR / "vo_merinding.mp3"
OUT_JSON = PROJECT_DIR / "vo_transcript.json"
OUT_TXT = PROJECT_DIR / "vo_segments.txt"

def get_duration(path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ]
    return float(subprocess.check_output(cmd).decode().strip())

def decode_audio_ffmpeg(path: Path) -> np.ndarray:
    cmd = [
        "ffmpeg", "-nostdin", "-threads", "0",
        "-i", str(path),
        "-f", "f32le", "-ac", "1", "-acodec", "pcm_f32le", "-ar", "16000", "-"
    ]
    raw = subprocess.check_output(cmd, stderr=subprocess.DEVNULL)
    return np.frombuffer(raw, np.float32)

def main():
    if not AUDIO_PATH.exists():
        raise FileNotFoundError(f"File VO tidak ditemukan: {AUDIO_PATH}")

    duration = get_duration(AUDIO_PATH)
    total_frames = int(round(duration * 60))
    print(f"Durasi VO : {duration:.3f} detik ({total_frames} frames @ 60 fps)")

    audio = decode_audio_ffmpeg(AUDIO_PATH)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio, language="id", word_timestamps=True)

    seg_list = []
    lines = [f"TOTAL_DURATION: {duration:.3f}s | TOTAL_FRAMES_60FPS: {total_frames}\n"]

    for i, seg in enumerate(segments, 1):
        start_f = int(round(seg.start * 60))
        end_f = int(round(seg.end * 60))
        words = [
            {"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
            for w in (seg.words or [])
        ]
        seg_list.append({
            "id": i,
            "start": round(seg.start, 3),
            "end": round(seg.end, 3),
            "start_frame": start_f,
            "end_frame": end_f,
            "text": seg.text.strip(),
            "words": words
        })
        line = f"[{i:02d}] {seg.start:6.2f}s - {seg.end:6.2f}s (F{start_f:04d}-F{end_f:04d}) | {seg.text.strip()}"
        print(line)
        lines.append(line)

    OUT_JSON.write_text(json.dumps({"duration": duration, "fps": 60, "total_frames": total_frames, "segments": seg_list}, indent=2, ensure_ascii=False), encoding="utf-8")
    OUT_TXT.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSelesai! Tersimpan di:\n- {OUT_JSON}\n- {OUT_TXT}")

if __name__ == "__main__":
    main()
