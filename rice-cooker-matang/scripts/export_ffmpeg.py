"""Reproducible final FFmpeg export for rice-cooker-matang (1080x1920, 60 fps, H.264 + AAC).

Uses the 21 handle-included clips (postproduction/capcut_handoff/SHOT_XX.mp4) so 0.30 s
xfade transitions borrow 9 frames (0.15 s) from each side's 12-frame handle, keeping total
duration at exactly 4150 frames (69.167 s) and locking 100% sync with VO, SFX, and captions.

Outputs in postproduction/final_export/:
  - word_captions.ass
  - rice_cooker_matang_clean_nocap.mp4  (transitions + VO + BGM + SFX + Transition SFX, no captions)
  - rice_cooker_matang_final.mp4        (full export with burned-in word-by-word captions)
"""
import json
import pathlib
import subprocess
import sys

PROJ = pathlib.Path(__file__).resolve().parents[1]
POST = PROJ / "postproduction"
HANDOFF = POST / "capcut_handoff"
OUT = POST / "final_export"
PLAN = PROJ / "shot_plan.json"
WORDS_JSON = POST / "vo_alignment" / "word_captions.json"
VO = PROJ / "audio" / "voice over.mp3"
SFX_SCENE = POST / "sfx" / "sfx_scene_stem.wav"
SFX_TRANS = POST / "sfx" / "sfx_transition_stem.wav"
BGM = POST / "sfx" / "bgm_calm_ambient.wav"

HANDLE_F = 12       # 6 authored frames * 2 = 12 frames @60fps on each side
TR_HALF_F = 9       # 9 frames borrowed from each side -> 18 frames = 0.300 s transition
TR_DUR_S = (2 * TR_HALF_F) / 60.0

TRANSITIONS = {
    "SHOT_04": "fade",
    "SHOT_05": "zoomin",
    "SHOT_07": "fade",
    "SHOT_10": "zoomin",
    "SHOT_16": "fade",
    "SHOT_18": "fade",
    "SHOT_20": "fade",
}


def ass_time(sec: float) -> str:
    cs = max(0, round(sec * 100))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, c = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


