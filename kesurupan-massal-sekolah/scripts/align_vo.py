"""Word-level VO alignment for kesurupan-massal-sekolah.

1) faster-whisper (medium, int8, word_timestamps) on "voice over.mp3" (cached in whisper_words_raw.json)
2) GLOBAL difflib match of the owner's final script words against the recognized words
   (script text is the caption source; Whisper only supplies timing). Unmatched script words
   are interpolated between their matched neighbours and flagged for listen-check.
3) per-shot speech span and cut points at silence midpoints between shots.

Outputs postproduction/vo_alignment/{whisper_words_raw.json, word_captions.json, shot_timing.json, LISTEN_CHECK.md}
Usage:  python scripts/align_vo.py [--retranscribe]
"""
import difflib
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIO = ROOT / "voice over.mp3"
OUT = ROOT / "postproduction" / "vo_alignment"
OUT.mkdir(parents=True, exist_ok=True)
FPS = 30

# Teks VERBATIM dari rekaman (28 Nov 2026): naskah draf v1 + perubahan yang terdengar di rekaman
# ("pernah nggak", "ngejerit", "goib", "sesek", 2 ad-lib). Ejaan ad-lib dikonfirmasi pemilik channel 28 Nov.
SHOT_TEXT = [
    ("S01", "Maneh, pernah nggak ngalamin?"),
    ("S02", "Lagi belajar, tiba-tiba ada yang ngejerit di kelas."),
    ("S03", "Terus, hiji, dua, tilu… sakelas ikut nangis sama ngejerit."),
    ("S04", "INNAMMAA SYUDUDUU!!"),
    ("S05", "Kesurupan massal kayak gini sering kejadian di sekolah. Di berita, paling sering pas lagi belajar di kelas."),
    ("S06", "Kenapah bisa nular sakelas, secepet itu? Min aina li an a'rif?"),
    ("S07", "Soal goib, itu urusan kepercayaan masing-masing."),
    ("S08", "Tapi ilmuwan nemu satu hal: rasa takut juga bisa nular."),
    ("S09", "Biasanya mulai dari satu murid dulu."),
    ("S10", "Temen-temennya ngeliat, sama ngedenger jeritannya."),
    ("S11", "Otak urang téh otomatis niru ekspresi orang di sekitar, tanpa sadar."),
    ("S12", "Jadi rasa takutnya pindah, dari satu orang ke orang lain,"),
    ("S13", "lewat mata sama ceuli."),
    ("S14", "Malah yang lagi nolongin juga kadang ikut kebawa."),
    ("S15", "Dan rasanya beneran: pusing, sesek, sampai pingsan. Bukan pura-pura."),
    ("S16", "Kata dokter, yang paling ngebantu: pisahin dulu,"),
    ("S17", "bawa ke tempat yang tenang, terus tenangin."),
    ("S18", "Jadi, kalau ada temen maneh kesurupan, jangan direkam, jangan ditonton."),
    ("S19", "Tenangin, terus panggil guru. Mun bisa mah, béré duit saratus."),
]


# Koreksi manual dari energi audio (RMS 50 ms, 28 Nov): Whisper menaruh onset INNAMMAA di 11,6 dtk,
# padahal suara mulai 10,22 dtk dan berhenti 12,20 dtk (diapit hening digital).
MANUAL = {("S04", 0): (10.22, 11.20), ("S04", 1): (11.20, 12.20)}


def norm(w: str) -> str:
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if not unicodedata.combining(c)).lower()
    w = re.sub(r"[^a-z0-9]", "", w)
    return re.sub(r"(.)\1+", r"\1", w)  # collapse stretched letters: "katanyahhh" -> "katanyah"


def transcribe():
    raw_p = OUT / "whisper_words_raw.json"
    if raw_p.exists() and "--retranscribe" not in sys.argv:
        return json.loads(raw_p.read_text(encoding="utf-8"))
    from faster_whisper import WhisperModel

    model = WhisperModel("medium", device="cpu", compute_type="int8")
    # Tanpa initial_prompt: prompt naskah membuat Whisper berhalusinasi di 0-28 dtk (cek 28 Nov).
    segs, info = model.transcribe(str(AUDIO), language="id", word_timestamps=True, vad_filter=False,
                                  condition_on_previous_text=False, beam_size=5)
    raw = {"source": AUDIO.name, "model": "faster-whisper medium int8, no prompt", "language": "id",
           "duration": round(info.duration, 3), "words": []}
    for s in segs:
        for w in s.words:
            raw["words"].append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                                 "prob": round(w.probability, 3)})
    raw_p.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    return raw


