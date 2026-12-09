"""Align verbatim VO text (postproduction/vo_alignment/shot_text.json) to faster-whisper word timings,
lock shot_plan.json frames at 60 fps, and write word/line SRT + LISTEN_CHECK.md.
Whisper raw words come from whisper_words_raw.json (faster-whisper medium int8, ffmpeg f32le 16 kHz).
Usage: python -I scripts/align_vo.py
"""
import difflib
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
VA = ROOT / "postproduction" / "vo_alignment"
FPS = 60
cfg = json.loads((VA / "shot_text.json").read_text(encoding="utf-8"))
raw = json.loads((VA / "whisper_words_raw.json").read_text(encoding="utf-8"))
PROFANITY = {"anjing", "goblok", "bangsat", "kontol"}
# Keputusan pemilik channel (2 Des 2026): audio VO dibiarkan, kata kasar disensor HANYA di subtitle.
CENSOR = {"anjing": "anj*ng", "goblok": "g*blok", "bangsat": "b*ngsat", "kontol": "k*ntol"}
CENSOR_RE = re.compile(r"\b(" + "|".join(CENSOR) + r")\b", re.IGNORECASE)


def censor(text):
    def sub(m):
        c = CENSOR[m.group(1).lower()]
        return c[0].upper() + c[1:] if m.group(1)[0].isupper() else c
    return CENSOR_RE.sub(sub, text)


def norm(w):
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if not unicodedata.combining(c)).lower()
    w = re.sub(r"[^a-z0-9]", "", w)
    return re.sub(r"(.)\1+", r"\1", w)


