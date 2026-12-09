"""Word-level VO alignment for Ketindihan.
1) faster-whisper (medium, int8, language=id, word_timestamps) on the recorded VO
2) match recognised words to the approved script words (difflib); unmatched script words get times
   interpolated between matched neighbours (flagged)
3) per-VO-line and per-shot timing (cuts in the silence between segments)
Outputs postproduction/vo_alignment/{whisper_words_raw.json, word_captions.json, line_timing.json, shot_timing.json}.
Word timing still needs a listen-check before subtitles are trusted (see manual_review)."""
import json, re, difflib, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIO = ROOT / "voice over ketindihan.mp3"
OUT = ROOT / "postproduction" / "vo_alignment"; OUT.mkdir(parents=True, exist_ok=True)
FPS = json.loads((ROOT / "render_config.json").read_text(encoding="utf-8"))["fps"]   # 60

sys.path.insert(0, str(ROOT / "scripts"))
SRC = (ROOT / "scripts" / "build_shot_plan.py").read_text(encoding="utf-8")
VO = eval(SRC[SRC.index("VO = ["): SRC.index("]\n", SRC.index("VO = [")) + 1].split("=", 1)[1])

# shot -> (vo line index (1-based), which part of the line). Parts split at natural sentence boundaries.
SPLITS = {1: ["Kamu terbangun tengah malam.", "Matamu terbuka."],
          4: ["Rasanya ada sosok di pojok kamar.", "Dadamu terasa berat, seperti ditindih."],
          9: ["Dari batang otak, dikirim pesan penahan", "ke saraf penggerak otot: \"diam dulu, ya.\""]}
SHOT_PARTS = [("S01", 1, 0), ("S02", 1, 1), ("S03", 2, 0), ("S04", 3, 0), ("S05", 4, 0), ("S06", 4, 1), ("S07", 5, 0),
              ("S08", 6, 0), ("S09", 7, 0), ("S10", 8, 0), ("S11", 9, 0), ("S12", 9, 1), ("S13", 10, 0), ("S14", 11, 0),
              ("S15", 12, 0), ("S16", 13, 0), ("S17", 14, 0), ("S18", 15, 0), ("S19", 16, 0), ("S20", 17, 0)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def script_words():
    """[(text, line_idx, part_idx)] in reading order."""
    out = []
    for li, line in enumerate(VO, 1):
        parts = SPLITS.get(li, [line])
        assert " ".join(parts).replace("  ", " ") == line, (li, parts, line)
        for pi, part in enumerate(parts):
            for w in part.split():
                out.append((w, li, pi))
    return out


def transcribe():
    raw_p = OUT / "whisper_words_raw.json"
    if raw_p.exists() and "--retranscribe" not in sys.argv:
        return json.loads(raw_p.read_text(encoding="utf-8"))
    from faster_whisper import WhisperModel
    model = WhisperModel("medium", device="cpu", compute_type="int8")
    prompt = " ".join(VO)            # vocabulary hint only; timings come from the audio
    segs, info = model.transcribe(str(AUDIO), language="id", word_timestamps=True, vad_filter=False,
                                  initial_prompt=prompt[:800], beam_size=5)
    raw = {"source": AUDIO.name, "model": "faster-whisper medium int8", "language": "id",
           "duration": info.duration, "segments": []}
    for s in segs:
        raw["segments"].append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(),
                                "words": [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                                           "prob": round(w.probability, 3)} for w in s.words]})
    raw_p.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    return raw


def main():
    raw = transcribe()
    rec = [w for s in raw["segments"] for w in s["words"] if norm(w["word"])]
    sw = script_words()
    a = [norm(w) for w, _, _ in sw]; b = [norm(w["word"]) for w in rec]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(sw)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            r = rec[blk.b + k]; times[blk.a + k] = (r["start"], r["end"], r["prob"], "matched")
    # fuzzy pass for replaced words (e.g. spelling differences) inside 'replace' opcodes of equal length
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                r = rec[j1 + k]; times[i1 + k] = (r["start"], r["end"], r["prob"], "replaced:" + r["word"])
    matched = sum(1 for t in times if t and t[3] == "matched")
    # interpolate gaps
    for i, t in enumerate(times):
        if t is None:
            prev = next((times[j] for j in range(i - 1, -1, -1) if times[j]), (0, 0, 0, ""))
            nxt = next((times[j] for j in range(i + 1, len(times)) if times[j]), (raw["duration"], raw["duration"], 0, ""))
            run = []
            for j in range(i, len(times)):          # contiguous run of unmatched words only
                if times[j] is not None:
                    break
                run.append(j)
            span = (nxt[0] - prev[1]) / (len(run) + 1e-9)
            for k, j in enumerate(run):
                times[j] = (round(prev[1] + k * span, 3), round(prev[1] + (k + 1) * span, 3), 0.0, "interpolated")
    words = [{"start": t[0], "end": t[1], "text": w, "line": li, "part": pi, "prob": t[2], "status": t[3]}
             for (w, li, pi), t in zip(sw, times)]
    flagged = [w for w in words if w["status"] != "matched"]
    (OUT / "word_captions.json").write_text(json.dumps({
        "source": AUDIO.name, "method": f"faster-whisper medium int8, word_timestamps; script-matched {matched}/{len(words)} words",
        "manual_review": "pending listen-check", "flagged_words": [f"{w['text']}@{w['start']}s ({w['status']})" for w in flagged],
        "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")
    # per line
    lines = []
    for li in range(1, len(VO) + 1):
        ws = [w for w in words if w["line"] == li]
        lines.append({"line": li, "text": VO[li - 1], "start": ws[0]["start"], "end": ws[-1]["end"]})
    (OUT / "line_timing.json").write_text(json.dumps(lines, ensure_ascii=False, indent=1), encoding="utf-8")
    # per shot: speech span of its part; cut = middle of the silence before the next part
    parts = []
    for sid, li, pi in SHOT_PARTS:
        ws = [w for w in words if w["line"] == li and w["part"] == pi]
        parts.append({"id": sid, "speech_start": ws[0]["start"], "speech_end": ws[-1]["end"],
                      "text": " ".join(w["text"] for w in ws)})
    dur = raw["duration"]
    for i, p in enumerate(parts):
        p["cut_in"] = 0.0 if i == 0 else round((parts[i - 1]["speech_end"] + p["speech_start"]) / 2, 3)
    for i, p in enumerate(parts):
        p["cut_out"] = round(dur + 0.6, 3) if i == len(parts) - 1 else parts[i + 1]["cut_in"]
    f = 0
    for p in parts:
        end_f = round(p["cut_out"] * FPS)
        p["start_frame"], p["end_frame"] = f + 1, max(end_f, f + FPS * 4 // 5)
        p["frames"] = p["end_frame"] - p["start_frame"] + 1; p["duration_s"] = round(p["frames"] / FPS, 2)
        f = p["end_frame"]
    (OUT / "shot_timing.json").write_text(json.dumps({"fps": FPS, "audio_duration": dur, "total_frames": f, "shots": parts},
                                                     ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"MATCHED {matched}/{len(words)}  audio {dur:.2f}s  total {f} frames")
    for w in flagged:
        print("FLAG", w["text"], w["start"], w["status"])
    for p in parts:
        print(f"{p['id']} {p['duration_s']:5.2f}s  speech {p['speech_start']:6.2f}-{p['speech_end']:6.2f}  {p['text']}")


if __name__ == "__main__":
    main()
