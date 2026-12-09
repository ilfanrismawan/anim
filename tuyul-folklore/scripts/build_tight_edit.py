"""Tight-cut edit package for tuyul-folklore (NEXT_VIDEO_PLAN bagian A).

- Rapatkan jeda antar kalimat: tiap jeda dipotong jadi maks MAX_GAP detik.
- Buang beat reaksi kedua (baris 6, "Maqoli inna...") sesuai aturan learnings #7.
- Tiap shot dipasangkan dengan potongan VO yang sama (waktu klip = waktu VO asli,
  karena tiap SHOT_xx.mp4 dimulai di start_seconds shot itu), jadi sinkron tetap terjaga.

Output (postproduction/tight_edit/):
  tight_cut_list.csv      in/out per klip + posisi di timeline baru
  word_captions_tight.srt subtitle per kata yang sudah dipindah ke timeline baru
  voice_over_tight.wav    VO yang sudah dirapatkan (referensi / boleh diimpor ke CapCut)
Video shot TIDAK digabung di sini; penyusunan tetap di CapCut.
"""
import csv
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
PP = ROOT / "postproduction"
OUT = PP / "tight_edit"
OUT.mkdir(exist_ok=True)

MAX_GAP = 0.25      # jeda maksimal antar kalimat di timeline baru (dtk)
DROP_LINES = {6}    # beat reaksi kedua
TAIL_HOLD = 1.5     # tahan frame terakhir SHOT_18 untuk overlay "Part 2"

lines = json.loads((PP / "vo_alignment" / "line_timing.json").read_text(encoding="utf-8"))
words = json.loads((PP / "vo_alignment" / "word_captions.json").read_text(encoding="utf-8"))["words"]
shots = {r["shot_id"]: r for r in csv.DictReader((PP / "edit_decisions.csv").open(encoding="utf-8-sig"))}
vo_end = 82.9167

kept = [l for l in lines if l["line"] not in DROP_LINES]
segs = []  # (line, src_in, src_out) on the original VO timeline
for i, l in enumerate(kept):
    prev_end = kept[i - 1]["end"] if i else 0.0
    next_start = kept[i + 1]["start"] if i + 1 < len(kept) else vo_end
    pre = min(l["start"] - prev_end, MAX_GAP / 2) if i else 0.0
    post = min(next_start - l["end"], MAX_GAP / 2)
    segs.append((l, round(l["start"] - pre, 3), round(l["end"] + post, 3)))

rows, t = [], 0.0
for l, a, b in segs:
    sh = shots[l["shot_id"]]
    s0 = float(sh["start_seconds"])
    dur = b - a
    rows.append({
        "shot_id": l["shot_id"], "line": l["line"],
        "timeline_in": round(t, 3), "timeline_out": round(t + dur, 3),
        "vo_src_in": a, "vo_src_out": b,
        # klip mulai di frame shot (pembulatan frame bisa bikin selisih ~2 ms) -> clamp ke 0
        "clip_in": max(0.0, round(a - s0, 3)), "clip_out": round(b - s0, 3),
        "duration": round(dur, 3), "text": l["text"],
    })
    t += dur
rows[-1]["note"] = f"tahan frame terakhir +{TAIL_HOLD}s untuk overlay Part 2"
total = t + TAIL_HOLD

with (OUT / "tight_cut_list.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["note"])
    w.writeheader()
    for r in rows:
        w.writerow(r)


def remap(x):
    acc = 0.0
    for l, a, b in segs:
        if a <= x <= b:
            return acc + (x - a)
        acc += b - a
    return None


def ts(x):
    ms = round(x * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


n, srt = 0, []
for wd in words:
    if wd["line"] in DROP_LINES:
        continue
    a, b = remap(wd["start"]), remap(wd["end"])
    if a is None or b is None:
        raise SystemExit(f"kata di luar segmen: {wd}")
    n += 1
    srt.append(f"{n}\n{ts(a)} --> {ts(b)}\n{wd['text']}\n")
(OUT / "word_captions_tight.srt").write_text("\n".join(srt), encoding="utf-8")

# VO rapat: potong segmen dari voice over.mp3 lalu sambung (audio saja).
parts = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}];" for i, (_, a, b) in enumerate(segs))
cat = "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ROOT / "voice over.mp3"),
                "-filter_complex", parts + cat, "-map", "[out]", "-ar", "48000",
                str(OUT / "voice_over_tight.wav")], check=True)

summary = {"original_s": vo_end, "tight_speech_s": round(t, 3), "with_tail_hold_s": round(total, 3),
           "saved_s": round(vo_end - t, 3), "dropped_lines": sorted(DROP_LINES), "max_gap_s": MAX_GAP,
           "caption_words": n}
(OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(json.dumps(summary, indent=1))
