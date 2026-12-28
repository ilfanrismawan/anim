"""Align the RECORDED VO to the storyboard: word captions (one word per cue) + shot boundaries + in-shot cues.
The recording is authoritative (deliberate wording changes: gak/nggak, beliau, gimana, ad-libs).
python match_vo.py   -> postproduction/vo_alignment/word_captions.{json,srt,csv}, shot_plan.json (retimed), report"""
import json, re, pathlib
P = pathlib.Path(__file__).resolve().parents[1]
VA = P / "postproduction" / "vo_alignment"
raw = json.loads((VA / "whisper_words_raw.json").read_text(encoding="utf-8"))
FPS = 30
TAIL = 0.45                   # hold after the last word
LEAD = 0.12                   # cut this much before the first word of the next line

words = [w for s in raw["segments"] for w in s["words"]]
# caption spelling for ad-libs (ASR heard "Inama sududu!"); keep everything else as spoken
SPELL = {"inama": "INNAMMA", "sududu!": "SYUDUDUU!", "sududu": "SYUDUDUU!"}
caps = []
for w in words:
    t = w["word"].strip()
    if t.startswith("-") and caps:            # "Pelan" + "-pelan," -> one caption word "Pelan-pelan,"
        c = caps[-1]; c["asr"] += t; c["text"] += t; c["end"] = w["end"]; c["prob"] = min(c["prob"], w["prob"])
        c["flag"] = "low_confidence" if c["prob"] < 0.5 else ""
        continue
    caps.append({"start": w["start"], "end": w["end"], "text": SPELL.get(t.lower(), t), "asr": t, "prob": w["prob"],
                 "flag": "low_confidence" if w["prob"] < 0.5 else ""})

def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

def find(token, after=0.0):
    """first word whose normalised text starts with token, at/after time `after`"""
    for c in caps:
        exact = token.endswith("$"); tk = token.rstrip("$")
        if c["start"] >= after - 1e-6 and (norm(c["asr"]) == tk if exact else norm(c["asr"]).startswith(tk)):
            return c
    raise KeyError(f"{token} after {after}")

# first word of each shot's VO line (in recorded order) + in-shot cue words
LINES = [("SHOT_01", "setiap"), ("SHOT_02", "lalu"), ("SHOT_03", "padahal"), ("SHOT_04", "jadi"), ("SHOT_05", "rahasianya"),
         ("SHOT_06", "saat"), ("SHOT_07", "sekuat"), ("SHOT_08", "pelanpelan"), ("SHOT_09", "sisa"), ("SHOT_10", "saat"),
         ("SHOT_11", "nah"), ("SHOT_12", "isinya"), ("SHOT_13", "selama"), ("SHOT_14", "saat"), ("SHOT_15", "magnetnya"),
         ("SHOT_16", "tarikan"), ("SHOT_17", "rice"), ("SHOT_18", "jadi"), ("SHOT_19", "itulah"), ("SHOT_20", "tombol$"),
         ("SHOT_21", "keprok")]
CUES = {"SHOT_02": ("trip", "hangat"), "SHOT_14": ("trip_start", "berhenti"), "SHOT_15": ("release", "lepas"),
        "SHOT_16": ("cut", "memutus"), "SHOT_19": ("press", "menekan"), "SHOT_20": ("press", "mendorong"),
        "SHOT_04": ("question", "matang"), "SHOT_10": ("dry", "habis")}
starts, t = [], 0.0
for sid, tok in LINES:
    w = find(tok, t); starts.append((sid, w["start"])); t = w["start"] + 0.01
total = caps[-1]["end"] + TAIL
bounds = []
for i, (sid, st) in enumerate(starts):
    a = 0.0 if i == 0 else max(bounds[-1][2], st - LEAD)
    b = (starts[i + 1][1] - LEAD) if i + 1 < len(starts) else total
    bounds.append((sid, a, b))