def build_ass(total_s: float) -> pathlib.Path:
    words = json.loads(WORDS_JSON.read_text(encoding="utf-8"))["words"]
    header = """[Script Info]
Title: Rice Cooker Matang
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,Segoe UI,78,&H00FFFFFF,&H000000FF,&H00121212,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,410,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for i, w in enumerate(words):
        st = float(w["start"])
        en = words[i + 1]["start"] if i + 1 < len(words) and words[i + 1]["start"] - w["end"] < 0.35 else float(w["end"])
        nxt = float(words[i + 1]["start"]) if i + 1 < len(words) else total_s
        en = min(max(en, st + 0.12), nxt, total_s)
        if en <= st:
            continue
        txt = str(w["text"]).replace("{", r"\{").replace("}", r"\}")
        if txt.upper().startswith(("INNAMMA", "SYUDUDUU", "KEPROK", "ATUH")):
            txt = r"{\c&H0048D8FF&\fscx108\fscy108}" + txt
        lines.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Word,,0,0,0,,{txt}\n")
    ass_path = OUT / "word_captions.ass"
    ass_path.write_text("".join(lines), encoding="utf-8")
    return ass_path


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    shots = plan["shots"]
    total_frames = sum((int(s["end_frame"]) - int(s["start_frame"]) + 1) * 2 for s in shots)
    total_s = total_frames / 60.0
    ass_path = build_ass(total_s)

    # Group shots into contiguous hard-cut runs separated by TRANSITIONS
    runs = []
    cur = []
    for idx, s in enumerate(shots):
        cur.append((idx, s))
        if s["id"] in TRANSITIONS or idx == len(shots) - 1:
            runs.append((cur, TRANSITIONS.get(s["id"])))
            cur = []

    inputs = []
    f_lines = []
    run_labels = []
    run_edit_frames = []

    for r_i, (items, out_tr) in enumerate(runs):
        in_tr = r_i > 0
        seg_labels = []
        r_frames = 0
        for j, (shot_idx, s) in enumerate(items):
            sid = s["id"]
            clip = HANDOFF / f"{sid}.mp4"
            if not clip.is_file():
                raise FileNotFoundError(f"Missing clip: {clip}")
            inp_idx = len(inputs) // 2
            inputs.extend(["-i", str(clip)])
            n60 = (int(s["end_frame"]) - int(s["start_frame"]) + 1) * 2
            r_frames += n60
            a = HANDLE_F - (TR_HALF_F if (in_tr and j == 0) else 0)
            b = HANDLE_F + n60 + (TR_HALF_F if (out_tr and j == len(items) - 1) else 0)
            lbl = f"s{shot_idx:02d}"
            f_lines.append(f"[{inp_idx}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,fps=60,settb=expr=1/60,format=yuv420p[{lbl}]")
            seg_labels.append(f"[{lbl}]")
        run_edit_frames.append(r_frames)
        if len(seg_labels) == 1:
            run_labels.append(seg_labels[0][1:-1])
        else:
            rlbl = f"run{r_i:02d}"
            f_lines.append(f"{''.join(seg_labels)}concat=n={len(seg_labels)}:v=1:a=0,settb=expr=1/60[{rlbl}]")
            run_labels.append(rlbl)

    # Chain xfade across runs
    prev = run_labels[0]
    cum_edit_f = run_edit_frames[0]
    for r_i in range(1, len(runs)):
        tr_kind = runs[r_i - 1][1]
        offset_s = (cum_edit_f - TR_HALF_F) / 60.0
        nxt_lbl = f"xf{r_i:02d}"
        f_lines.append(f"[{prev}][{run_labels[r_i]}]xfade=transition={tr_kind}:duration={TR_DUR_S:.6f}:offset={offset_s:.6f}[{nxt_lbl}]")
        prev = nxt_lbl
        cum_edit_f += run_edit_frames[r_i]

    # Audio inputs
    a_specs = [(VO, 1.0), (SFX_SCENE, 1.0), (SFX_TRANS, 1.0), (BGM, 0.45)]
    a_labels = []
    for k, (ap, vol) in enumerate(a_specs):
        if not ap.is_file():
            raise FileNotFoundError(f"Missing audio: {ap}")
        inp_idx = len(inputs) // 2
        inputs.extend(["-i", str(ap)])
        albl = f"a{k}"
        f_lines.append(f"[{inp_idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={vol},atrim=0:{total_s:.6f},asetpts=PTS-STARTPTS[{albl}]")
        a_labels.append(f"[{albl}]")

    f_lines.append(f"{''.join(a_labels)}amix=inputs={len(a_labels)}:duration=longest:normalize=0,alimiter=limit=0.95,asplit=2[afinal][aclean]")
    # Split clean video for both no-caption and burned-caption outputs
    f_lines.append(f"[{prev}]split=2[vclean][vsub_in]")
    ass_esc = ass_path.as_posix().replace(":", r"\:")
    f_lines.append(f"[vsub_in]ass='{ass_esc}'[vfinal]")

    filter_str = ";\n".join(f_lines)
    filter_script = OUT / "filter_complex.txt"
    filter_script.write_text(filter_str + "\n", encoding="utf-8")

    out_clean = OUT / "rice_cooker_matang_clean_nocap.mp4"
    out_final = OUT / "rice_cooker_matang_final.mp4"

    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(f_lines),
        "-map", "[vfinal]", "-map", "[afinal]",
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_final),
        "-map", "[vclean]", "-map", "[aclean]",
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        str(out_clean),
    ]
    subprocess.run(cmd, check=True)
    print(f"EXPORT_DONE final={out_final} clean={out_clean} target_frames={total_frames}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
