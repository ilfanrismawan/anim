---
name: vastai-blender-render
description: Automatically rent a cost-effective Vast.ai GPU instance, render Blender 5.2+ EEVEE projects (60 FPS, 1080x1920) in parallel, download the resulting MP4s to the local project folder, and automatically destroy the instance when done. Use whenever the user asks to render a project on Vast.ai / cloud GPU.
---

# Vast.ai Automated Blender Render Workflow

This skill automates the full lifecycle: **Search → Create → Setup → Upload → Parallel Render → Download → Auto-Destroy**.

> Projects live in `video/<name>/`; every script in `tools/vast_render/` accepts `<name>` or `video/<name>`, bundles use the bare `<name>`, and bundles/logs go to `hasil/exports/`. `video/<name>/assets` and other old asset paths are junctions into `Assets/` (single library). Plain `tar` packs a junction as an empty link: use `tools/vast_render/make_bundle.sh` (packs textures into the scenes) or `tar -h`. Never `rm -rf` those paths.

## Prerequisites
- `VAST_API_KEY` is stored in Windows User environment variables.
- `vastai` CLI (`v1.12.0+`) is installed at `C:\Users\user\.local\bin\vastai.exe`.
- SSH key is registered on the Vast.ai account (`vastai show ssh-keys`).

## Step 1: Search for the Best Cost-Effective GPU
For Blender EEVEE (1080x1920), 1 GPU per process is optimal, and 3 parallel Blender processes fit comfortably in 12 GB VRAM.
Run:
```powershell
vastai search offers 'num_gpus=1 verified=true rentable=true reliability>=0.98 inet_down>=200 inet_up>=100 disk_space>=25 gpu_name in [RTX_4070S,RTX_4070_Ti,RTX_4080,RTX_4090,RTX_5070,RTX_3090,RTX_3080,RTX_3070]' -o 'dph+' --limit 15
```
Prefer **RTX 4070S / RTX 4090 / RTX 5070** in **Asia** (JP/KR/SG/TW/VN/MY) for fast SSH/transfer and best TFLOPS/\$ ratio (avoid `CN` if `download.blender.org` is throttled). Confirm price with the user only if it is unexpectedly high (e.g. > \$0.30/hr) or if the user asked to pick first.

## Step 2: Create Instance & Wait for SSH
```powershell
vastai create instance <OFFER_ID> --image vastai/base-image --disk 30 --ssh --direct
```
Poll `vastai show instances --raw` until `actual_status == "running"`, then get the SSH URL:
```powershell
vastai ssh-url <INSTANCE_ID>
```

## Step 3: Setup Blender 5.2.3 LTS + Headless EEVEE + FFmpeg
Check local Blender version first (`blender --version`), then install the matching Linux tarball + EGL/OpenGL/Vulkan/FFmpeg dependencies on the instance:
```bash
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libglx0 libxi6 libxrender1 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libwayland-client0 libdbus-1-3 libvulkan1 xz-utils wget ffmpeg
mkdir -p /opt/blender && wget -q -O /tmp/blender.tar.xz https://download.blender.org/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz
tar -xf /tmp/blender.tar.xz -C /opt/blender --strip-components=1 && rm /tmp/blender.tar.xz
ln -sf /opt/blender/blender /usr/local/bin/blender
```

## Step 4: Upload Project(s) & Render in Parallel
1. Pack only required folders (`assets*`, `shots*`, `ui_screens`, `scripts`), excluding `*.blend1`, `previews*`, `preview_frames`, `renders*`.
2. Upload via `scp` and extract into `/workspace/`.
3. Run Blender with a worker script (`-P render_worker.py`) that:
   - Remaps Windows paths (`D:/Anim/...` or `D:\Anim\...`) in `bpy.data.images` and `bpy.data.libraries` to `/workspace/...` and reloads them.
   - Outputs `PNG` frames to `/tmp/frames/<proj>/<shot>/frame_` (since Blender 5.2 removed `FFMPEG` from `image_settings.file_format`).
   - Encodes each shot immediately with `ffmpeg -y -loglevel error -framerate 60 -pattern_type glob -i "$fdir/frame_*.png" -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p "$out_mp4"` and deletes `/tmp/frames/<proj>/<shot>`.
4. Use `xargs -P 3` (3 parallel Blender workers on 12+ GB VRAM) to saturate GPU utilization (~95%) and cut render time & cost by ~3x.

## Step 5: Download & Verify Locally
Download all `.mp4` files via `scp` to the local project's `renders/` (or `renders_v2/`) folder and verify file count and non-zero file sizes.

## Step 6: Auto-Destroy Instance (CRITICAL)
**Immediately** after verifying all `.mp4` files are downloaded locally:
```powershell
vastai destroy instance <INSTANCE_ID>
vastai show instances
```
Confirm `0 instances` remain and report the final credit balance (`vastai show user`).

## Step 7: Load into Editor Video
After QA of the downloaded shots, run `python tools/post/masuk_editor.py <project> --buka` (add `--shot renders/<folder>` if they are not in `renders/final/`). See `.agents/skills/educational-3d-director/references/editor-video.md`.
