"""Finalize accurate VO-first alignment for tuyul-folklore.
Combines verified ffmpeg silencedetect + listen-checked clause boundaries (0-30.23s)
with faster-whisper word timestamps (30.53-82.91s) and updates shot_plan.json.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "postproduction" / "vo_alignment"
OUT.mkdir(parents=True, exist_ok=True)
FPS = 60
AUDIO_DURATION = 82.9126

# Listen-checked + silencedetect clause segments for SHOT_01..SHOT_07 (0.00-29.93s)
CLAUSE_SEGMENTS = [
    ("SHOT_01", 1, [(0.00, 2.21, "Pernah teu uang maraneh tabungan hilang,"), (2.59, 4.14, "padahal kamar sudah dikunci?")]),
    ("SHOT_02", 2, [(4.67, 5.17, "Tiba-tiba"), (5.39, 6.69, "selembar uang melayang,"), (6.97, 8.03, "hilang di sudut gelap!")]),
    ("SHOT_03", 3, [(8.48, 9.05, "INNAMMAA"), (9.05, 10.65, "SYUDUDU")]),
    ("SHOT_04", 4, [(11.13, 12.22, "Orang sering bilang,"), (12.46, 14.53, "itu ulah hantu kecil bernama tuyul.")]),
    ("SHOT_05", 5, [(15.10, 16.35, "Tapi nyaho gak kamu,"), (16.72, 20.43, "cerita tuyul baru viral sejak tahun 1929?")]),
    ("SHOT_06", 6, [(21.04, 22.79, "Maqoli inna..."), (23.30, 25.42, "inna qoli inna skalay.")]),
    ("SHOT_07", 7, [(26.31, 27.06, "Saat itu,"), (27.26, 29.93, "desa di Jawa sedang hidup tenang dari hasil kebun.")]),
]

# Spoken scripts for SHOT_08..SHOT_18 (verified against whisper + listen check)
SPOKEN_PART2 = {
    "SHOT_08": "Lalu datang krisis besar yang membuat harga gula jatuh tajam.",
    "SHOT_09": "Banyak pabrik tutup, dan uang di desa ikut menyusut.",
    "SHOT_10": "Warga bekerja keras di sawah, namun kantong mereka tetap kosong.",
    "SHOT_11": "Anehnya, di tengah susah, ada beberapa orang yang mendadak kaya.",
    "SHOT_12": "Dulu, warga desa belum melihat cara kerja harga dan pasar jauh.",
    "SHOT_13": "Mereka melihat hasil panen dengan mata, tapi uang menghilang tanpa jejak.",
    "SHOT_14": "Soalnya, terasa nggak masuk akal, orang membayangkan ada pencuri tak terlihat.",
    "SHOT_15": "Jadi, tuyul dipakai sebagai cerita untuk menjelaskan kekayaan yang terasa aneh.",
    "SHOT_16": "Cerita ini juga menyalahkan hantu, supaya warga tidak bertengkar dengan tetangga.",
    "SHOT_17": "Sekaligus mengingatkan bahwa harta yang serakah tidak membawa ketenangan.",
    "SHOT_18": "Jadi, saat krisis 1929 melanda, kisah tuyul lahir dari rasa bingung terhadap uang.",
}


def weight(word: str) -> float:
    clean = re.sub(r"[^a-z0-9]", "", word.lower())
    if clean == "1929":
        return 14.0
    return max(2.0, float(len(clean)))


def allocate_clause_words(shot_id: str, line_idx: int, clauses):
    out = []
    for c_start, c_end, text in clauses:
        toks = text.split()
        total_w = sum(weight(t) for t in toks)
        cur = c_start
        span = c_end - c_start
        for i, tok in enumerate(toks):
            dur = span * (weight(tok) / total_w)
            s_t = round(cur, 3)
            e_t = round(c_end if i == len(toks) - 1 else cur + dur, 3)
            if e_t <= s_t:
                e_t = round(s_t + 0.04, 3)
            out.append({
                "start": s_t,
                "end": e_t,
                "text": tok,
                "line": line_idx,
                "shot_id": shot_id,
                "prob": 1.0,
                "status": "silencedetect_clause_aligned",
            })
            cur += dur
    return out


def main():
    raw = json.loads((OUT / "whisper_words_raw.json").read_text(encoding="utf-8"))
    words = []
    for sid, lidx, clauses in CLAUSE_SEGMENTS:
        words.extend(allocate_clause_words(sid, lidx, clauses))

    # Extract whisper words from segment index 9 onwards (>= 29.9s)
    # Segment 9 is SHOT_08.. segment 20 is SHOT_18
    p2_segs = [s for s in raw["segments"] if s["start"] >= 29.8]
    # Flatten all p2 raw words
    p2_raw = [w for s in p2_segs for w in s["words"] if re.sub(r"[^a-z0-9]", "", w["word"].lower())]
    # Clamp first word of SHOT_08 ('Lalu') to actual speech onset 30.525s from silencedetect
    if p2_raw and p2_raw[0]["start"] < 30.525:
        p2_raw[0]["start"] = 30.525

    # Match sequentially against SPOKEN_PART2 words
    idx = 0
    for lidx, (sid, text) in enumerate(SPOKEN_PART2.items(), 8):
        toks = text.split()
        # Handle "ditengah" (1 whisper token) -> "di tengah" (2 script tokens) cleanly
        for tok in toks:
            clean_tok = re.sub(r"[^a-z0-9]", "", tok.lower())
            rw = p2_raw[idx]
            clean_rw = re.sub(r"[^a-z0-9]", "", rw["word"].lower())
            if clean_tok == "di" and clean_rw == "ditengah":
                mid = round((rw["start"] + rw["end"]) / 2, 3)
                words.append({"start": round(rw["start"], 3), "end": mid, "text": tok, "line": lidx, "shot_id": sid, "prob": rw["prob"], "status": "whisper_split"})
                # keep idx at ditengah for next token 'tengah'
                p2_raw[idx] = {"word": "tengah", "start": mid, "end": rw["end"], "prob": rw["prob"]}
                continue
            s_t = round(rw["start"], 3)
            e_t = round(rw["end"], 3)
            if sid == "SHOT_13" and clean_tok == "jejak" and e_t > 55.87:
                e_t = 55.87
            if sid == "SHOT_14" and clean_tok == "soalnya" and s_t < 56.48:
                s_t = 56.48
            words.append({"start": s_t, "end": max(e_t, round(s_t + 0.04, 3)), "text": tok, "line": lidx, "shot_id": sid, "prob": rw["prob"], "status": "matched"})
            idx += 1

    # Enforce strict monotonic non-overlapping bounds
    last_end = 0.0
    for w in words:
        w["start"] = max(w["start"], last_end)
        w["end"] = max(w["end"], round(w["start"] + 0.04, 3))
        last_end = w["end"]

    (OUT / "word_captions.json").write_text(
        json.dumps({
            "source": "voice over.mp3",
            "method": "hybrid: silencedetect + listen-checked clause alignment (SHOT_01-07) + faster-whisper medium word_timestamps (SHOT_08-18)",
            "manual_review": "listen-checked; verify fine word sync in CapCut",
            "words": words,
        }, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )

    lines = []
    parts = []
    all_lines = [(sid, " ".join(c[2] for c in clauses)) for sid, _, clauses in CLAUSE_SEGMENTS] + list(SPOKEN_PART2.items())
    for li, (sid, text) in enumerate(all_lines, 1):
        ws = [w for w in words if w["line"] == li]
        lines.append({"line": li, "shot_id": sid, "text": text, "start": ws[0]["start"], "end": ws[-1]["end"]})
        parts.append({"id": sid, "speech_start": ws[0]["start"], "speech_end": ws[-1]["end"], "text": " ".join(w["text"] for w in ws)})
    (OUT / "line_timing.json").write_text(json.dumps(lines, ensure_ascii=False, indent=1), encoding="utf-8")

    for i, p in enumerate(parts):
        p["cut_in"] = 0.0 if i == 0 else round((parts[i - 1]["speech_end"] + p["speech_start"]) / 2, 3)
    for i, p in enumerate(parts):
        p["cut_out"] = round(AUDIO_DURATION, 3) if i == len(parts) - 1 else parts[i + 1]["cut_in"]

    f = 0
    for p in parts:
        end_f = round(p["cut_out"] * FPS)
        p["start_frame"] = f + 1
        p["end_frame"] = max(end_f, f + max(1, round(FPS * 0.8)))
        p["frames"] = p["end_frame"] - p["start_frame"] + 1
        p["duration_s"] = round(p["frames"] / FPS, 2)
        f = p["end_frame"]

    (OUT / "shot_timing.json").write_text(
        json.dumps({"fps": FPS, "audio_duration": AUDIO_DURATION, "total_frames": f, "shots": parts}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )

    # Update shot_plan.json frame ranges and exact spoken narration
    plan_p = ROOT / "shot_plan.json"
    plan = json.loads(plan_p.read_text(encoding="utf-8"))
    plan["fps"] = FPS
    plan["total_frames"] = f
    part_map = {p["id"]: p for p in parts}
    for s in plan["shots"]:
        p = part_map[s["id"]]
        s["start_frame"] = p["start_frame"]
        s["end_frame"] = p["end_frame"]
        s["narration"] = p["text"]
        s["vo_speech_in"] = p["speech_start"]
        s["vo_speech_out"] = p["speech_end"]
    plan_p.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"FINALIZED {len(words)} words | total {f} frames ({f/FPS:.2f}s)")
    for p in parts:
        print(f"{p['id']} {p['duration_s']:5.2f}s ({p['start_frame']:4d}-{p['end_frame']:4d}) speech {p['speech_start']:6.2f}-{p['speech_end']:6.2f} | {p['text']}")


if __name__ == "__main__":
    main()
