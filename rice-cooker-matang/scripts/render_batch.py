"""Sequential resumable batch runner: final Eevee render + CapCut handoff per shot.

Usage:
    python scripts/render_batch.py SHOT_03 SHOT_04 ... SHOT_17
"""
import datetime
import json
import pathlib
import subprocess
import sys

PROJ = pathlib.Path(__file__).resolve().parents[1]
BLENDER = pathlib.Path(r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe")
FINAL_DIR = PROJ / "renders" / "final"
HANDOFF_DIR = PROJ / "postproduction" / "capcut_handoff"
BATCH_LOG = FINAL_DIR / "batch_status.log"


def log(msg: str) -> None:
    line = f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    with BATCH_LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def already_done(sid: str) -> bool:
    qa_path = FINAL_DIR / sid / "qa.json"
    mp4_path = HANDOFF_DIR / f"{sid}.mp4"
    edit_mp4 = HANDOFF_DIR / "edit_length" / f"{sid}.mp4"
    if not (qa_path.exists() and mp4_path.exists() and edit_mp4.exists()):
        return False
    try:
        return bool(json.loads(qa_path.read_text(encoding="utf-8")).get("ok"))
    except Exception:
        return False


def main() -> int:
    shots = sys.argv[1:]
    if not shots:
        print("Usage: python scripts/render_batch.py SHOT_03 ...", file=sys.stderr)
        return 2
    if not BLENDER.is_file():
        print(f"Blender not found: {BLENDER}", file=sys.stderr)
        return 1

    log(f"BATCH_START shots={','.join(shots)}")
    for sid in shots:
        if already_done(sid):
            log(f"SKIP {sid} (already QA-ok and encoded)")
            continue
        blend = PROJ / "scenes" / "shots" / f"{sid}.blend"
        if not blend.is_file():
            log(f"ERROR {sid}: missing {blend}")
            return 1

        render_log = FINAL_DIR / f"{sid}_render.log"
        log(f"RENDER_START {sid}")
        with render_log.open("w", encoding="utf-8") as lf:
            res = subprocess.run(
                [str(BLENDER), "-b", str(blend), "--python", str(PROJ / "scripts" / "final_render.py")],
                cwd=str(PROJ),
                stdout=lf,
                stderr=subprocess.STDOUT,
            )
        if res.returncode != 0:
            log(f"RENDER_FAIL {sid} exit={res.returncode} (see {render_log})")
            return res.returncode

        log(f"HANDOFF_START {sid}")
        ho = subprocess.run(
            [sys.executable, str(PROJ / "scripts" / "handoff_shot.py"), sid],
            cwd=str(PROJ),
            capture_output=True,
            text=True,
        )
        if ho.stdout:
            print(ho.stdout.strip(), flush=True)
        if ho.returncode != 0:
            if ho.stderr:
                print(ho.stderr.strip(), file=sys.stderr, flush=True)
            log(f"HANDOFF_FAIL {sid} exit={ho.returncode}")
            return ho.returncode

        log(f"SHOT_DONE {sid}")

    log("BATCH_DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
