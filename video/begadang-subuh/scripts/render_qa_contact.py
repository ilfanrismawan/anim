"""QA contact sheets for begadang-subuh shot scenes (low-res, NOT final render).

Per shot: 5 frames spread over its range (at least one per camera cut), 25% res (270x480), Eevee samples per shot.
Each frame gets a red line at the top of the lower third (subtitle zone) and a label "S01 f123". Output:
  qa/contact_shots/contact_SXX.png   one strip per shot
  qa/contact_<first>-<last>.png      all requested shots stacked
Usage: blender -b --python scripts/render_qa_contact.py [-- S01 S02 ...]
"""
import pathlib
import subprocess
import sys

import bpy

ROOT = pathlib.Path(r"D:\Anim\video\begadang-subuh")
SCENES = ROOT / "scenes"
QA = ROOT / "qa"
TMP = QA / "tmp" / "contact"
STRIPS = QA / "contact_shots"
FONT = "C\\:/Windows/Fonts/arialbd.ttf"
PCT = 25
SAMPLES = 12
SAMPLES_DARK = {"S01": 24, "S02": 16, "S03A": 16, "S03B": 16, "S07": 16, "S08A": 24, "S08B": 32, "S09": 24, "S10": 24, "S11": 24, "S12": 32, "S13": 16, "S14": 16, "S16": 16, "S17": 16, "S20": 24, "S22": 24}
N = 5


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def frames_of(sc):
    sf, ef = sc.frame_start, sc.frame_end
    cuts = sorted(m.frame for m in sc.timeline_markers if m.camera)
    segs = list(zip([sf] + [c for c in cuts if c > sf], [c - 1 for c in cuts if c > sf] + [ef])) if cuts else [(sf, ef)]
    per = [1] * len(segs)
    for k in range(N - len(segs)):           # spread the remaining frames by segment length
        lens = [(b - a + 1) / (per[i] + 1) for i, (a, b) in enumerate(segs)]
        per[lens.index(max(lens))] += 1
    out = []
    for (a, b), n in zip(segs, per):
        out += [round(a + (b - a) * (i + 0.5) / n) for i in range(n)]
    return out[:max(N, len(segs))]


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
    run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", f"hstack=inputs={len(labelled)}", str(out)])
    print(f"[qa] {out.name}", flush=True)
    return out


def sheet(sids):
    ins = []
    for s in sids:
        ins += ["-i", str(STRIPS / f"contact_{s}.png")]
    out = QA / f"contact_{sids[0]}-{sids[-1]}.png"
    # strips can differ in width (more cuts than N) -> pad to the widest before stacking
    fc = "".join(f"[{i}:v]pad=1350:480:0:0:black[p{i}];" for i in range(len(sids)))
    fc += "".join(f"[p{i}]" for i in range(len(sids))) + f"vstack=inputs={len(sids)}"
    if len(sids) == 1:
        fc = "[0:v]pad=1350:480:0:0:black"
    run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, str(out)])
    print(f"[qa] sheet {out.name}", flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    TMP.mkdir(parents=True, exist_ok=True)
    STRIPS.mkdir(parents=True, exist_ok=True)
    sids = args or ["S01", "S02", "S03A", "S03B", "S04", "S05"]
    for sid in sids:
        for p in TMP.glob(f"{sid}_*.png"):
            p.unlink()
        render_shot(sid)
    sheet(sids)


if __name__ == "__main__":
    main()
