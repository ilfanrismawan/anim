import argparse
import json
import os
import subprocess
import sys

# ==========================================
# KONFIGURASI DEFAULT
# ==========================================
DEFAULT_BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"


# ==========================================
# MODE 1: WORKER DI DALAM BLENDER
# ==========================================
def run_blender_worker(worker_args):
    import bpy

    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args(worker_args)

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    shots = cfg["shots"]
    frames_root = cfg["frames_root"]
    num_frames = cfg["num_frames"]
    scale_pct = cfg["scale_pct"]
    samples = cfg["samples"]
    meta_path = cfg["meta_path"]

    meta = {}

    for item in shots:
        shot_id = item["id"]
        blend_path = os.path.abspath(item["blend"])
        shot_out = os.path.abspath(os.path.join(frames_root, shot_id))
        os.makedirs(shot_out, exist_ok=True)

        print(f"\n[PREVIEW] Membuka {shot_id}: {blend_path}")
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        scene = bpy.context.scene

        # Override setting render sementara (TIDAK disimpan ke file .blend)
        scene.render.resolution_percentage = scale_pct
        scene.render.image_settings.file_format = "PNG"
        scene.render.use_file_extension = True

        if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = samples

        f_start = scene.frame_start
        f_end = scene.frame_end
        fps = scene.render.fps

        if num_frames <= 1 or f_end <= f_start:
            sample_frames = [f_start]
        else:
            sample_frames = sorted(
                set(
                    round(f_start + i * (f_end - f_start) / (num_frames - 1))
                    for i in range(num_frames)
                )
            )

        rendered = []
        for frame in sample_frames:
            scene.frame_set(frame)
            out_base = os.path.join(shot_out, f"f_{frame:04d}")
            scene.render.filepath = out_base
            bpy.ops.render.render(write_still=True)

            png_file = out_base + ".png"
            rendered.append({"frame": frame, "path": png_file})
            print(f"  [OK] {shot_id} frame {frame:04d} -> {png_file}")

        meta[shot_id] = {
            "fps": fps,
            "frame_start": f_start,
            "frame_end": f_end,
            "frames": rendered,
        }

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"\n[WORKER DONE] Metadata tersimpan di {meta_path}")


# ==========================================
# MODE 2: STITCHING CONTACT SHEET (PILLOW)
# ==========================================
def load_font(size, bold=False):
    from PIL import ImageFont

    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_shot_strip(shot_id, info, thumb_w=324, thumb_h=576):
    from PIL import Image, ImageDraw

    frames = info["frames"]
    fps = info.get("fps", 60)
    f_start = info.get("frame_start", 1)
    f_end = info.get("frame_end", 1)
    dur_s = (f_end - f_start + 1) / max(fps, 1)

    pad = 16
    header_h = 54
    label_h = 34
    cols = len(frames)

    sheet_w = pad + cols * (thumb_w + pad)
    sheet_h = header_h + thumb_h + label_h + pad

    canvas = Image.new("RGB", (sheet_w, sheet_h), (16, 18, 24))
    draw = ImageDraw.Draw(canvas)

    font_hdr = load_font(26, bold=True)
    font_lbl = load_font(20, bold=False)

    # Header bar per shot
    draw.rectangle((0, 0, sheet_w, header_h - 6), fill=(26, 30, 42))
    header_txt = f"{shot_id}   |   Frame {f_start}-{f_end} ({dur_s:.1f}s @ {fps} fps)"
    draw.text((pad, 10), header_txt, fill=(235, 240, 250), font=font_hdr)

    for idx, item in enumerate(frames):
        x = pad + idx * (thumb_w + pad)
        y = header_h
        frame_num = item["frame"]
        sec = (frame_num - 1) / max(fps, 1)

        if os.path.exists(item["path"]):
            with Image.open(item["path"]) as im:
                im = im.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
                canvas.paste(im, (x, y))
        else:
            draw.rectangle((x, y, x + thumb_w, y + thumb_h), fill=(55, 20, 24))

        # Border tipis & label frame/waktu di bawah thumbnail
        draw.rectangle((x - 1, y - 1, x + thumb_w, y + thumb_h), outline=(65, 75, 95), width=2)
        draw.rectangle((x, y + thumb_h, x + thumb_w, y + thumb_h + label_h), fill=(22, 26, 36))
        lbl = f"F{frame_num:04d}  ({sec:.2f}s)"
        draw.text((x + 12, y + thumb_h + 5), lbl, fill=(180, 198, 225), font=font_lbl)

    return canvas


