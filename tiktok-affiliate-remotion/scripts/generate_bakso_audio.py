import asyncio
import json
import math
import os
import struct
import subprocess
import wave
import edge_tts

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "public", "audio-bakso")
os.makedirs(OUT_DIR, exist_ok=True)

LINES = [
    ("b1", "Kalau kamu bangun tidur terus jadi bakso, jangan panik."),
    ("b2", "Gelinding aja ke arah matahari."),
    ("b3", "Di sana ada bebek terbang ambil bola, tapi bolanya ternyata telur dadar punya Pak RT."),
    ("b4", "Nah, Pak RT marah, terus berubah jadi kipas angin."),
    ("b5", "Muternya ke kiri, padahal hari ini hari Rabu."),
    ("b6", "Makanya jangan pernah nyimpen sendal di dalam sayur asem."),
    ("b7", "Nanti sendalnya belajar naik sepeda, terus daftar jadi tukang parkir di bulan."),
    ("b8", "Ibu-ibu komplek udah tahu ini dari dulu."),
    ("b9", "Makanya mereka nyapu halaman pake mi instan."),
    ("b10", "Jadi intinya, kalau grimis, perlu kulkas."),
    ("b11", "Sampai jumpa minggu kemarin!"),
]


def get_duration(path: str) -> float:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def write_wav(path: str, samples: list[float], sample_rate: int = 44100):
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for s in samples:
            clamped = max(-1.0, min(1.0, s))
            frames += struct.pack("<h", int(clamped * 32767))
        wf.writeframes(frames)


def wav_to_mp3(wav_path: str, mp3_path: str):
    subprocess.run(
        ["ffmpeg", "-y", "-i", wav_path, "-codec:a", "libmp3lame", "-qscale:a", "2", mp3_path],
        capture_output=True,
        check=True,
    )
    os.remove(wav_path)


def generate_deadpan_bgm():
    sr = 44100
    dur = 16.0
    samples = []
    # Minimalist eerie-deadpan ambient pad + soft clock tick
    for i in range(int(sr * dur)):
        t = i / sr
        pad = (
            math.sin(2 * math.pi * 146.83 * t) * 0.16
            + math.sin(2 * math.pi * 220.00 * t) * 0.12
            + math.sin(2 * math.pi * 261.63 * t) * 0.08
        )
        tick_t = t % 0.75
        tick = math.sin(2 * math.pi * 920 * tick_t) * math.exp(-tick_t * 35.0) * 0.14
        samples.append(pad + tick)

    wav_path = os.path.join(OUT_DIR, "bgm-deadpan.wav")
    write_wav(wav_path, samples, sr)
    wav_to_mp3(wav_path, os.path.join(OUT_DIR, "bgm-deadpan.mp3"))

    # Soft scene whoosh/pop SFX
    sfx_dur = 0.28
    sfx_samples = []
    for i in range(int(sr * sfx_dur)):
        t = i / sr
        freq = 320 + t * 900
        sfx_samples.append(math.sin(2 * math.pi * freq * t) * math.exp(-t * 14.0) * 0.4)
    sfx_wav = os.path.join(OUT_DIR, "sfx-pop.wav")
    write_wav(sfx_wav, sfx_samples, sr)
    wav_to_mp3(sfx_wav, os.path.join(OUT_DIR, "sfx-pop.mp3"))


async def main():
    durations = {}
    for cid, text in LINES:
        mp3_path = os.path.join(OUT_DIR, f"{cid}.mp3")
        comm = edge_tts.Communicate(
            text,
            "id-ID-GadisNeural",
            rate="-6%",
            pitch="-4Hz",
        )
        await comm.save(mp3_path)
        durations[cid] = round(get_duration(mp3_path), 2)
        print(f"Generated {cid}.mp3 ({durations[cid]}s)")

    generate_deadpan_bgm()
    print("Generated deadpan BGM & SFX")
    print("DURATIONS_JSON=" + json.dumps(durations))


if __name__ == "__main__":
    asyncio.run(main())
