import pathlib, subprocess

PROJ = pathlib.Path(r"D:\Anim\video\anneliese-michel")
TMP_DIR = PROJ / "qa" / "tmp"
QA_DIR = PROJ / "qa"
QA_DIR.mkdir(parents=True, exist_ok=True)

for i in range(1, 25):
    sid = f"S{i:02d}"
    imgs = sorted(TMP_DIR.glob(f"{sid}_q*.png"))
    if len(imgs) < 4:
        print(f"[SKIP] {sid}: hanya {len(imgs)} frame")
        continue
    out_file = QA_DIR / f"contact_{sid}.png"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(imgs[0]), "-i", str(imgs[1]),
        "-i", str(imgs[2]), "-i", str(imgs[3]),
        "-filter_complex",
        "[0:v][1:v]hstack=inputs=2[top];[2:v][3:v]hstack=inputs=2[bot];[top][bot]vstack=inputs=2",
        str(out_file)
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] {out_file.name}")
