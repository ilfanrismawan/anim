import os
import subprocess
import numpy as np
from faster_whisper import WhisperModel

AUDIO_PATH = r"D:\Anim\video\hypnic-jerk\vo_hypnic.mp3"
OUT_TXT = r"D:\Anim\video\hypnic-jerk\vo_timestamps.txt"
FPS = 60

def decode_audio_ffmpeg(path, sr=16000):
    cmd = [
        "ffmpeg", "-nostdin", "-threads", "0",
        "-i", path,
        "-f", "f32le", "-ac", "1", "-acodec", "pcm_f32le", "-ar", str(sr), "-"
    ]
    out = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32)

def main():
    if not os.path.exists(AUDIO_PATH):
        raise FileNotFoundError(f"File tidak ditemukan: {AUDIO_PATH}")

    print("1. Mendekode MP3 via FFmpeg...")
    audio = decode_audio_ffmpeg(AUDIO_PATH)
    total_dur = len(audio) / 16000.0
    total_frames = int(round(total_dur * FPS))

    print("2. Memuat model faster-whisper (small, cpu, int8)...")
    model = WhisperModel("small", device="cpu", compute_type="int8")

    print("3. Menjalankan transkripsi...")
    segments, info = model.transcribe(audio, language="id", word_timestamps=True)

    lines = [
        f"Total Durasi : {total_dur:.3f} detik",
        f"Total Frame  : {total_frames} frames (@{FPS} fps)",
        "-" * 60
    ]

    for i, seg in enumerate(segments, 1):
        f_start = int(round(seg.start * FPS))
        f_end = int(round(seg.end * FPS))
        line = f"[{i:02d}] {seg.start:6.2f}s - {seg.end:6.2f}s (f{f_start:04d}-f{f_end:04d}) | {seg.text.strip()}"
        print(line)
        lines.append(line)

    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("-" * 60)
    print(f"Total Durasi: {total_dur:.3f}s ({total_frames} frames @60fps)")
    print(f"Tersimpan di: {OUT_TXT}")

if __name__ == "__main__":
    main()