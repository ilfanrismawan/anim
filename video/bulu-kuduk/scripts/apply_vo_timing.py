"""Lock shot_plan.json to the real VO: narration = owner's final script text, frames = shot_timing.json.
Also writes word-level SRT (one word per cue) and line-level SRT for CapCut from word_captions.json.
Usage: python scripts/apply_vo_timing.py
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
VA = ROOT / "postproduction" / "vo_alignment"
timing = json.loads((VA / "shot_timing.json").read_text(encoding="utf-8"))
caps = json.loads((VA / "word_captions.json").read_text(encoding="utf-8"))
plan_p = ROOT / "shot_plan.json"
plan = json.loads(plan_p.read_text(encoding="utf-8"))
by_id = {s["id"]: s for s in timing["shots"]}

for s in plan["shots"]:
    t = by_id[s["id"]]
    s["narration"] = t["text"]
    s["vo_text_spoken_here"] = t["text"]
    s["start_frame"], s["end_frame"], s["duration_s"] = t["start_frame"], t["end_frame"], t["duration_s"]
    s["vo_speech_s"] = [t["speech_start"], t["speech_end"]]
    s["vo_cut_s"] = [t["cut_in"], t["cut_out"]]
    s["timing_status"] = "vo_aligned (faster-whisper words; listen-check dikonfirmasi 28 Nov 2026)"
plan["total_frames"] = timing["total_frames"]
plan["duration_s"] = round(timing["total_frames"] / timing["fps"], 2)
plan["voiceover"] = {"file": "voice over.mp3", "duration_s": timing["audio_duration"]}
plan["status"] = "Fase 1 terkunci ke VO asli (28 Nov 2026); listen-check DIKONFIRMASI pemilik channel; Fase 2 aset"
plan_p.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")


if "--srt" not in sys.argv:
    print("plan locked:", plan["duration_s"], "s,", len(plan["shots"]), "shots; SRT dilewati (pakai --srt setelah listen-check)")
    sys.exit(0)


def ts(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


words = caps["words"]
srt = []
for i, w in enumerate(words, 1):
    end = min(w["end"], words[i]["start"]) if i < len(words) else w["end"]
    end = max(end, w["start"] + 0.08)
    srt.append(f"{i}\n{ts(w['start'])} --> {ts(end)}\n{w['text']}\n")
out = ROOT / "postproduction" / "capcut_handoff"
out.mkdir(parents=True, exist_ok=True)
(out / "subtitles_bulu_kuduk_per_kata.srt").write_text("\n".join(srt), encoding="utf-8")
lines = []
for i, t in enumerate(timing["shots"], 1):
    lines.append(f"{i}\n{ts(t['speech_start'])} --> {ts(t['speech_end'])}\n{t['text']}\n")
(out / "subtitles_bulu_kuduk_per_kalimat.srt").write_text("\n".join(lines), encoding="utf-8")
print("plan locked:", plan["duration_s"], "s,", len(plan["shots"]), "shots; SRT written")