plan = json.loads((P / "shot_plan.json").read_text(encoding="utf-8"))
shots = {s["id"]: s for s in plan["shots"]}
if "SHOT_21" not in shots:
    s01 = shots["SHOT_01"]
    shots["SHOT_21"] = {**json.loads(json.dumps(s01)), "id": "SHOT_21", "beat": "outro",
        "new_information": "Penutup: rice cooker kembali memasak di dapur (callback ke SHOT_01) untuk seruan penutup.",
        "purpose": "Outro ad-lib 'KEPROK ATUH!' dari rekaman VO; menutup lingkaran visual.",
        "camera_angle_reason": "Komposisi sama dengan SHOT_01 sebagai penutup lingkaran cerita.",
        "camera_movement_reason": "Locked; hanya uap dan lampu cook yang hidup.",
        "transition_intent": "Akhir video; fade/akhir diatur di CapCut.", "claims": [], "reveal_technique": "none",
        "orientation_anchor": "Komposisi identik SHOT_01 (callback)"}
out_shots = []
for sid, a, b in bounds:
    s = shots[sid]
    s["start_frame"] = round(a * FPS) + 1
    s["end_frame"] = round(b * FPS)
    s["vo_start_s"], s["vo_end_s"] = round(a, 3), round(b, 3)
    s["narration"] = " ".join(c["text"] for c in caps if a - 1e-6 <= c["start"] < b - 1e-6)
    s["timing_status"] = "aligned to recorded VO (audio/voice over.mp3)"
    if sid in CUES:
        name, tok = CUES[sid]
        w = find(tok, a)
        s["cues"] = {name: round((w["start"] - a) / (b - a), 3), f"{name}_word": w["asr"], f"{name}_s": w["start"]}
    out_shots.append(s)
for i in range(1, len(out_shots)):          # make frames contiguous
    out_shots[i]["start_frame"] = out_shots[i - 1]["end_frame"] + 1
plan["shots"] = out_shots
plan["total_frames"] = out_shots[-1]["end_frame"]
plan["timing_status"] = "aligned to recorded VO"
plan["vo_file"] = "audio/voice over.mp3"; plan["vo_duration_s"] = raw["duration"]
(P / "shot_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
(VA / "word_captions.json").write_text(json.dumps({"source": "voice over.mp3", "method": "faster-whisper medium int8 word timestamps; recording is authoritative",
    "manual_review": "pending listen-check (low_confidence flags + ad-lib spellings)", "words": caps}, ensure_ascii=False, indent=1), encoding="utf-8")
srt = []
for i, c in enumerate(caps, 1):
    srt.append(f"{i}\n{ts(c['start'])} --> {ts(max(c['end'], c['start'] + 0.08))}\n{c['text']}\n")
(P / "postproduction" / "word_captions.srt").write_text("\n".join(srt), encoding="utf-8")
(P / "postproduction" / "word_captions.csv").write_text("index,start,end,text,prob,flag\n" + "\n".join(
    f"{i},{c['start']},{c['end']},\"{c['text']}\",{c['prob']},{c['flag']}" for i, c in enumerate(caps, 1)), encoding="utf-8")
rep = ["# VO timing report", "", f"Audio: `audio/voice over.mp3`, {raw['duration']:.2f} s. Film length incl. {TAIL}s tail: {total:.2f} s = {plan['total_frames']} frames @30 fps.", "",
       f"Words: {len(caps)} (low confidence < 0.5: {sum(1 for c in caps if c['flag'])}). Captions: `postproduction/word_captions.srt` (one word per cue).", "",
       "| Shot | Start s | End s | Dur s | Frames | VO | Cue |", "|---|---|---|---|---|---|---|"]
for s in out_shots:
    cue = ", ".join(f"{k}={v}" for k, v in s.get("cues", {}).items() if not k.endswith(("_s",)))
    rep.append(f"| {s['id']} | {s['vo_start_s']:.2f} | {s['vo_end_s']:.2f} | {s['vo_end_s'] - s['vo_start_s']:.2f} | {s['start_frame']}-{s['end_frame']} | {s['narration']} | {cue} |")
rep += ["", "Low-confidence words (listen-check):", ""] + [f"- {c['start']:.2f}s `{c['asr']}` ({c['prob']})" for c in caps if c["flag"]]
(P / "postproduction" / "VO_TIMING_REPORT.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
print("MATCHED", len(caps), "words", len(out_shots), "shots", plan["total_frames"], "frames")
for s in out_shots:
    print(s["id"], s["start_frame"], s["end_frame"], round(s["vo_end_s"] - s["vo_start_s"], 2), s.get("cues", ""), "|", s["narration"][:70])
