"""Word-level VO alignment for banaspati-folklore.
1) faster-whisper (medium, int8, language=id, word_timestamps) on voice over.mp3
2) match recognised words to the approved script words (difflib); unmatched script words
   get interpolated times between matched neighbours (flagged for listen-check)
3) compute per-VO-line and per-shot timing (cuts at silence midpoints between lines)
Outputs postproduction/vo_alignment/{whisper_words_raw.json, word_captions.json, line_timing.json, shot_timing.json}.
"""
import difflib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIO = ROOT / "voice over.mp3"
OUT = ROOT / "postproduction" / "vo_alignment"
OUT.mkdir(parents=True, exist_ok=True)
BRIEF = json.loads((ROOT / "project_brief.json").read_text(encoding="utf-8"))
FPS = int(BRIEF["fps"])
PLAN = json.loads((ROOT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = [(s["id"], s["narration"]) for s in PLAN["shots"]]


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def script_words():
    """[(text, shot_idx, shot_id)] in reading order."""
    out = []
    for idx, (sid, line) in enumerate(SHOTS, 1):
        for w in line.split():
            out.append((w, idx, sid))
    return out


def transcribe():
    raw_p = OUT / "whisper_words_raw.json"
    if raw_p.exists() and "--retranscribe" not in sys.argv:
        return json.loads(raw_p.read_text(encoding="utf-8"))
    from faster_whisper import WhisperModel

    model = WhisperModel("medium", device="cpu", compute_type="int8")
    prompt = " ".join(line for _, line in SHOTS)
    segs, info = model.transcribe(
        str(AUDIO),
        language="id",
        word_timestamps=True,
        vad_filter=False,
        initial_prompt=prompt[:800],
        beam_size=5,
    )
    raw = {
        "source": AUDIO.name,
        "model": "faster-whisper medium int8",
        "language": "id",
        "duration": round(info.duration, 4),
        "segments": [],
    }
    for s in segs:
        raw["segments"].append(
            {
                "start": round(s.start, 3),
                "end": round(s.end, 3),
                "text": s.text.strip(),
                "words": [
                    {
                        "word": w.word.strip(),
                        "start": round(w.start, 3),
                        "end": round(w.end, 3),
                        "prob": round(w.probability, 3),
                    }
                    for w in s.words
                ],
            }
        )
    raw_p.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    return raw


def main():
    raw = transcribe()
    rec = [w for s in raw["segments"] for w in s["words"] if norm(w["word"])]
    sw = script_words()
    a = [norm(w) for w, _, _ in sw]
    b = [norm(w["word"]) for w in rec]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(sw)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            r = rec[blk.b + k]
            times[blk.a + k] = (r["start"], r["end"], r["prob"], "matched")
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                r = rec[j1 + k]
                times[i1 + k] = (r["start"], r["end"], r["prob"], "replaced:" + r["word"])
    matched = sum(1 for t in times if t and t[3] == "matched")

    # Interpolate unmatched gaps cleanly and enforce monotonic non-overlapping bounds
    for i, t in enumerate(times):
        if t is None:
            prev = next((times[j] for j in range(i - 1, -1, -1) if times[j]), (0.0, 0.0, 0.0, ""))
            nxt = next(
                (times[j] for j in range(i + 1, len(times)) if times[j]),
                (raw["duration"], raw["duration"], 0.0, ""),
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
                e_t = round(max(s_t + 0.02, lo + (k + 1) * span), 3)
                times[j] = (s_t, e_t, 0.0, "interpolated")

    # Ensure strictly monotonic start >= prev_end and end > start for SRT compliance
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

    flagged = [w for w in words if w["status"] != "matched"]
    (OUT / "word_captions.json").write_text(
        json.dumps(
            {
                "source": AUDIO.name,
                "method": f"faster-whisper medium int8, word_timestamps; script-matched {matched}/{len(words)} words",
                "manual_review": "pending listen-check",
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
    for li, (sid, text) in enumerate(SHOTS, 1):
        ws = [w for w in words if w["line"] == li]
        lines.append({"line": li, "shot_id": sid, "text": text, "start": ws[0]["start"], "end": ws[-1]["end"]})
        parts.append(
            {
                "id": sid,
                "speech_start": ws[0]["start"],
                "speech_end": ws[-1]["end"],
                "text": " ".join(w["text"] for w in ws),
            }
        )
    (OUT / "line_timing.json").write_text(json.dumps(lines, ensure_ascii=False, indent=1), encoding="utf-8")

    dur = max(raw["duration"], words[-1]["end"])
    for i, p in enumerate(parts):
        p["cut_in"] = 0.0 if i == 0 else round((parts[i - 1]["speech_end"] + p["speech_start"]) / 2, 3)
    for i, p in enumerate(parts):
        p["cut_out"] = round(dur + 0.5, 3) if i == len(parts) - 1 else parts[i + 1]["cut_in"]

    f = 0
    for p in parts:
        end_f = round(p["cut_out"] * FPS)
        p["start_frame"] = f + 1
        p["end_frame"] = max(end_f, f + max(1, round(FPS * 0.8)))
        p["frames"] = p["end_frame"] - p["start_frame"] + 1
        p["duration_s"] = round(p["frames"] / FPS, 2)
        f = p["end_frame"]

    (OUT / "shot_timing.json").write_text(
        json.dumps({"fps": FPS, "audio_duration": dur, "total_frames": f, "shots": parts}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )

    print(f"MATCHED {matched}/{len(words)}  audio {dur:.2f}s  total {f} frames ({f/FPS:.2f}s)")
    print("RAW_TRANSCRIPT:")
    for seg in raw["segments"]:
        print(f"  [{seg['start']:6.2f}-{seg['end']:6.2f}] {seg['text']}")
    for w in flagged:
        print("FLAG", w["shot_id"], w["text"], w["start"], w["status"])
    for p in parts:
        print(f"{p['id']} {p['duration_s']:5.2f}s ({p['start_frame']:4d}-{p['end_frame']:4d}) speech {p['speech_start']:6.2f}-{p['speech_end']:6.2f} | {p['text']}")


if __name__ == "__main__":
    main()
