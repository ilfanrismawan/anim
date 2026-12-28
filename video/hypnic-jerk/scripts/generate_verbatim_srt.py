import os
import re
import subprocess
import numpy as np
from faster_whisper import WhisperModel

AUDIO_PATH = r"D:\Anim\video\hypnic-jerk\vo_hypnic.mp3"
OUT_SRT = r"D:\Anim\video\hypnic-jerk\capcut_handoff\hypnic_verbatim.srt"
os.makedirs(os.path.dirname(OUT_SRT), exist_ok=True)

def fmt_ts(sec):
    ms = int(round(sec * 1000))
    h = ms // 3600000; ms %= 3600000
    m = ms // 60000;   ms %= 60000
    s = ms // 1000;    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def decode_audio(path, sr=16000):
    cmd = ["ffmpeg", "-nostdin", "-threads", "0", "-i", path,
           "-f", "f32le", "-ac", "1", "-acodec", "pcm_f32le", "-ar", str(sr), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)

# Koreksi ejaan verbatim sesuai naskah final
WORD_FIXES = {
    "te": "teu",
    "te,": "teu,",
    "coh.": "co'.",
    "coh": "co'",
    "ia": "ieu",
    "kee,": "kieu,",
    "kee": "kieu",
    "nyirab": "ngira",
    "alarem": "alarm",
    "terbahaya.": "teu bahaya.",
    "terbahaya": "teu bahaya",
    "dek-dekan": "deg-degan",
    "relax": "rileks",
    "reflex": "refleks",
}

def main():
    audio = decode_audio(AUDIO_PATH)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio, language="id", word_timestamps=True)

    entries = []
    idx = 1

    for seg in segments:
        txt_low = seg.text.strip().lower()
        # Segmen khusus kalimat Arab random -> tampilkan utuh berharakat
        if "otok" in txt_low or "sujami" in txt_low or "aliyawma" in txt_low:
            entries.append((idx, seg.start, seg.end, "الطَّقْسُ جَمِيلٌ جِدًّا اليَوْمَ"))
            idx += 1
            continue
        # Segmen khusus beat reaksi khas -> tampilkan utuh kapital
        if "innama" in txt_low or "shududu" in txt_low or "syududu" in txt_low:
            entries.append((idx, seg.start, seg.end, "INNAMAA SYUDUDUU!!"))
            idx += 1
            continue

        # Kata-per-kata (1-2 kata per cue agar ritme TikTok cepat & mudah dibaca)
        words = getattr(seg, "words", []) or []
        for w in words:
            raw = w.word.strip()
            if not raw:
                continue
            fixed = WORD_FIXES.get(raw.lower(), raw)
            entries.append((idx, w.start, w.end, fixed))
            idx += 1

    with open(OUT_SRT, "w", encoding="utf-8") as f:
        for i, st, en, text in entries:
            f.write(f"{i}\n{fmt_ts(st)} --> {fmt_ts(en)}\n{text}\n\n")

    print(f"[OK] Subtitle verbatim selesai ({len(entries)} cues): {OUT_SRT}")

if __name__ == "__main__":
    main()
