"""Build the CapCut edit package from the aligned VO (faster-whisper medium word timestamps).
Inputs : postproduction/vo/vo_words_head.json (0-20 s, unprompted pass), postproduction/vo/vo_words_raw.json (full pass;
         it skipped 0-19 s), shot_plan.json.
Outputs: postproduction/vo/vo_words.json, postproduction/edit_decisions.csv, postproduction/word_captions.srt,
         postproduction/word_captions.csv. No video is assembled here: CapCut does all assembly."""
import csv, json
from pathlib import Path
P = Path(__file__).resolve().parent.parent
pp = P / "postproduction"
head = json.load(open(pp / "vo/vo_words_head.json", encoding="utf-8"))
full = json.load(open(pp / "vo/vo_words_raw.json", encoding="utf-8"))
VO_DUR = full["duration"]
words = [w for w in head if w["start"] < 19.15] + [w for w in full["words"] if w["start"] >= 19.15]
# fixes: proper noun spelling; non-narration shouts (low confidence, not in the script) are left out of captions
FIX = {"Ipon": "iPhone", "itu...": "itu"}
SHOUT = [(4.3, 5.9), (8.55, 9.9)]
REVIEW = {"maneh"}  # heard as Sundanese 'maneh' (= kamu) at low confidence; the script says kamu / -mu
for w in words:
    w["word"] = FIX.get(w["word"], w["word"])
    w["shout"] = any(a <= w["start"] < b for a, b in SHOUT)
    w["review"] = w["word"].strip(".,!?").lower() in REVIEW or w["prob"] < 0.5
json.dump({"audio": "voice over iphone satellite sos.mp3", "duration": VO_DUR, "words": words},
          open(pp / "vo/vo_words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def at(text, after=0.0):
    for w in words:
        if w["start"] >= after - 0.01 and w["word"].strip(".,!?").lower() == text.lower():
            return w["start"]
    raise SystemExit(f"word {text} after {after} not found")

# first spoken word of each shot's narration (in order)
starts = {}
cues = [("SHOT_01", "Bayangin", 0), ("SHOT_02", "kamu", 2.5), ("SHOT_03", "Ternyata", 10), ("SHOT_04", "Bukan", 14.5),
        ("SHOT_05", "Satelit", 19), ("SHOT_06", "Dan", 21.5), ("SHOT_07", "Jadi", 23.5), ("SHOT_08", "Pegang", 28),
        ("SHOT_09", "tapi", 31.5), ("SHOT_10", "Pohon", 35.5), ("SHOT_11", "Jalan", 39.5), ("SHOT_12", "Jadi", 43),
        ("SHOT_13", "Lalu", 47.5), ("SHOT_14", "Pesan", 52), ("SHOT_15", "Lewat", 56), ("SHOT_16", "Ini", 60.5),
        ("SHOT_17", "Sayangnya", 65), ("SHOT_18", "Tapi", 67.5)]
for sid, wd, aft in cues:
    starts[sid] = at(wd, aft)
plan = {s["id"]: s for s in json.load(open(P / "shot_plan.json", encoding="utf-8"))["shots"]}
ids = [c[0] for c in cues]
TAIL = 1.2   # hold after the last word before the fade-out
rows, t_prev = [], 0.0
for i, sid in enumerate(ids):
    t_in = 0.0 if i == 0 else round(max(starts[sid] - 0.15, t_prev), 2)
    if i:
        rows[-1]["timeline_out"] = t_in
    rows.append({"shot_id": sid, "timeline_in": t_in})
    t_prev = t_in
rows[-1]["timeline_out"] = round(min(VO_DUR, max(w["end"] for w in words)) + TAIL, 2)
for r in rows:
    s = plan[r["shot_id"]]
    clip = (s["end_frame"] - s["start_frame"] + 1) / 60.0
    slot = round(r["timeline_out"] - r["timeline_in"], 2)
    r.update(clip_s=round(clip, 2), slot_s=slot)
    sp = clip / slot
    if 0.97 <= sp <= 1.03:
        r["fit"] = "pakai apa adanya (1.0x)"; r["speed"] = 1.0; r["freeze_s"] = 0.0; r["trim_s"] = 0.0
    elif sp < 1:                                   # slot longer than clip
        speed = max(sp, 0.5)   # 60 fps source, 30 fps export: down to 0.5x stays smooth
        r["speed"] = round(speed, 2)
        r["freeze_s"] = round(slot - clip / speed, 2)
        r["trim_s"] = 0.0
        r["fit"] = f"speed {r['speed']}x" + (f" + freeze frame terakhir {r['freeze_s']} dtk" if r["freeze_s"] > 0.05 else "")
    else:                                          # slot shorter than clip
        speed = min(sp, 1.15)
        r["speed"] = round(speed, 2); r["freeze_s"] = 0.0
        r["trim_s"] = round(clip / speed - slot, 2)
        r["fit"] = f"speed {r['speed']}x" + (f" + potong akhir {r['trim_s']} dtk" if r["trim_s"] > 0.05 else "")
    seg = [w for w in words if r["timeline_in"] <= w["start"] < r["timeline_out"] and not w["shout"]]
    r["vo_text"] = " ".join(w["word"] for w in seg)
    r["narration_plan"] = s["narration"]
    r["transition_intent"] = s.get("transition_intent", "")
    r["scene_sfx"] = s.get("scene_sfx_capcut", "")
with open(pp / "edit_decisions.csv", "w", newline="", encoding="utf-8-sig") as f:
    cols = ["shot_id", "timeline_in", "timeline_out", "slot_s", "clip_s", "speed", "freeze_s", "trim_s", "fit", "vo_text",
            "narration_plan", "transition_intent", "scene_sfx"]
    wr = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); wr.writeheader(); wr.writerows(rows)

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
cap = [w for w in words if not w["shout"]]
with open(pp / "word_captions.srt", "w", encoding="utf-8") as fs, \
     open(pp / "word_captions.csv", "w", newline="", encoding="utf-8-sig") as fc:
    wc = csv.writer(fc); wc.writerow(["idx", "word", "start", "end", "confidence", "review"])
    for i, w in enumerate(cap):
        end = w["end"]
        if i + 1 < len(cap) and cap[i + 1]["start"] - end < 0.25:
            end = cap[i + 1]["start"]                 # no flicker between close words
        end = max(end, w["start"] + 0.12)
        fs.write(f"{i+1}\n{ts(w['start'])} --> {ts(end)}\n{w['word']}\n\n")
        wc.writerow([i + 1, w["word"], w["start"], round(end, 3), w["prob"], "CEK" if w["review"] else ""])
for r in rows:
    print(f"{r['shot_id']} {r['timeline_in']:6.2f}-{r['timeline_out']:6.2f} slot {r['slot_s']:5.2f} clip {r['clip_s']:4.2f}  {r['fit']}")
print("captions", len(cap), "review", sum(w["review"] for w in cap))
