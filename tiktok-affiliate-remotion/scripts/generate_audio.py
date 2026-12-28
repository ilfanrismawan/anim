import asyncio
import json
import math
import os
import struct
import subprocess
import wave
import edge_tts

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "public", "audio")
os.makedirs(OUT_DIR, exist_ok=True)

VO_CUES = [
    {
        "id": "s1",
        "speaker": "narrator",
        "voice": "id-ID-GadisNeural",
        "rate": "+8%",
        "pitch": "+0Hz",
        "text": "Lagi asik scroll hape jam tiga pagi...",
    },
    {
        "id": "s2",
        "speaker": "ghost",
        "voice": "id-ID-ArdiNeural",
        "rate": "-8%",
        "pitch": "-22Hz",
        "text": "Woy... gelap banget kamar lu!",
    },
    {
        "id": "s3",
        "speaker": "user",
        "voice": "id-ID-ArdiNeural",
        "rate": "+18%",
        "pitch": "+10Hz",
        "text": "Astaghfirullah, ada pocong!",
    },
    {
        "id": "s4",
        "speaker": "user",
        "voice": "id-ID-ArdiNeural",
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Bentar bang, jangan makan dulu, nyalain ini bentar!",
    },
    {
        "id": "s5",
        "speaker": "ghost",
        "voice": "id-ID-ArdiNeural",
        "rate": "+4%",
        "pitch": "-12Hz",
        "text": "Wih adem juga lampunya... link mana link?!",
    },
    {
        "id": "s6",
        "speaker": "narrator",
        "voice": "id-ID-GadisNeural",
        "rate": "+8%",
        "pitch": "+2Hz",
        "text": "Daripada kamar horor, mending bikin estetik sekarang! Cek keranjang kuning!",
    },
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


def generate_sfx_and_bgm():
    sr = 44100

    # 1. Spooky horror stinger (sub drop + eerie dissonant shimmer) ~ 1.4s
    dur = 1.4
    samples = []
    for i in range(int(sr * dur)):
        t = i / sr
        env = math.exp(-t * 2.6)
        sub_freq = 120 * math.exp(-t * 1.8) + 42
        sub = math.sin(2 * math.pi * sub_freq * t)
        eerie = 0.35 * math.sin(2 * math.pi * 440 * t) + 0.35 * math.sin(2 * math.pi * 466.16 * t)
        samples.append((0.7 * sub + eerie) * env * 0.85)
    stinger_wav = os.path.join(OUT_DIR, "sfx-stinger.wav")
    write_wav(stinger_wav, samples, sr)
    wav_to_mp3(stinger_wav, os.path.join(OUT_DIR, "sfx-stinger.mp3"))

    # 2. Magic lamp sparkle chime ~ 0.9s
    dur = 0.9
    samples = []
    notes = [523.25, 659.25, 783.99, 1046.50]
    for i in range(int(sr * dur)):
        t = i / sr
        val = 0.0
        for idx, freq in enumerate(notes):
            nt = t - idx * 0.08
            if nt >= 0:
                val += math.sin(2 * math.pi * freq * nt) * math.exp(-nt * 6.0) * 0.32
        samples.append(val)
    pop_wav = os.path.join(OUT_DIR, "sfx-sparkle.wav")
    write_wav(pop_wav, samples, sr)
    wav_to_mp3(pop_wav, os.path.join(OUT_DIR, "sfx-sparkle.mp3"))

    # 3. Affiliate card double ding ~ 0.6s
    dur = 0.6
    samples = []
    for i in range(int(sr * dur)):
        t = i / sr
        val = math.sin(2 * math.pi * 880 * t) * math.exp(-t * 10.0) * 0.45
        if t >= 0.12:
            t2 = t - 0.12
            val += math.sin(2 * math.pi * 1318.5 * t2) * math.exp(-t2 * 8.0) * 0.5
        samples.append(val)
    ding_wav = os.path.join(OUT_DIR, "sfx-ding.wav")
    write_wav(ding_wav, samples, sr)
    wav_to_mp3(ding_wav, os.path.join(OUT_DIR, "sfx-ding.mp3"))

    # 4. BGM ~ 22s (0-12s mysterious goofy bass pulse, 12-22s chill lo-fi chord pad)
    dur = 22.0
    samples = []
    for i in range(int(sr * dur)):
        t = i / sr
        if t < 12.0:
            # Playful horror pizzicato pulse every 0.5s
            beat_t = t % 0.5
            step = int(t / 0.5) % 4
            bass_freqs = [110.0, 116.54, 110.0, 130.81]
            f = bass_freqs[step]
            pulse = math.sin(2 * math.pi * f * beat_t) * math.exp(-beat_t * 7.0) * 0.35
            pad = math.sin(2 * math.pi * 220 * t) * 0.06
            samples.append(pulse + pad)
        else:
            # Cozy chill lo-fi pad
            ct = t - 12.0
            fade_in = min(1.0, ct / 0.8)
            chord = (
                math.sin(2 * math.pi * 261.63 * t)
                + math.sin(2 * math.pi * 329.63 * t)
                + math.sin(2 * math.pi * 392.00 * t)
                + math.sin(2 * math.pi * 493.88 * t)
            ) * 0.12
            beat_t = ct % 0.5
            kick = math.sin(2 * math.pi * (80 * math.exp(-beat_t * 15) + 45) * beat_t) * math.exp(-beat_t * 10) * 0.25
            samples.append((chord + kick) * fade_in)
    bgm_wav = os.path.join(OUT_DIR, "bgm.wav")
    write_wav(bgm_wav, samples, sr)
    wav_to_mp3(bgm_wav, os.path.join(OUT_DIR, "bgm.mp3"))


async def main():
    durations = {}
    for cue in VO_CUES:
        mp3_path = os.path.join(OUT_DIR, f"vo-{cue['id']}.mp3")
        comm = edge_tts.Communicate(
            cue["text"],
            cue["voice"],
            rate=cue["rate"],
            pitch=cue["pitch"],
        )
        await comm.save(mp3_path)
        durations[cue["id"]] = round(get_duration(mp3_path), 2)
        print(f"Generated vo-{cue['id']}.mp3 ({durations[cue['id']]}s)")

    generate_sfx_and_bgm()
    print("Generated SFX and BGM in public/audio/")
    print("DURATIONS_JSON=" + json.dumps(durations))


if __name__ == "__main__":
    asyncio.run(main())
