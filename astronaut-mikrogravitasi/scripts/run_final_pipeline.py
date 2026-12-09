"""Unattended final pipeline, one shot at a time (user authorized batch mode on 19 Nov 2026: continue to the next shot
without waiting for CapCut confirmation). Per shot: Eevee render (60 fps preset, resumable) -> frame QA -> FFmpeg
encode of THIS shot only -> ffprobe check -> CapCut gate 'clip-ready' (WAITING_FOR_CAPCUT_IMPORT) -> handoff note.
Never concatenates shots. A failed shot is logged and skipped; the pipeline continues.
python scripts/run_final_pipeline.py [--wait-pid PID] SHOT_01 SHOT_02 ..."""
import hashlib, json, pathlib, shutil, subprocess, sys, time
from PIL import Image, ImageStat

PROJ = pathlib.Path(__file__).resolve().parents[1]
BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
GATE = pathlib.Path.home() / ".claude/skills/educational-3d-director/scripts/capcut_shot_gate.py"
FINAL = PROJ / "renders" / "final"
HANDOFF = PROJ / "postproduction" / "capcut_handoff"
LOG = FINAL / "pipeline_log.txt"
PLAN = json.loads((PROJ / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def pid_alive(pid):
    r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
    return str(pid) in r.stdout


def gate_plan():
    p = PROJ / "postproduction" / "capcut_gate_plan_60fps.json"
    p.write_text(json.dumps({"fps": 60, "note": "derived from shot_plan.json for 60 fps final clips",
                             "shots": [{"id": s["id"]} for s in PLAN["shots"]]}, indent=1), encoding="utf-8")
    return p


def qa(sid, rng):
    a, b = rng
    d = FINAL / sid
    missing, bad_size, dark, dups = [], [], [], 0
    prev = None
    for f in range(a, b + 1):
        p = d / f"f{f:04d}.png"
        if not p.exists() or p.stat().st_size == 0:
            missing.append(f); continue
        im = Image.open(p)
        if im.size != (1080, 1920):
            bad_size.append(f)
        g = im.convert("L")
        if ImageStat.Stat(g).mean[0] < 2:
            dark.append(f)
        h = hashlib.md5(g.resize((270, 480)).tobytes()).hexdigest()
        if h == prev:
            dups += 1
        prev = h
    res = {"shot": sid, "range_60": [a, b], "frames_expected": b - a + 1, "missing": missing, "bad_size": bad_size,
           "dark": dark, "consecutive_duplicates": dups}
    res["pass"] = not (missing or bad_size or dark) and dups <= (b - a) // 10
    (d / "qa.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def encode(sid, rng):
    a, b = rng
    out = FINAL / f"{sid}.mp4"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", "60", "-start_number", str(a),
           "-i", str(FINAL / sid / "f%04d.png"), "-frames:v", str(b - a + 1), "-c:v", "libx264", "-crf", "16",
           "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "60", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                         "stream=width,height,r_frame_rate,nb_read_frames", "-of", "json", str(out)],
                        capture_output=True, text=True, check=True)
    st = json.loads(pr.stdout)["streams"][0]
    ok = (st["width"], st["height"]) == (1080, 1920) and st["r_frame_rate"] == "60/1" and int(st["nb_read_frames"]) == b - a + 1
    return out, st, ok


def handoff(sid, clip, st, info):
    HANDOFF.mkdir(parents=True, exist_ok=True)
    dst = HANDOFF / clip.name
    shutil.copy2(clip, dst)
    s = SHOTS[sid]
    trim_in = (info["edit_in_60"] - info["range_60"][0]) / 60.0
    edit_len = (info["edit_out_60"] - info["edit_in_60"] + 1) / 60.0
    entry = (f"\n## {sid}\n- Klip: `{dst.name}` ({st['width']}x{st['height']}, 60 fps, {st['nb_read_frames']} frame, termasuk handle)\n"
             f"- Trim di CapCut: buang {trim_in:.3f} s di awal, pakai {edit_len:.3f} s (handle 0,2 s di tiap ujung)\n"
             f"- Posisi di timeline VO: {(s['start_frame'] - 1) / 30:.3f}–{s['end_frame'] / 30:.3f} s\n"
             f"- Narasi: {s['narration']}\n- Status: WAITING_FOR_CAPCUT_IMPORT (belum diimpor ke CapCut)\n")
    md = HANDOFF / "HANDOFF_SHOTS.md"
    if not md.exists():
        md.write_text("# Klip siap CapCut (60 fps)\n\nSetiap klip adalah SATU shot, tanpa teks, subtitle, atau audio. "
                      "Gabungkan, beri subtitle per kata, transisi, SFX, dan BGM hanya di CapCut. "
                      "Mode batch (lanjut ke shot berikutnya tanpa menunggu konfirmasi CapCut) diminta user pada 19 Nov 2026.\n",
                      encoding="utf-8")
    with md.open("a", encoding="utf-8") as fh:
        fh.write(entry)
    return dst


def keep_awake():
    """Prevent idle system sleep while this process runs (released automatically when it exits; no settings change)."""
    try:
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
        log("keep-awake held for pipeline lifetime")
    except Exception as e:  # non-Windows or API unavailable
        log(f"keep-awake unavailable: {e}")


def main():
    args = sys.argv[1:]
    keep_awake()
    if "--wait-pid" in args:
        i = args.index("--wait-pid"); pid = args[i + 1]; del args[i:i + 2]
        log(f"waiting for running render PID {pid}")
        while pid_alive(pid):
            time.sleep(30)
    gplan = gate_plan()
    status = PROJ / "postproduction" / "capcut_gate_status.json"
    summary = []
    for sid in args:
        t0 = time.time()
        src = PROJ / "scenes" / "shots_anim" / f"{sid}.blend"
        log(f"{sid} render start")
        r = subprocess.run([BLENDER, "-b", str(src), "--python", str(PROJ / "scripts" / "final_render.py")],
                           capture_output=True, text=True)
        tail = [l for l in r.stdout.splitlines() if l.startswith(("RENDER_DONE", "Error", "Traceback"))]
        log(f"{sid} blender exit {r.returncode} {tail[-1] if tail else ''}")
        info = json.loads((FINAL / sid / "render_info.json").read_text(encoding="utf-8"))
        q = qa(sid, info["range_60"])
        log(f"{sid} QA pass={q['pass']} missing={len(q['missing'])} dark={len(q['dark'])} dups={q['consecutive_duplicates']}")
        if not q["pass"]:
            summary.append({"shot": sid, "status": "FAILED_QA"}); continue
        try:
            clip, st, ok = encode(sid, info["range_60"])
        except subprocess.CalledProcessError as e:
            log(f"{sid} ENCODE FAILED {e}"); summary.append({"shot": sid, "status": "ENCODE_FAILED"}); continue
        log(f"{sid} encoded {clip.name} ok={ok} {st}")
        if not ok:
            summary.append({"shot": sid, "status": "MP4_CHECK_FAILED"}); continue
        dst = handoff(sid, clip, st, info)
        g = subprocess.run([sys.executable, str(GATE), "--plan", str(gplan), "--status-file", str(status), "--shot", sid,
                            "--action", "clip-ready", "--clip", str(dst)], capture_output=True, text=True)
        log(f"{sid} gate exit {g.returncode} {g.stderr.strip()[-200:]}")
        summary.append({"shot": sid, "status": "WAITING_FOR_CAPCUT_IMPORT" if g.returncode == 0 else "GATE_FAILED",
                        "clip": str(dst.relative_to(PROJ)), "minutes": round((time.time() - t0) / 60, 1)})
        (FINAL / "pipeline_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    log("PIPELINE_DONE " + json.dumps(summary))


if __name__ == "__main__":
    main()
