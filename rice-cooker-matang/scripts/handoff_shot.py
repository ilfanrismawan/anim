"""After ONE shot's final render: frame QA -> encode that shot only (with handles + edit-length) -> CapCut handoff entry
-> gate status 'clip-ready'. Never concatenates shots. Never claims CapCut import.
python handoff_shot.py SHOT_XX"""
import sys, json, subprocess, pathlib
from PIL import Image, ImageStat
P = pathlib.Path(__file__).resolve().parents[1]
sid = sys.argv[1]
plan = json.loads((P / "shot_plan.json").read_text(encoding="utf-8"))
shot = next(s for s in plan["shots"] if s["id"] == sid)
src = P / "renders" / "final" / sid
info = json.loads((src / "render_info.json").read_text(encoding="utf-8"))
a, b = info["range_60"]; ein, eout = info["edit_in_60"], info["edit_out_60"]
out = P / "postproduction" / "capcut_handoff"; (out / "edit_length").mkdir(parents=True, exist_ok=True)
qa = {"shot": sid, "expected": b - a + 1, "missing": [], "bad_size": [], "near_black": [], "near_blank": [], "jumps": []}
prev = None
for f in range(a, b + 1):
    p = src / f"f{f:04d}.png"
    if not p.exists() or p.stat().st_size == 0:
        qa["missing"].append(f); continue
    im = Image.open(p).convert("RGB")
    if im.size != (1080, 1920): qa["bad_size"].append(f)
    small = im.resize((54, 96)); st = ImageStat.Stat(small)
    mean = sum(st.mean) / 3; std = sum(st.stddev) / 3
    if mean < 8: qa["near_black"].append(f)
    if std < 3: qa["near_blank"].append(f)
    if prev is not None:   # big frame-to-frame change inside one shot = possible pop/glitch
        diff = sum(abs(x - y) for x, y in zip(small.tobytes(), prev.tobytes())) / len(small.tobytes())
        if diff > 25: qa["jumps"].append([f, round(diff, 1)])
    prev = small
qa["ok"] = not (qa["missing"] or qa["bad_size"] or qa["near_black"] or qa["near_blank"])
(src / "qa.json").write_text(json.dumps(qa, indent=1), encoding="utf-8")
print("QA", json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in qa.items()}), flush=True)
if not qa["ok"]:
    sys.exit("QA failed; not encoding")

def enc(start, count, dst):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-start_number", str(start), "-i", str(src / "f%04d.png"),
           "-frames:v", str(count), "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "60", str(dst)]
    subprocess.run(cmd, check=True)
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                         "stream=width,height,r_frame_rate,nb_read_frames", "-of", "json", str(dst)], capture_output=True, text=True, check=True)
    return json.loads(pr.stdout)["streams"][0]
full = enc(a, b - a + 1, out / f"{sid}.mp4")
edit = enc(ein, eout - ein + 1, out / "edit_length" / f"{sid}.mp4")
print("ENCODED", sid, full, edit, flush=True)
dur_edit = (eout - ein + 1) / 60
handle_s = (ein - a) / 60
entry = (f"\n## {sid}\n- Klip: `{sid}.mp4` (1080x1920, 60 fps, {full['nb_read_frames']} frame, termasuk handle)\n"
         f"- Versi pas edit (handle dipotong): `edit_length/{sid}.mp4` ({edit['nb_read_frames']} frame = {dur_edit:.3f} s)\n"
         f"- Trim di CapCut (kalau pakai versi handle): buang {handle_s:.3f} s di awal, pakai {dur_edit:.3f} s\n"
         f"- Posisi di timeline VO: {shot['vo_start_s']:.3f}–{shot['vo_end_s']:.3f} s\n"
         f"- Narasi: {shot['narration']}\n"
         f"- QA frame: {qa['expected']} frame, 0 hilang/hitam/kosong; lonjakan antar-frame: {len(qa['jumps'])}\n"
         f"- Status: WAITING_FOR_CAPCUT_IMPORT (belum diimpor ke CapCut)\n")
h = out / "HANDOFF_SHOTS.md"
if not h.exists():
    h.write_text("# Klip siap CapCut (60 fps)\n\nSetiap klip adalah SATU shot, tanpa teks, subtitle, atau audio. "
                 "Gabungkan, beri subtitle per kata (`postproduction/word_captions.srt`), transisi, SFX, dan BGM hanya di CapCut. "
                 "Render bertahap: shot berikutnya baru dirender setelah user konfirmasi.\n", encoding="utf-8")
txt = h.read_text(encoding="utf-8")
if f"\n## {sid}\n" in txt:
    import re
    txt = re.sub(rf"\n## {sid}\n.*?(?=\n## |\Z)", entry.rstrip("\n"), txt, flags=re.S)
    h.write_text(txt + ("\n" if not txt.endswith("\n") else ""), encoding="utf-8")
else:
    h.write_text(txt + entry, encoding="utf-8")
gate = pathlib.Path(r"C:\Users\user\.claude\skills\educational-3d-director\scripts\capcut_shot_gate.py")
import tempfile
with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
    tf.write(json.dumps({**plan, "fps": info["fps"]}, ensure_ascii=False))
    gate_plan = pathlib.Path(tf.name)
try:
    subprocess.run([sys.executable, str(gate), "--plan", str(gate_plan), "--status-file", str(P / "postproduction" / "capcut_gate_status.json"),
                    "--shot", sid, "--action", "clip-ready", "--clip", str(out / f"{sid}.mp4"), "--width", "1080", "--height", "1920"], check=True)
finally:
    gate_plan.unlink(missing_ok=True)
print("HANDOFF_DONE", sid, flush=True)
