# Educational 3D Director — Codex + Claude Code

A portable Agent Skill to produce cinematic, scientifically responsible Blender educational explainers for **any niche**, from a topic through reusable assets to final animation. Supports phase-by-phase prompting and real utility scripts.

## Installation

Requires Python 3.9+ for the installer/scaffold, and a separately installed Blender for actual modeling/rendering. No third-party Python packages required by helper scripts.

From within this skill folder:

```powershell
# Windows (personal install to both agents)
py -3 scripts/install_skill.py --target both --scope user
```

```bash
# macOS/Linux (personal install to both agents)
python3 scripts/install_skill.py --target both --scope user
```

For project-only install:

```powershell
py -3 scripts/install_skill.py --target both --scope project --project-dir "C:\path\to\your-project"
```

This copies the skill to `~/.agents/skills/educational-3d-director/` for Codex and `~/.claude/skills/educational-3d-director/` for Claude Code. Repo scope copies into `.agents/skills/` and `.claude/skills/` respectively. Restart the agents if necessary.

## Use

Codex: `$educational-3d-director Buat pipeline animasi 3D tentang cara kerja wireless charging, tahap demi tahap.`

Claude Code: `/educational-3d-director Buat pipeline animasi 3D tentang bagaimana ban mobil mencengkeram jalan basah.`

To create a new planning scaffold:

```powershell
py -3 scripts/plan_project.py --topic "Kenapa kaca berembun?" --niche "fisika" --duration 60 --output "D:\Projects\embun-3d"
```

The scaffold creates project brief, manifest, shot plan, and per-phase prompt files; **it does not create 3D models until a code agent runs Blender generation scripts**.

## Important behavior

- Never duplicate completed assets; inspect before generating.
- The default pipeline adapts stages by niche. Not every project needs electronic controllers or a phone UI.
- Source file materials/rigs remain untouched; changes occur in new phase outputs.
- Represent conceptual scientific effects honestly, not as proprietary exact internals.
- Generate preview stills and test animations before full 1080×1920 rendering.
- Rendering requires Blender installed and depends on local hardware.

The package is a **skill**, not an installed graphical Blender addon nor a network-service plugin. It can instruct Codex and Claude Code to drive Blender with `bpy`. See `SKILL.md` and `references/`.

## v5.3: Cinematic composition & framing

New: `references/composition-framing.md` (rule of thirds/phi, headroom/look room, shot sizes for vertical, lens and camera-height meaning, depth layers, 180°/30° rules, TikTok safe-zone map for 1080×1920) and `scripts/compose_camera.py` (place a target on a thirds point with a level horizon, size shots by subject height, check framing per frame, draw thirds/safe-zone overlays on QA renders without PIL).

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b shot.blend -P scripts/compose_camera.py -- --check --targets Head_Maneh,Phone --frames 1,120
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P scripts/compose_camera.py -- --overlay qa\S01.png qa\S01_grid.png
```

## v5.0: Virtual camera freedom

New: `references/virtual-cinematography.md`, `scripts/validate_virtual_cinematography.py`, and `scripts/build_camera_briefs.py`. The skill now plans non-physical camera reveals (through conceptual interiors, exploded assemblies, invisible-signal tracking, bullet time, and scale jumps) with explicit geometry/cutaway/scale handling. It uses **Eevee-only per-shot delivery** and does not merge the movie outside Editor Video. Complex moves must communicate a new fact; do not add visual clutter just to increase shot count.

```powershell
py -3 scripts/validate_virtual_cinematography.py "D:\Projects\episode\shot_plan.json"
py -3 scripts/build_camera_briefs.py "D:\Projects\episode\shot_plan.json" --output "D:\Projects\episode\camera_briefs"
```

## v4.0: Dynamic cinematic shots

The skill now includes two new opt-in workflows:

**Fact discovery** (requires real research access in your code agent): propose unexpected topics, preserve citations, verify the precise claims, and score visual/story potential. A score is *not* evidence. Offline utilities can rank candidate JSON and validate source metadata but **cannot verify whether a web page supports a claim**.

```powershell
py -3 scripts/rank_topics.py templates/topic_candidates.example.json
py -3 scripts/validate_research.py templates/claims.example.json
```

**FFmpeg + Editor Video**: Blender renders separate shot frames, FFmpeg encodes each separate shot MP4 (NEVER joins them), and Editor Video is the only assembly tool. The script below only produces planning sheets and an optional SRT; `tools/post/masuk_editor.py` loads the project.

```powershell
py -3 scripts/build_postproduction.py --shots "D:\Projects\my-3d-video\shot_plan.json" --output "D:\Projects\my-3d-video\postproduction"
# When voice-over-derived caption timing is available:
py -3 scripts/build_postproduction.py --shots "D:\Projects\my-3d-video\shot_plan.json" --captions "D:\Projects\my-3d-video\captions.json" --output "D:\Projects\my-3d-video\postproduction"
```

New references: `references/fact-research.md`, `references/creative-formats.md`, `references/postproduction.md`.

### Example new workflow

Codex: `$educational-3d-director Temukan 15 fakta unik tentang benda sehari-hari yang sumbernya dapat diverifikasi. Ranking potensinya untuk animasi 3D TikTok, jangan mulai modeling sebelum sumber dan storyboard lolos. Kemudian buat aset per tahap, render tiap shot, dan masukkan ke Editor Video.`

Claude Code: `/educational-3d-director Bangun serial edukasi tentang proses pembuatan benda sehari-hari. Gunakan Blender modular, tanpa duplikasi aset, dan masukkan hasilnya ke Editor Video.`

### Upgrading an existing installation

Back up any edits you made to the installed skill, then run:

```powershell
py -3 scripts/install_skill.py --target both --scope user --force
```

`--force` **replaces** existing installations of this skill in the destination directories. It does not change your Blender project files.

## v3.0 required behavior

- **Eevee-only**, render individual shots one MP4 per shot.
- **No baked overlays** in Blender: no captions, explanation labels, arrows, HUD or debug text. Genuine 3D model parts and actual phone app UI can remain.
- **Voice-over:** Indonesian simple enough for a typical seven-year-old, short everyday sentences, no unexplained jargon; still scientifically sound.
- **Editor Video:** word-by-word captions, scene SFX, BGM with ducking, trimming and export happen in the channel's own app.
- For word-by-word subtitles, prepare audio-aligned `words.json` (example in `templates/word_captions.example.json`), then:

```powershell
py -3 scripts/build_postproduction.py --shots "D:\Projects\video\shot_plan.json" --word-captions "D:\Projects\video\words.json" --output "D:\Projects\video\postproduction"
```

For a newly finished shot, optionally use `--ready-shot <shot_id> --clip <existing.mp4>` to mark that the clip exists (NOT that full media QA passed). Inspect it before loading the project into Editor Video.

## Assembly in Editor Video (since 26 Dec 2026)

1. Build shots from story and voice-over; validate variation: `python scripts/validate_shot_diversity.py path/to/shot_plan.json`.
2. Eevee renders each shot, FFmpeg encodes only that shot to `renders/final/<ID>.mp4`; QA with `ffprobe` and contact sheets.
3. When all shots pass, from the repo root: `python tools/post/masuk_editor.py <project> --buka`. Shots, VO, word-by-word subtitles, SFX and BGM land on the timeline of the channel's own app, `Editor Video.exe`.
4. Never assemble in Blender/VSE/FFmpeg. CapCut is no longer used. Details: `references/editor-video.md`.
