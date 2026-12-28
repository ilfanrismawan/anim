"""Word-level & shot-level VO alignment at 60 fps for kuping-ngiung.

Aligns the verbatim Sunda-Indo VO audio to get exact 60 fps shot boundaries,
then outputs Indonesian-only subtitles (keeping INNAMMAA SYUDUDUU!! and Arabic S15)
per owner instruction.
"""
import difflib
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
ALIGN_DIR = ROOT / "postproduction" / "vo_alignment"
CAPCUT_DIR = ROOT / "postproduction" / "capcut_handoff"
CAPCUT_DIR.mkdir(parents=True, exist_ok=True)
FPS = 60

# Teks untuk alignment dengan audio asli (jangan ubah agar timestamp tepat)
SHOT_TEXT = [
    ("S01", "Maneh lagi keur gogoleran di kamar sepi."),
    ("S02", "Tiba-tiba kuping kiri bunyi ngahiung panjang."),
    ("S03", "Maneh curiga, aya nu ngomongin."),
    ("S04", "Jadi, maneh teh tutup kuping weh rapet-rapet. Eh, malah makin tarik."),
    ("S05", "INNAMMAA SYUDUDUU!!"),
    ("S06", "Maneh cek jendela, sepi."),
    ("S07", "Dicoba rekam pake HP. Rekamannya hening, teu aya nanaon."),
    ("S08", "Berarti suaranya bukan dari luar. Sumbernya di dalam kuping maneh."),
    ("S09", "Di dalam kuping, aya bulu-bulu alus tukang nangkep sora."),
    ("S10", "Kadang si eta korslet sebentar, ngirim bunyi bobodoan keur ka si otak."),
    ("S11", "Harusnya dicicingin 10 detik juga hilang sendiri."),
    ("S12", "Tapi masalahnya, kenapa pas malem bunyinya keur siga sirine?"),
    ("S13", "Siang mah da ketutup suara motor. Pas sepi, otak maneh muter volume kuping sampai ke mentok."),
    ("S14", "Mataknya, korslet kecil bieu teh kadengaran nyaring pisan."),
    ("S15", "أَشْرَبُ القَهْوَةَ كُلَّ صَبَاحٍ"),
    ("S16", "Bahayanya kalau maneh panik mikir ada jurig. Rahang maneh ikut kaku, narik kuping dari dalem."),
    ("S17", "Mun beuki panik, bunyi ngahiungna malah beuki awet."),
    ("S18", "Jadi santai weh lah, lemesin rahangnya. Eta ngan ceuli nge-lag sabentar. Kecuali mun awet berhari-hari, baru cek ke dokter."),
    ("S19", "Abis ieu, mitos badan naon lagi yang mau aing bongkar?"),
]

# Teks SUBTITLE Bahasa Indonesia (kecuali Arab & beat reaksi) sesuai permintaan pemilik channel
SUBTITLE_ID = {
    "S01": "Kamu lagi tiduran di kamar sepi.",
    "S02": "Tiba-tiba kuping kiri bunyi ngiung panjang.",
    "S03": "Kamu curiga, ada yang ngomongin.",
    "S04": "Jadi, kamu tutup kuping aja rapat-rapat. Eh, malah makin kencang.",
    "S05": "INNAMMAA SYUDUDUU!!",
    "S06": "Kamu cek jendela, sepi.",
    "S07": "Dicoba rekam pakai HP. Rekamannya hening, tidak ada apa-apa.",
    "S08": "Berarti suaranya bukan dari luar. Sumbernya di dalam kuping kamu.",
    "S09": "Di dalam kuping, ada bulu-bulu halus penangkap suara.",
    "S10": "Kadang dia korslet sebentar, ngirim bunyi bohongan ke otak.",
    "S11": "Harusnya didiamkan 10 detik juga hilang sendiri.",
    "S12": "Tapi masalahnya, kenapa pas malam bunyinya kayak sirine?",
    "S13": "Siang kan ketutup suara motor. Pas sepi, otak kamu putar volume kuping sampai mentok.",
    "S14": "Makanya, korslet kecil tadi kedengaran nyaring banget.",
    "S15": "أَشْرَبُ القَهْوَةَ كُلَّ صَبَاحٍ",
    "S16": "Bahayanya kalau kamu panik mikir ada hantu. Rahang kamu ikut kaku, narik kuping dari dalam.",
    "S17": "Kalau makin panik, bunyi ngiungnya malah makin awet.",
    "S18": "Jadi santai aja, lemaskan rahangnya. Itu cuma kuping nge-lag sebentar. Kecuali kalau awet berhari-hari, baru cek ke dokter.",
    "S19": "Habis ini, mitos badan apa lagi yang mau aku bongkar?",
}