def run_orchestrator():
    from PIL import Image

    parser = argparse.ArgumentParser(description="Generate preview contact sheet PNG untuk setiap shot.")
    parser.add_argument("--project-dir", default=".", help="Folder root proyek (default: current dir)")
    parser.add_argument("--blender", default=DEFAULT_BLENDER, help="Path ke blender.exe")
    parser.add_argument("--start", type=int, default=1, help="Nomor shot awal (default: 1)")
    parser.add_argument("--end", type=int, default=10, help="Nomor shot akhir (default: 10)")
    parser.add_argument("--frames", type=int, default=5, help="Jumlah sampel frame per shot (default: 5)")
    parser.add_argument("--scale", type=int, default=35, help="Skala resolusi preview dalam persen (default: 35)")
    parser.add_argument("--samples", type=int, default=8, help="EEVEE samples preview (default: 8)")
    parser.add_argument("--skip-render", action="store_true", help="Hanya gabung ulang PNG tanpa render ulang")
    args = parser.parse_args()

    project_dir = os.path.abspath(args.project_dir)
    shots_dir = os.path.join(project_dir, "shots")
    frames_root = os.path.join(project_dir, "preview_frames")
    previews_dir = os.path.join(project_dir, "previews")
    os.makedirs(frames_root, exist_ok=True)
    os.makedirs(previews_dir, exist_ok=True)

    meta_path = os.path.join(frames_root, "preview_meta.json")
    cfg_path = os.path.join(frames_root, "preview_config.json")

    shots = []
    for i in range(args.start, args.end + 1):
        shot_id = f"S{i:02d}"
        blend_path = os.path.join(shots_dir, f"shot_{shot_id}.blend")
        if os.path.exists(blend_path):
            shots.append({"id": shot_id, "blend": blend_path})
        else:
            print(f"[SKIP] {blend_path} tidak ditemukan.")

    if not shots:
        print("[ERROR] Tidak ada file shot_*.blend yang ditemukan.")
        sys.exit(1)

    if not args.skip_render:
        cfg = {
            "shots": shots,
            "frames_root": frames_root,
            "num_frames": args.frames,
            "scale_pct": args.scale,
            "samples": args.samples,
            "meta_path": meta_path,
        }
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)

        cmd = [
            args.blender,
            "--background",
            "--python",
            os.path.abspath(__file__),
            "--",
            "--blender-worker",
            "--config",
            cfg_path,
        ]
        print("[START] Merender frame preview di Blender...")
        res = subprocess.run(cmd)
        if res.returncode != 0:
            print(f"[ERROR] Blender worker gagal (exit code {res.returncode}).")
            sys.exit(res.returncode)

    if not os.path.exists(meta_path):
        print(f"[ERROR] Metadata tidak ditemukan: {meta_path}")
        sys.exit(1)

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    strips = []
    for item in shots:
        shot_id = item["id"]
        if shot_id not in meta:
            continue
        strip = build_shot_strip(shot_id, meta[shot_id])
        out_single = os.path.join(previews_dir, f"contact_{shot_id}.png")
        strip.save(out_single, "PNG")
        strips.append(strip)
        print(f"[OK] Contact sheet shot: {out_single}")

    # Gabungkan semua shot jadi 1 Master Contact Sheet
    if len(strips) > 1:
        max_w = max(s.width for s in strips)
        gap = 14
        total_h = sum(s.height for s in strips) + gap * (len(strips) - 1)
        master = Image.new("RGB", (max_w, total_h), (10, 12, 16))
        y = 0
        for s in strips:
            master.paste(s, (0, y))
            y += s.height + gap

        master_out = os.path.join(previews_dir, "contact_MASTER_ALL.png")
        master.save(master_out, "PNG")
        print(f"\n[DONE] Master contact sheet siap diperiksa: {master_out}")


# ==========================================
# ENTRY POINT
# ==========================================
if __name__ == "__main__":
    if "--" in sys.argv:
        sep = sys.argv.index("--")
        extra = sys.argv[sep + 1 :]
        if "--blender-worker" in extra:
            extra.remove("--blender-worker")
            run_blender_worker(extra)
            sys.exit(0)

    run_orchestrator()