"""Word-level VO alignment for bulu-kuduk.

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

# Teks VERBATIM rekaman 28 Nov 2026 (Whisper p>0.9 diikuti; ad-lib S04 'Onkomusyar! Agin-agin-agin!' = tebakan Whisper, tunggu konfirmasi pemilik channel), split per shot. Captions use THIS text verbatim.
SHOT_TEXT = [
    ("S01", "Maneh pernah tiba-tiba merinding pas lagi sorangan?"),
    ("S02", "Ceuk kolot, itu tanda ada jurig!"),
    ("S03", "INNAMMAA SYUDUDUU!!"),
    ("S04", "Tapi saha sih yang angkat bulu kuduk kamu? Onkomusyar! Agin-agin-agin!"),
    ("S05", "Di pangkal tiap bulu, ada otot kecil."),
    ("S06", "Ototnya ngerut, bulunya berdiri."),
    ("S07", "Kulitnya jadi bintil-bintil."),
    ("S08", "Yang nyuruh? Bukan hantu, tapi otak maneh."),
    ("S09", "Pas takut, otak nyalain alarm."),
    ("S10", "Sinyalnya lari ke otot bulu. Otomatis."),
    ("S11", "Kenapa ada alarm kayak gitu? Liat kucing."),
    ("S12", "Bulunya berdiri, badannya keliatan lebih gede."),
    ("S13", "Bulunya juga nyimpen udara anget, kayak jaket."),
    ("S14", "Tapi bulu urang mah tipis."),
    ("S15", "Ceuk loba ilmuwan, merinding itu sisa warisan nenek moyang yang lebih berbulu."),
    ("S16", "Alarm ini juga nyala pas kedinginan, atau pas denger lagu yang bikin terharu."),
    ("S17", "Jadi kalau bulu kuduk berdiri lagi, itu bukan jurig. Itu badan maneh yang lagi siaga."),
]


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
    prompt = " ".join(t for _, t in SHOT_TEXT)
    segs, info = model.transcribe(str(AUDIO), language="id", word_timestamps=True, vad_filter=False,
                                  initial_prompt=prompt[:800], beam_size=5)
    raw = {"source": AUDIO.name, "model": "faster-whisper medium int8", "language": "id",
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

    L = ["# Listen-check VO Bulu Kuduk", "",
         f"Sumber: `voice over.mp3` ({dur:.2f} dtk). Teks subtitle = teks verbatim rekaman (naskah draf disesuaikan dengan yang terdengar). Whisper dipakai untuk timing. Kata yang cocok dengan naskah: {matched}/{len(words)}.",
         "Dengarkan titik-titik di bawah. Kalau timing sebuah kata meleset, tandai saja; timing bisa digeser manual di CapCut.", "",
         "## Pertanyaan untuk pemilik channel (wajib sebelum SRT dibuat)", "",
         "1. **Ad-lib di 0:11.1–0:12.9 (akhir S04).** Whisper mendengar \"Onkomusyar! Agin-agin-agin!\". Apa yang sebenarnya diucapkan, dan bagaimana ejaan yang kamu mau di subtitle?",
         "2. **Kata yang berubah dari naskah** (Whisper yakin >90%, jadi subtitle mengikuti rekaman). Benarkah begitu?",
         "   - 0:01.8 \"pas **lagi** sorangan\" (ada tambahan \"lagi\")",
         "   - 0:05.0 \"tanda **ada** jurig!\" (naskah: aya)",
         "   - 0:09.2 \"yang **angkat** bulu kuduk **kamu**?\" (naskah: ngangkat ... maneh)",
         "   - 0:15.1 \"otot **kecil**\" (naskah: leutik)",
         "   - 0:21.1 \"**Bukan hantu**, tapi otak maneh\" (naskah: Lain jurig)",
         "   - 0:30.3 \"Liat **kucing**\" (naskah: ucing)",
         "3. **0:37.6 \"bulu urang mah tipis\".** Whisper mendengar \"orang\" (p=0,87), dan subtitle sementara ditulis \"urang\". Yang benar yang mana?", "",
         "## Titik timing yang perlu didengar", "",
         "| Waktu | Kata (subtitle) | Yang didengar Whisper | Status | OK? |", "|---|---|---|---|---|"]
    for w in flagged:
        heard = w["status"].split(":", 1)[1] if ":" in w["status"] else "-"
        L.append(f"| {int(w['start'] // 60)}:{w['start'] % 60:05.2f} | {w['text']} | {heard} | {w['status'].split(':')[0]} (p={w['prob']}) | ☐ |")
    (OUT / "LISTEN_CHECK.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"matched {matched}/{len(words)}, flagged {len(flagged)}, duration {dur}")
    for s in shots:
        print(s["id"], s["cut_in"], s["cut_out"], s["duration_s"])


if __name__ == "__main__":
    main()
