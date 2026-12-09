"""Merge Whisper word timestamps (seg1 + seg2 + full tail >= 31.3s) and silencedetect
interval for 'INNAMMAA SYUDUDUU!!' (9.15-10.91s), align all script words, and update
shot_plan.json frame ranges to match the recorded voice over.mp3 at 30 fps.
"""
import difflib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
ALIGN = ROOT / "postproduction" / "vo_alignment"
PLAN_PATH = ROOT / "shot_plan.json"
BRIEF_PATH = ROOT / "project_brief.json"


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def load_merged_rec():
    p1 = json.loads((ALIGN / "whisper_part1_words.json").read_text(encoding="utf-8"))
    raw = json.loads((ALIGN / "whisper_words_raw.json").read_text(encoding="utf-8"))

    # Merge hyphenated "Tiba" + "-tiba" if present
    def clean_tokens(toks):
        out = []
        for t in toks:
            txt = t["word"].strip()
            if not txt:
                continue
            if txt.startswith("-") and out:
                out[-1]["word"] = out[-1]["word"] + txt
                out[-1]["end"] = t["end"]
                out[-1]["prob"] = min(out[-1]["prob"], t["prob"])
            elif norm(txt):
                out.append(dict(t, word=txt))
        return out

    seg1 = clean_tokens(p1["seg1"])
    # INNAMMAA SYUDUDUU!! verified via ffmpeg silencedetect: 9.150s - 10.914s
    shout = [
        {"word": "INNAMMAA", "start": 9.150, "end": 9.850, "prob": 0.90, "tag": "silencedetect"},
        {"word": "SYUDUDUU!!", "start": 9.850, "end": 10.914, "prob": 0.90, "tag": "silencedetect"},
    ]
    seg2 = clean_tokens(p1["seg2"])
    tail = clean_tokens(
        [w for s in raw["segments"] for w in s["words"] if w["start"] >= 31.30]
    )
    return seg1 + shout + seg2 + tail, raw["duration"]


