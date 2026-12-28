import asyncio
import json
import math
import os
import struct
import subprocess
import wave
import edge_tts

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "public", "audio-jule")
os.makedirs(OUT_DIR, exist_ok=True)

VO_LINES = [
    ("j1", "id-ID-GadisNeural", "-2%", "+0Hz", "Jangan pernah maneh scroll tiktok sambil nyemilin ban stum."),
    ("j2", "id-ID-GadisNeural", "-2%", "+0Hz", "Soalnyah, di kondisi tertentu, tubuh manusia bisa mengalami perubahan fungsi menjadi perangkat canggih iron man."),
    ("j3", "id-ID-GadisNeural", "-4%", "-2Hz", "Seperti yang dialami oleh seorang lelaki bernama Jule."),
    ("j4", "id-ID-GadisNeural", "-4%", "-2Hz", "Malam itu, Jule tertidur dengan jarinya menempel pada ban stum."),
    ("j5", "id-ID-GadisNeural", "-5%", "-3Hz", "Awalnya, tidak terjadi sesuatu yang aneh. Namun, tepat tengah malam, pusar Jule mulai mengeluarkan cahaya berwarna pink kecoklatan."),
    ("j6a", "id-ID-GadisNeural", "-4%", "-2Hz", "Beberapa saat kemudian, terdengar suara pak wowo dari dalam perutnya:"),
    ("j6b", "id-ID-ArdiNeural", "-10%", "-18Hz", "Tolong, belikan saya speaker mesjid."),
    ("j7", "id-ID-GadisNeural", "-2%", "+0Hz", "Anehnya, tubuh Jule terus menyerap energi kosmik hingga menyebabkan otak manusia berubah menjadi godzilla jilid dua di tujuh benua."),
    ("j8", "id-ID-GadisNeural", "-2%", "+2Hz", "Keesokan paginya, Jule ditemukan terkapar dengan kondisi menyala abangku smongko, dengan kedua matanya berfungsi sebagai lampu sein motor."),
    ("j9", "id-ID-GadisNeural", "+2%", "+0Hz", "Dikabarkan dari pihak Avatar the Legend of Aang serta pemerintah setempat, mengalami kesulitan memutus hubungan dengan markondah. Aliran bawah tanah pada tubuh Jule mengalami ajeb-ajeb. Sebab, setelah diperiksa, Jule ternyata sudah memiliki sertifikat resmi orowodol dari pak wowo."),
    ("j10", "id-ID-GadisNeural", "-4%", "-2Hz", "Sementara pihak keluarga menolak membawa Jule ke rumah duka, karena biaya perbaikan engselnya tidak ditanggung BPJS, melainkan oleh Indihome."),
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

    # 1. Cosmic/iron-man powerup SFX
    dur = 1.6
    samples = []
    for i in range(int(sr * dur)):
        t = i / sr
        freq = 180 + t * 520
        samples.append(math.sin(2 * math.pi * freq * t) * math.exp(-t * 1.8) * 0.45)
    w = os.path.join(OUT_DIR, "sfx-cosmic.wav")
    write_wav(w, samples, sr)
    wav_to_mp3(w, os.path.join(OUT_DIR, "sfx-cosmic.mp3"))

    # 2. Motorcycle blinker (lampu sein) click-tick SFX (~3s)
    dur = 3.0
    samples = []
    for i in range(int(sr * dur)):
        t = i / sr
        bt = t % 0.5
        click = math.sin(2 * math.pi * 1100 * bt) * math.exp(-bt * 45.0) * 0.55
        samples.append(click)
    w = os.path.join(OUT_DIR, "sfx-sein.wav")
    write_wav(w, samples, sr)
    wav_to_mp3(w, os.path.join(OUT_DIR, "sfx-sein.mp3"))

    # 3. Ajeb-ajeb underground disco bass loop (~6s)
    dur = 6.0
    samples = []
    for i in range(int(sr * dur)):
        t = i / sr
        bt = t % 0.4
        kick = math.sin(2 * math.pi * (110 * math.exp(-bt * 18) + 48) * bt) * math.exp(-bt * 8.0) * 0.65
        synth = math.sin(2 * math.pi * (330 if int(t / 0.4) % 2 == 0 else 440) * t) * 0.16
        samples.append(kick + synth)
    w = os.path.join(OUT_DIR, "sfx-ajeb.wav")
    write_wav(w, samples, sr)
    wav_to_mp3(w, os.path.join(OUT_DIR, "sfx-ajeb.mp3"))

    # 4. Eerie-absurd BGM loop (~20s)
    dur = 20.0
    samples = []
    for i in range(int(sr * dur)):
        t = i / sr
        pad = (
            math.sin(2 * math.pi * 130.81 * t) * 0.14
            + math.sin(2 * math.pi * 196.00 * t) * 0.10
            + math.sin(2 * math.pi * 233.08 * t) * 0.08
        )
        pulse_t = t % 0.6
        pulse = math.sin(2 * math.pi * 65.4 * pulse_t) * math.exp(-pulse_t * 6.0) * 0.22
        samples.append(pad + pulse)
    w = os.path.join(OUT_DIR, "bgm-jule.wav")
    write_wav(w, samples, sr)
    wav_to_mp3(w, os.path.join(OUT_DIR, "bgm-jule.mp3"))


async def main():
    durations = {}
    for cid, voice, rate, pitch, text in VO_LINES:
        mp3_path = os.path.join(OUT_DIR, f"{cid}.mp3")
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await comm.save(mp3_path)
        durations[cid] = round(get_duration(mp3_path), 2)
        print(f"Generated {cid}.mp3 ({durations[cid]}s)")

    generate_sfx_and_bgm()
    print("DURATIONS_JSON=" + json.dumps(durations))


if __name__ == "__main__":
    asyncio.run(main())
