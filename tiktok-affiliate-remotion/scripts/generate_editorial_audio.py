import asyncio
import json
import os
import subprocess
import edge_tts

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "public", "audio-editorial")
os.makedirs(OUT_DIR, exist_ok=True)

LINES = [
    ("e1", "Jangan pernah menaruh stop kontak di atas bantal, selaper apa pun kuota hape kamu."),
    ("e2", "Beberapa menit kemudian, tagihan listrik kamar langsung naik drastis."),
    ("e3", "Bahkan petugas operasi listrik kebingungan melihat grafiknya."),
    ("e4", "Biar aman dan tetap estetik, mending pakai Lampu Tidur Proyektor di keranjang kuning."),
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


async def main():
    durations = {}
    for cid, text in LINES:
        mp3_path = os.path.join(OUT_DIR, f"{cid}.mp3")
        comm = edge_tts.Communicate(
            text,
            "id-ID-GadisNeural",
            rate="-4%",
            pitch="-2Hz",
        )
        await comm.save(mp3_path)
        durations[cid] = round(get_duration(mp3_path), 2)
        print(f"Generated {cid}.mp3 ({durations[cid]}s)")
    print("DURATIONS_JSON=" + json.dumps(durations))


if __name__ == "__main__":
    asyncio.run(main())