def norm(w: str) -> str:
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if not unicodedata.combining(c)).lower()
    w = re.sub(r"[^a-z0-9]", "", w)
    return re.sub(r"(.)\1+", r"\1", w)


def fmt_srt(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h = ms // 3_600_000
    m = (ms % 3_600_000) // 60_000
    s = (ms % 60_000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def main():
    raw = json.loads((ALIGN_DIR / "whisper_words_raw.json").read_text(encoding="utf-8"))
    duration = float(raw["duration"])
    rec = [w for w in raw["words"] if norm(w["word"])]

    script_words = [(sid, w) for sid, text in SHOT_TEXT for w in text.split()]
    arabic_phonetic = ["ashirobul", "kohwata", "kula", "sobahin"]
    a = []
    arab_idx = 0
    for sid, w in script_words:
        if sid == "S15":
            a.append(norm(arabic_phonetic[min(arab_idx, len(arabic_phonetic) - 1)]))
            arab_idx += 1
        else:
            a.append(norm(w))
    b = [norm(w["word"]) for w in rec]

    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(script_words)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                rw = rec[j1 + k]
                times[i1 + k] = (rw["start"], rw["end"])
        elif tag == "replace":
            r_start = rec[j1]["start"]
            r_end = rec[j2 - 1]["end"]
            n = i2 - i1
            step = (r_end - r_start) / max(1, n)
            for k in range(n):
                times[i1 + k] = (round(r_start + k * step, 3), round(r_start + (k + 1) * step, 3))

    i = 0
    while i < len(times):
        if times[i] is None:
            j = i
            while j < len(times) and times[j] is None:
                j += 1
            t_prev = times[i - 1][1] if i > 0 else 0.0
            t_next = times[j][0] if j < len(times) else duration
            step = (t_next - t_prev) / (j - i)
            for k in range(i, j):
                times[k] = (round(t_prev + (k - i) * step, 3), round(t_prev + (k - i + 1) * step, 3))
            i = j
        else:
            i += 1

    # Collect per-shot speech bounds
    shot_bounds = []
    idx_ptr = 0
    for sid, text in SHOT_TEXT:
        n_w = len(text.split())
        seg_times = times[idx_ptr:idx_ptr + n_w]
        idx_ptr += n_w
        shot_bounds.append({
            "shot": sid,
            "vo_text": text,
            "sub_text": SUBTITLE_ID[sid],
            "speech_start": round(seg_times[0][0], 3),
            "speech_end": round(seg_times[-1][1], 3),
        })

    # Generate Indonesian word-level SRT proportional to each shot's speech span
    srt_word_lines = []
    w_idx = 1
    for sb in shot_bounds:
        sub_words = sb["sub_text"].split()
        span = max(0.2, sb["speech_end"] - sb["speech_start"])
        # Weight word duration slightly by character length for natural pacing
        weights = [max(2, len(re.sub(r"[^\w]", "", w))) for w in sub_words]
        total_w = sum(weights)
        cur_t = sb["speech_start"]
        for w, wt in zip(sub_words, weights):
            w_dur = span * (wt / total_w)
            nxt_t = min(sb["speech_end"], cur_t + w_dur)
            srt_word_lines.append(f"{w_idx}\n{fmt_srt(cur_t)} --> {fmt_srt(nxt_t)}\n{w}\n")
            cur_t = nxt_t
            w_idx += 1
    (CAPCUT_DIR / "word_captions.srt").write_text("\n".join(srt_word_lines), encoding="utf-8")

    # Sentence-level SRT (Indonesian + Arabic S15)
    sent_lines = []
    for idx, sb in enumerate(shot_bounds, 1):
        sent_lines.append(f"{idx}\n{fmt_srt(sb['speech_start'])} --> {fmt_srt(sb['speech_end'])}\n{sb['sub_text']}\n")
    (CAPCUT_DIR / "sentence_captions.srt").write_text("\n".join(sent_lines), encoding="utf-8")

    print(f"Updated Indonesian subtitles: {w_idx - 1} words, {len(shot_bounds)} sentences.")


if __name__ == "__main__":
    main()
