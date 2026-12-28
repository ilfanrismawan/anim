import subprocess
import numpy as np
from faster_whisper import WhisperModel

AUDIO_PATH = r"D:\Anim\video\panggilan-nama\vo_panggilan.mp3"
FPS = 60

# Decode MP3 ke PCM float32 mono 16kHz via FFmpeg (bypass PyAV)
cmd = [
    "ffmpeg", "-i", AUDIO_PATH,
    "-f", "f32le", "-acodec", "pcm_f32le",
    "-ac", "1", "-ar", "16000", "-"
]
raw_audio = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True).stdout
audio = np.frombuffer(raw_audio, dtype=np.float32)

duration = len(audio) / 16000.0
total_frames = int(round(duration * FPS))
print(f"Total Durasi: {duration:.3f}s | Total Frame @60fps: {total_frames}\n")

model = WhisperModel("small", device="cpu", compute_type="int8")
segments, _ = model.transcribe(audio, language="id", word_timestamps=True)

for i, seg in enumerate(segments, 1):
    f_start = int(round(seg.start * FPS))
    f_end = int(round(seg.end * FPS))
    print(f"[{i:02d}] {seg.start:6.3f}s - {seg.end:6.3f}s (F:{f_start:04d}-{f_end:04d}) | {seg.text.strip()}")