def ts(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def mmss(x):
    return f"{int(x // 60)}:{x % 60:05.2f}"


rec = [w for w in raw["words"] if norm(w["word"])]
script = [(sid, w) for sid, text in cfg["shots"] for w in text.split() if norm(w)]
sm = difflib.SequenceMatcher(a=[norm(w) for _, w in script], b=[norm(r["word"]) for r in rec], autojunk=False)
times = [None] * len(script)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
        for k in range(i2 - i1):
            r = rec[j1 + k]
            times[i1 + k] = [r["start"], r["end"], r["prob"], "matched" if tag == "equal" else "replaced:" + r["word"]]
    elif tag == "replace":
        span = rec[j1:j2]
        lo, hi = span[0]["start"], span[-1]["end"]
        step = (hi - lo) / (i2 - i1)
        heard = " ".join(r["word"] for r in span)
        for k in range(i2 - i1):
            times[i1 + k] = [round(lo + k * step, 3), round(lo + (k + 1) * step, 3), 0.0, "replaced:" + heard]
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
flagged = [w for w in words if w["status"] != "matched" or w["prob"] < 0.5]
dur = raw["duration"]

shots = []
for sid, text in cfg["shots"]:
    ws = [w for w in words if w["shot_id"] == sid]
    shots.append({"id": sid, "speech_start": ws[0]["start"], "speech_end": ws[-1]["end"], "text": text})
for k, s in enumerate(shots):
    s["cut_in"] = 0.0 if k == 0 else round((shots[k - 1]["speech_end"] + s["speech_start"]) / 2, 3)
for k, s in enumerate(shots):
    s["cut_out"] = round(dur, 3) if k == len(shots) - 1 else shots[k + 1]["cut_in"]
    s["start_frame"] = round(s["cut_in"] * FPS) + 1
    s["end_frame"] = round(s["cut_out"] * FPS)
    s["duration_s"] = round((s["end_frame"] - s["start_frame"] + 1) / FPS, 3)

(VA / "word_captions.json").write_text(json.dumps({
    "source": cfg["audio"], "fps": FPS,
    "method": f"faster-whisper medium int8 word timestamps + difflib vs teks verbatim; matched {matched}/{len(words)}",
    "caption_text_source": "shot_text.json (verbatim rekaman, rekonstruksi; listen-check pending)",
    "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")
(VA / "shot_timing.json").write_text(json.dumps({
    "fps": FPS, "audio": cfg["audio"], "audio_duration": dur,
    "total_frames": shots[-1]["end_frame"], "shots": shots}, ensure_ascii=False, indent=1), encoding="utf-8")

# Lock shot_plan.json (keeps planning fields of existing entries; resizes the list to the VO shot count).
plan_p = ROOT / "shot_plan.json"
plan = json.loads(plan_p.read_text(encoding="utf-8"))
tmpl = plan["shots"]
new = []
for k, t in enumerate(shots):
    s = dict(tmpl[k]) if k < len(tmpl) else dict(tmpl[-1])
    s["id"] = t["id"]
    s["narration"] = s["vo_text_spoken_here"] = t["text"]
    s["start_frame"], s["end_frame"], s["duration_s"] = t["start_frame"], t["end_frame"], t["duration_s"]
    s["vo_speech_s"] = [t["speech_start"], t["speech_end"]]
    s["vo_cut_s"] = [t["cut_in"], t["cut_out"]]
    s["timing_status"] = "vo_aligned 60fps (faster-whisper + teks verbatim; listen-check pending)"
    new.append(s)
plan.update({"fps": FPS, "shots": new, "total_frames": shots[-1]["end_frame"],
             "duration_s": round(shots[-1]["end_frame"] / FPS, 3),
             "voiceover": {"file": cfg["audio"], "duration_s": dur}})
plan_p.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

out = ROOT / "postproduction" / "capcut_handoff"
out.mkdir(parents=True, exist_ok=True)
stem = ROOT.name
srt = []
for n, w in enumerate(words, 1):
    end = min(w["end"], words[n]["start"]) if n < len(words) else w["end"]
    end = max(end, w["start"] + 0.08)
    srt.append(f"{n}\n{ts(w['start'])} --> {ts(end)}\n{censor(w['text'])}\n")
(out / f"subtitles_{stem}_per_kata.srt").write_text("\n".join(srt), encoding="utf-8")
(out / f"subtitles_{stem}_per_kalimat.srt").write_text("\n".join(
    f"{n}\n{ts(t['speech_start'])} --> {ts(t['speech_end'])}\n{censor(t['text'])}\n" for n, t in enumerate(shots, 1)), encoding="utf-8")

prof = [w for w in words if norm(w["text"]) in PROFANITY]
L = [f"# Listen-check VO {cfg['title']}", "",
     f"Sumber: `{cfg['audio']}` ({dur:.2f} dtk, 60 fps = {shots[-1]['end_frame']} frame). Teks subtitle = `shot_text.json` "
     f"(verbatim rekaman, direkonstruksi dari Whisper + naskah v1 Sunda). Whisper hanya dipakai untuk timing. Kata cocok persis: {matched}/{len(words)}.",
     "Dengarkan titik di bawah. Kalau ejaan salah, perbaiki di `postproduction/vo_alignment/shot_text.json` lalu jalankan ulang `python -I scripts/align_vo.py`.", ""]
if prof:
    L += ["## Kata kasar di VO (disensor di subtitle)", "", "| Waktu | Kata di VO | Di subtitle | Shot |", "|---|---|---|---|"]
    L += [f"| {mmss(w['start'])} | {w['text']} | {censor(w['text'])} | {w['shot_id']} |" for w in prof]
    L += ["", "Keputusan pemilik channel (2 Des 2026): audio VO dibiarkan apa adanya, kata kasar disensor hanya di SRT. "
          "`shot_text.json` tetap verbatim; sensor diterapkan otomatis saat SRT ditulis.", ""]
L += ["## Kata yang perlu didengar ulang", "", "| Waktu | Kata (subtitle) | Yang didengar Whisper | Status | OK? |", "|---|---|---|---|---|"]
for w in flagged:
    heard = w["status"].split(":", 1)[1] if ":" in w["status"] else "-"
    L.append(f"| {mmss(w['start'])} | {w['text']} | {heard} | {w['status'].split(':')[0]} (p={w['prob']}) | ☐ |")
L += ["", "## Timing shot (60 fps)", "", "| Shot | Cut in–out (dtk) | Frame | Durasi (dtk) |", "|---|---|---|---|"]
L += [f"| {s['id']} | {s['cut_in']:.2f}–{s['cut_out']:.2f} | {s['start_frame']}–{s['end_frame']} | {s['duration_s']:.2f} |" for s in shots]
(VA / "LISTEN_CHECK.md").write_text("\n".join(L) + "\n", encoding="utf-8")

print(f"{stem}: matched {matched}/{len(words)}, flagged {len(flagged)}, profanity {len(prof)}, {dur}s, {shots[-1]['end_frame']} frames")
for s in shots:
    print(" ", s["id"], s["cut_in"], s["cut_out"], s["duration_s"])
