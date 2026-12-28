"""Shared setup for tidur-duluan asset builders (Blender 5.2+, Eevee, 60 fps, Clay/Stylized).

Reuses the clay toolkit of foto-bertiga (fb_clay.py + build_characters.py) and redirects output to this
project's folders. Import this first in every tidur-duluan script:

    import td_common as T
    C, BC = T.C, T.BC
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(r"D:\Anim\video\tidur-duluan")
FB_SCRIPTS = pathlib.Path(r"D:\Anim\video\foto-bertiga\scripts")
BS_SCRIPTS = pathlib.Path(r"D:\Anim\video\begadang-subuh\scripts")
for p in (str(pathlib.Path(__file__).resolve().parent), str(FB_SCRIPTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

import fb_clay as C  # noqa: E402
import build_characters as BC  # noqa: E402

ASSETS_DIR = ROOT / "assets"
TEX_DIR = ASSETS_DIR / "tex"
QA_DIR = ROOT / "qa"
TMP_DIR = QA_DIR / "tmp"
for _d in (ASSETS_DIR, TEX_DIR, QA_DIR, TMP_DIR):
    _d.mkdir(parents=True, exist_ok=True)
C.ASSETS_DIR, C.TEX_DIR, C.QA_DIR = ASSETS_DIR, TEX_DIR, QA_DIR


def ffmpeg(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def stack(files, out, cols):
    """Grid contact sheet with FFmpeg hstack/vstack (no PIL). All tiles must share one size."""
    files = list(files)
    while len(files) % cols:
        files.append(files[-1])
    rows = [files[i:i + cols] for i in range(0, len(files), cols)]
    inputs, filt = [], []
    for f in files:
        inputs += ["-i", str(f)]
    k = 0
    for r, row in enumerate(rows):
        labs = "".join(f"[{k + j}:v]" for j in range(len(row)))
        k += len(row)
        filt.append(f"{labs}hstack=inputs={len(row)}[r{r}]" if len(row) > 1 else f"{labs}null[r{r}]")
    filt.append("".join(f"[r{r}]" for r in range(len(rows))) + (f"vstack=inputs={len(rows)}[o]" if len(rows) > 1 else "null[o]"))
    ffmpeg([*inputs, "-filter_complex", ";".join(filt), "-map", "[o]", str(out)])
    print("contact sheet", out)
