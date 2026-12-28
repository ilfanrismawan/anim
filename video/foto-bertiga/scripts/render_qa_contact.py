"""QA contact sheets for foto-bertiga shot scenes (low-res, NOT final render).

Per shot: 5 frames at 0/25/50/75/100% of its range, 25% res (270x480), 8 Eevee samples. Each frame gets a
red line at the top of the lower third (subtitle zone) and a label "S01 f123". Output:
  qa/contact_shots/contact_SXX.png   one strip per shot
  qa/contact_S01-S05.png ...          5 shots per sheet (rows)
Usage: blender -b --python scripts/render_qa_contact.py [-- S01 S02 ...]
"""
import pathlib
import subprocess
import sys

import bpy

ROOT = pathlib.Path(r"D:\Anim\video\foto-bertiga")
SCENES = ROOT / "scenes"
QA = ROOT / "qa"
TMP = QA / "tmp" / "contact"
STRIPS = QA / "contact_shots"
FONT = "C\\:/Windows/Fonts/arialbd.ttf"
PCT = 25
SAMPLES = 8
SAMPLES_DARK = {"S12": 32, "S13": 16}   # dim shots: more samples so QA noise is not mistaken for material


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def frames_of(sc):
    sf, ef = sc.frame_start, sc.frame_end
    return [round(sf + p * (ef - sf)) for p in (0, 0.25, 0.5, 0.75, 1.0)]


def render_shot(sid):
    bpy.ops.wm.open_mainfile(filepath=str(SCENES / f"shot_{sid}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage = PCT
    sc.eevee.taa_render_samples = SAMPLES_DARK.get(sid, SAMPLES)
    labelled = []
    for i, f in enumerate(frames_of(sc)):
        raw = TMP / f"{sid}_{i}_raw.png"
        sc.frame_set(f)
        sc.render.filepath = str(raw)
        bpy.ops.render.render(write_still=True)
        lab = TMP / f"{sid}_{i}.png"
        vf = ("drawbox=x=0:y=ih*2/3:w=iw:h=2:color=red@0.9:t=fill,"
              f"drawtext=fontfile='{FONT}':text='{sid} f{f}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-vf", vf, str(lab)])
        labelled.append(lab)
    out = STRIPS / f"contact_{sid}.png"
    ins = []
    for p in labelled:
        ins += ["-i", str(p)]
    run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", "hstack=inputs=5", str(out)])
    print(f"[qa] {out.name}", flush=True)
    return out


def sheets(sids):
    for k in range(0, len(sids), 5):
        grp = sids[k:k + 5]
        ins = []
        for s in grp:
            ins += ["-i", str(STRIPS / f"contact_{s}.png")]
        out = QA / f"contact_{grp[0]}-{grp[-1]}.png"
        fc = f"vstack=inputs={len(grp)}" if len(grp) > 1 else "null"
        run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, str(out)])
        print(f"[qa] sheet {out.name}", flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    TMP.mkdir(parents=True, exist_ok=True)
    STRIPS.mkdir(parents=True, exist_ok=True)
    sids = args or [f"S{i:02d}" for i in range(1, 26)]
    for sid in sids:
        for p in TMP.glob(f"{sid}_*.png"):
            p.unlink()
        render_shot(sid)
    allsids = sorted(p.stem.split("_")[1] for p in STRIPS.glob("contact_S*.png"))
    if len(allsids) == 25:
        sheets(allsids)


if __name__ == "__main__":
    main()