def main():
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    fps = int(plan["fps"])
    shots = plan["shots"]

    sw = []
    for li, s in enumerate(shots, 1):
        for w in s["narration"].split():
            sw.append((w, li, s["id"]))

    rec, audio_dur = load_merged_rec()
    a = [norm(w) for w, _, _ in sw]
    b = [norm(w["word"]) for w in rec]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(sw)

    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            r = rec[blk.b + k]
            status = r.get("tag", "matched")
            times[blk.a + k] = (r["start"], r["end"], r["prob"], status)

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                r = rec[j1 + k]
                times[i1 + k] = (r["start"], r["end"], r["prob"], "replaced:" + r["word"])

    for i, t in enumerate(times):
        if t is None:
            prev = next((times[j] for j in range(i - 1, -1, -1) if times[j]), (0.0, 0.0, 0.0, ""))
            nxt = next(
                (times[j] for j in range(i + 1, len(times)) if times[j]),
                (audio_dur, audio_dur, 0.0, ""),
            )
            run = []
            for j in range(i, len(times)):
                if times[j] is not None:
                    break
                run.append(j)
            lo = prev[1]
            hi = max(lo + 0.05 * len(run), nxt[0])
            span = (hi - lo) / len(run)
            for k, j in enumerate(run):
                s_t = round(lo + k * span, 3)
                e_t = round(max(s_t + 0.04, lo + (k + 1) * span), 3)
                times[j] = (s_t, e_t, 0.0, "interpolated")

    last_end = 0.0
    words = []
    for (w, li, sid), t in zip(sw, times):
        s_t = max(round(t[0], 3), last_end)
        e_t = max(round(t[1], 3), round(s_t + 0.04, 3))
        last_end = e_t
        words.append(
            {
                "start": s_t,
                "end": e_t,
                "text": w,
                "line": li,
                "shot_id": sid,
                "prob": t[2],
                "status": t[3],
            }
        )

    matched = sum(1 for w in words if w["status"] == "matched")
    flagged = [w for w in words if w["status"] != "matched"]

    (ALIGN / "word_captions.json").write_text(
        json.dumps(
            {
                "source": "voice over.mp3",
                "method": f"faster-whisper medium int8 (seg1+seg2+tail) + ffmpeg silencedetect for shout; matched {matched}/{len(words)} words",
                "manual_review": "recommended listen-check for flagged words",
                "flagged_words": [f"{w['text']}@{w['start']}s ({w['status']})" for w in flagged],
                "words": words,
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )

    lines = []
    parts = []
    for li, s in enumerate(shots, 1):
        ws = [w for w in words if w["line"] == li]
        lines.append({"line": li, "shot_id": s["id"], "text": s["narration"], "start": ws[0]["start"], "end": ws[-1]["end"]})
        parts.append({"id": s["id"], "speech_start": ws[0]["start"], "speech_end": ws[-1]["end"], "text": s["narration"]})
    (ALIGN / "line_timing.json").write_text(json.dumps(lines, ensure_ascii=False, indent=1), encoding="utf-8")

    dur = max(audio_dur, words[-1]["end"])
    for i, p in enumerate(parts):
        p["cut_in"] = 0.0 if i == 0 else round((parts[i - 1]["speech_end"] + p["speech_start"]) / 2, 3)
    for i, p in enumerate(parts):
        p["cut_out"] = round(dur + 0.30, 3) if i == len(parts) - 1 else parts[i + 1]["cut_in"]

    f = 0
    for s, p in zip(shots, parts):
        end_f = round(p["cut_out"] * fps)
        p["start_frame"] = f + 1
        p["end_frame"] = max(end_f, f + max(1, round(fps * 0.8)))
        p["frames"] = p["end_frame"] - p["start_frame"] + 1
        p["duration_s"] = round(p["frames"] / fps, 2)
        s["start_frame"] = p["start_frame"]
        s["end_frame"] = p["end_frame"]
        s["vo_start_s"] = p["speech_start"]
        s["vo_end_s"] = p["speech_end"]
        f = p["end_frame"]

    plan["total_frames"] = f
    PLAN_PATH.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    brief = json.loads(BRIEF_PATH.read_text(encoding="utf-8"))
    brief["voiceover_source"] = "voice over.mp3"
    brief["duration_seconds"] = round(f / fps, 2)
    brief["production_status"] = "phase_1_vo_locked"
    BRIEF_PATH.write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (ALIGN / "shot_timing.json").write_text(
        json.dumps({"fps": fps, "audio_duration": dur, "total_frames": f, "shots": parts}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )

    lc = [
        "# Listen-check VO Banaspati",
        "",
        f"Sumber: `voice over.mp3` ({dur:.2f} dtk). Matched exact: **{matched}/{len(words)}** kata.",
        "",
        "| Shot | Waktu VO | Durasi Shot | Frame (30 fps) | Naskah |",
        "|---|---|---|---|---|",
    ]
    for p in parts:
        lc.append(f"| {p['id']} | {p['speech_start']:.2f}–{p['speech_end']:.2f} dtk | {p['duration_s']:.2f} dtk | {p['start_frame']}–{p['end_frame']} | {p['text']} |")
    if flagged:
        lc += ["", "## Kata perlu cek ringan", ""]
        for w in flagged:
            lc.append(f"- `{w['shot_id']}` `{w['text']}` @ {w['start']:.2f}–{w['end']:.2f}s (`{w['status']}`)")
    (ALIGN / "LISTEN_CHECK.md").write_text("\n".join(lc) + "\n", encoding="utf-8")

    print(f"MATCHED {matched}/{len(words)} | total_frames={f} ({f/fps:.2f}s)")
    for w in flagged:
        print("FLAG:", w["shot_id"], w["text"], w["start"], w["status"])
    for p in parts:
        print(f"{p['id']} {p['duration_s']:5.2f}s ({p['start_frame']:4d}-{p['end_frame']:4d}) speech {p['speech_start']:6.2f}-{p['speech_end']:6.2f} | {p['text']}")


if __name__ == "__main__":
    main()