def main():
    raw = transcribe()
    rec = [w for w in raw["words"] if norm(w["word"])]
    script = [(sid, w) for sid, text in SHOT_TEXT for w in text.split()]
    a = [norm(w) for _, w in script]
    b = [norm(w["word"]) for w in rec]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(script)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                r = rec[j1 + k]
                times[i1 + k] = [r["start"], r["end"], r["prob"], "matched"]
        elif tag == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                r = rec[j1 + k]
                times[i1 + k] = [r["start"], r["end"], r["prob"], "replaced:" + r["word"]]
        elif tag == "replace":
            span = rec[j1:j2]
            lo, hi = span[0]["start"], span[-1]["end"]
            step = (hi - lo) / (i2 - i1)
            heard = " ".join(r["word"] for r in span)
            for k in range(i2 - i1):
                times[i1 + k] = [round(lo + k * step, 3), round(lo + (k + 1) * step, 3), 0.0, "replaced:" + heard]
    # interpolate missing words between neighbours
    i = 0
    while i < len(times):
        if times[i] is None:
            j = i
            while j < len(times) and times[j] is None:
                j += 1
            lo = times[i - 1][1] if i > 0 else 0.0
            hi = times[j][0] if j < len(times) else raw["duration"]
            hi = max(hi, lo + 0.08 * (j - i))
            step = (hi - lo) / (j - i)
            for k in range(i, j):
                times[k] = [round(lo + (k - i) * step, 3), round(lo + (k - i + 1) * step, 3), 0.0, "interpolated"]
            i = j
        else:
            i += 1
    words, last = [], 0.0
    for (sid, w), t in zip(script, times):
        s_t = max(t[0], last)
        e_t = max(t[1], s_t + 0.04)
        last = e_t
        words.append({"start": round(s_t, 3), "end": round(e_t, 3), "text": w, "shot_id": sid, "prob": t[2], "status": t[3]})
    idx = {}
    for w in words:
        k = (w["shot_id"], idx.get(w["shot_id"], 0)); idx[w["shot_id"]] = k[1] + 1
        if k in MANUAL:
            w["start"], w["end"] = MANUAL[k]; w["status"] = "manual_rms"; w["prob"] = 1.0
    matched = sum(w["status"] == "matched" for w in words)
    # Only flag words whose timing is genuinely uncertain. A 1:1 "replaced" word with decent
    # probability is just a Whisper spelling difference (sareupna/sarepna) at the right position.
    flagged = [w for w in words if w["status"] == "interpolated" or w["prob"] < 0.5]
    (OUT / "word_captions.json").write_text(json.dumps({
        "source": AUDIO.name,
        "method": f"faster-whisper medium int8 word_timestamps + global difflib vs owner's final script; matched {matched}/{len(words)}",
        "caption_text_source": "naskah final pemilik channel (verbatim), timing dari Whisper",
        "manual_review": "pending listen-check (lihat LISTEN_CHECK.md)",
        "flagged_words": [f"{w['text']}@{w['start']}s ({w['status']}, p={w['prob']})" for w in flagged],
        "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")

    dur = raw["duration"]
    shots = []
    for sid, _ in SHOT_TEXT:
        ws = [w for w in words if w["shot_id"] == sid]
        shots.append({"id": sid, "speech_start": ws[0]["start"], "speech_end": ws[-1]["end"], "text": " ".join(w["text"] for w in ws)})
    for k, s in enumerate(shots):
        s["cut_in"] = 0.0 if k == 0 else round((shots[k - 1]["speech_end"] + s["speech_start"]) / 2, 3)
    for k, s in enumerate(shots):
        s["cut_out"] = round(dur, 3) if k == len(shots) - 1 else shots[k + 1]["cut_in"]
        s["start_frame"] = round(s["cut_in"] * FPS) + 1
        s["end_frame"] = round(s["cut_out"] * FPS)
        s["duration_s"] = round((s["end_frame"] - s["start_frame"] + 1) / FPS, 3)
    (OUT / "shot_timing.json").write_text(json.dumps({"fps": FPS, "audio_duration": dur, "total_frames": shots[-1]["end_frame"], "shots": shots}, ensure_ascii=False, indent=1), encoding="utf-8")

    L = ["# Listen-check VO Kesurupan Massal Sekolah", "",
         f"Sumber: `voice over.mp3` ({dur:.2f} dtk). Teks subtitle = naskah verbatim rekaman (`script_vo.md`); ejaan 2 ad-lib dikonfirmasi pemilik channel. Whisper hanya dipakai untuk timing. Kata yang cocok dengan naskah: {matched}/{len(words)}.",
         "Dengarkan titik-titik di bawah. Kalau timing sebuah kata meleset, tandai saja; timing bisa digeser manual di CapCut.", "",
         "| Waktu | Kata (naskah) | Yang didengar Whisper | Status | OK? |", "|---|---|---|---|---|"]
    for w in flagged:
        heard = w["status"].split(":", 1)[1] if ":" in w["status"] else "-"
        L.append(f"| {int(w['start'] // 60)}:{w['start'] % 60:05.2f} | {w['text']} | {heard} | {w['status'].split(':')[0]} (p={w['prob']}) | ☐ |")
    (OUT / "LISTEN_CHECK.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"matched {matched}/{len(words)}, flagged {len(flagged)}, duration {dur}")
    for s in shots:
        print(s["id"], s["cut_in"], s["cut_out"], s["duration_s"])


if __name__ == "__main__":
    main()
