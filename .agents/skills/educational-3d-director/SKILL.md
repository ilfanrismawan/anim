---
name: educational-3d-director
description: "Research and fact-check surprising educational topics; plan, build, animate, validate, and render reusable 60 fps Blender 5.2+ Eevee 3D explainers across niches with anti-repeat-QC guardrails; load finished shots, VO, subtitles and SFX into the channel's own Editor Video app. Use for unknown facts, topic discovery/ranking, storyboard, asset reuse, phased bpy production, cinematic TikTok/Reels video, contact-sheet QA, and editorial handoff. Do not use for simple text-only questions or basic image edits."
---

# Educational 3D Director v5.2 — Virtual Cinematography → Eevee 5.2+ → Editor Video

Build **mechanism-first educational animations** (default **9:16, 1080×1920, 60 fps**) using Blender and Python (`bpy`) with independent, reusable assets, strict contact-sheet QC, and phase gates. This skill works in Gemini Chat, Codex, and Claude Code and must adapt to the *actual* installed Blender version and workspace.

## CRITICAL: SINGLE ASSET LIBRARY (repo `D:\Anim`, overrides any other asset location rule)

- Repo layout: video projects live in `video/<name>/`, script-only ideas in `naskah/<name>/`, cross-project output in `hasil/`. Never create folders in the repo root. Below, `<project>` means `video/<name>`, except inside `Assets/<project>/`, where it is just the name.
- Before modeling, sourcing audio, or researching, search the library: `python tools/library/library.py cari <keyword>` or read `Assets/README.md`. Reuse or derive from what exists; build new only when nothing fits, and name what you checked.
- Store results in the library: models/textures `Assets/<project>/assets/`, voice `Assets/<project>/vo/`, SFX `Assets/<project>/sfx/`, research `Assets/dokumen/riset/<project>/`, lessons `Assets/dokumen/learnings/`.
- Scripts may still write to `<project>/assets` or `<project>/research`; then run `python tools/library/library.py pindah --jalankan`, `katalog`, and `cek`.
- Old paths are junctions into the library. Never delete them recursively (`rm -rf`, `Remove-Item -Recurse`): that erases library content.

## CRITICAL v5 VIRTUAL CINEMATOGRAPHY UPGRADE

- Read `references/virtual-cinematography.md` **before** drafting camera plans (if available in the workspace). Act as a creative virtual cinematographer, not a physical camera operator limited by cranes/dollies or miniature camera sizes.
- For each suitable episode, **consider** microscopic fly-through, exploded-view flight, inside-object POV, signal-follow camera, X-ray reveal, time-frozen/bullet-time orbit, multi-scale pullback, portal match-cut, reverse-causality journey, infinite crane, or perspective morph. Use a technique only if it makes a specific mechanism or hidden fact comprehensible; do not insert them to satisfy a quota.
- Each shot must record a specific new reveal, focal target, angle, camera move, movement purpose, shot size, beginning/ending composition, transition rationale, and any geometry/scale trick. A camera alone cannot move through opaque material and reveal internals; use shot-scoped cutaway or visibility controls or a matched scaled set. Do not destructively edit previous assets.
- Mix spectacular shots with orientation/locked-off shots, and vary shot angle, size, axis, and movement. Never fill time with repeated phone orbit/zoom or arbitrary camera motion. Render a contact sheet and short motion tests **before** full-resolution Eevee shot production.
- Run `scripts/validate_shot_diversity.py` AND `scripts/validate_virtual_cinematography.py` on `shot_plan.json`, then generate per-shot execution guides with `scripts/build_camera_briefs.py` when running in local script-capable environments (otherwise apply these checks manually). Warnings require creative review, not blind autofilling.
- **Assembly rules:** Eevee-only, clean shots without baked editorial overlays, one independent MP4 per shot. Assembly, VO, word-by-word subtitles and SFX live in **Editor Video**, the channel's own app; CapCut is no longer used. Read `references/editor-video.md`. Never stitch shots in Blender/FFmpeg.

## CRITICAL COMPOSITION & FRAMING (v5.3, overrides "center the subject" habits)

- Read `references/composition-framing.md` **before placing any camera**. Frame like a cinematographer: rule of thirds (eyes on the upper-third line, subject on a vertical third with look/lead room), deliberate center/symmetry only with a written reason (confrontation, deadpan comedy, symmetric POV corridor), foreground–midground–background depth, leading lines, frame-within-frame, and visual hierarchy through light/contrast/focus.
- Respect the 1080×1920 TikTok map: key subject inside `x 0.06–0.86, y 0.34–0.91` (normalized, y from bottom); keep faces, screens and diegetic text out of the channel subtitle band (`y 0.234–0.323`), the bottom caption zone and the right button column.
- Do **not** aim cameras with a plain `look_at`/`TRACK_TO` at the subject (that always centers it). Use `scripts/compose_camera.py`: `aim_at_screen(cam, target, *UPPER_RIGHT)` (or another thirds/phi point), `key_composed(...)` for moving cameras so start **and** end compositions are framed, `distance_for_height(...)` to size CU/MCU, and `setup_guides(cam)` for viewport thirds/safe areas.
- Vary lens family (wide 18–24, normal 35–50, long 85–135), camera height and angle by meaning (low = threat, high = vulnerable, eye level = relatable POV); never default every shot to 35mm from chest height. Mix ≈60% MCU/CU/ECU, 30% MS/MLS, 10% WS. Never crop at joints; avoid tangents and background mergers. Keep the 180° and 30° rules between shots.
- Before rendering: `blender -b file.blend -P scripts/compose_camera.py -- --check --targets <objs> --frames <f,...>`; on contact sheets use `-- --overlay in.png out.png` to draw thirds + subtitle/UI zones. Record `shot_size, angle, lens_mm, subject_screen_pos, composition_rule, foreground, negative_space` per shot and fill the QC Komposisi checklist.

## CRITICAL v4 STOP RULES (override all earlier broad production language)

- **NEVER assemble or concatenate completed shots inside Blender, Blender VSE, Blender compositor, or FFmpeg.** Blender produces **only** independent 3D shots; FFmpeg may encode a **single** shot into MP4. Final assembly happens **only in Editor Video**, and the owner does the export.
- **Delivery gate:** render → QA each shot → once **all** shots pass, run `python tools/post/masuk_editor.py <project> --buka` as part of the render task, without waiting to be asked. It places shots, VO, subtitles, SFX and BGM on the timeline. If it prints `BELUM MASUK`, nothing was written: fix the cause. Never claim the project is in the editor unless the command succeeded; report its counts. Batch rendering is the default; there is no per-shot confirmation stop.
- **Dynamic storyboard & shot pacing (4–7s/shot):** choose shot count from narrative: typically **12–20 distinct shots for ~60–85 seconds**, targeting **4–7 seconds per shot**. Never hold a single static angle for 10–13 seconds; split long narration beats into sub-shots (`S02A/S02B`, `S05A/S05B`, etc.) with distinct rooms, exterior establishing context, or camera scales. Each shot reveals new information; more cuts alone do not guarantee engagement.
- **No Blender overlay:** do not burn captions, labels, arrows, technical diagrams as 2D overlays, watermarks, or debug screens; actual 3D mechanisms and diegetic phone/device UI are allowed. Word-by-word subtitles are added **inside Editor Video**.
- **VO-first editing:** write natural Indonesian matched to the target audience (default ~7-year-old plain language unless overridden by an active channel-specific style guide), avoid ambiguous loanwords that confuse viewers (e.g., replace *"trans"* with *"setengah sadar"* or *"kayak kesurupan"*), record/select approved VO, align real word timing, and make/adjust per-shot durations to narration. Subtitles, transitions, scene SFX, transition SFX, and BGM/ducking belong only to Editor Video.
- If these rules conflict with older project prompts, phase docs, or inherited Blender master timelines, follow THIS section. A Blender master timeline is allowed strictly as a technical preview/reference, **never as final stitched movie**.

## Blender EEVEE 5.2+ & Anti-Repeat-QC Guardrails

Apply these technical constraints on every generated `bpy` asset script, shot script, preview generator, and batch render script to prevent recurring visual, lighting, and API failures on the first pass:

### 1. EEVEE 5.2+ Rendering, 60 FPS Timing & Windows CLI Safety
- **60 FPS & Time-Based Keyframes from V1:** Always initialize scenes at `1080×1920`, `FPS = 60` (`fps_base = 1.0`), and compute all animation timings (pauses, flickers, shakes, flash bursts, VU oscillations, LED blinks) via a second-based helper `f_at(sec) = max(1, int(round(sec * FPS)))`. Never hardcode 30 fps frame indices.
- **Disable World Volume Scatter by default:** Set `USE_VOLUME_HAZE = False`. World `Volume Scatter` produces EEVEE 5.2 froxel blue-dot/grid artifacts under bright Area/Spot lights at low samples and slows CPU renders. Build atmospheric depth using `AgX - Medium High Contrast`, gobo shadows (window mullions/frames), rim lights, and low-energy fill lights (only use a localized low-density volume box `0.012–0.024` if explicitly requested and visually verified clean).
- **Sampling & FFmpeg Pipeline:** Default to `taa_render_samples = 24` for final shot PNGs, and `8` samples at `35%` scale for contact-sheet previews. Always render PNG sequences first, then encode each individual shot externally with FFmpeg (`-framerate 60 -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart`); never rely on Blender's internal FFmpeg video output.
- **Absolute Paths Only & Complete Script Delivery:** Never pass relative `.\` paths to Blender `--render-output` (Blender resolves it to `C:\` and fails write). Always pass full absolute paths (e.g., `D:\Anim\<project>\...`). Deliver long generator scripts as complete downloadable `.py` files verified syntactically through `if __name__ == "__main__": main()` to prevent copy-paste truncation.

### 2. Diegetic Screens, Hero Props, Set Dressing & Lighting Calibration
- **Complete Set Dressing (No Bare Boxes):** Dress interiors fully for the story's era/setting (windows + curtains, rugs, doors, frames, fireplaces/sofas, dedicated desks) and include exterior establishing shots when relevant. Never reuse a bare empty room or place investigation props repeatedly on the same bedroom dresser across multiple scenes.
- **1:1 UV Plane & OLED Anti-Glare Shader for Screens:** Build device screens using `primitive_plane_add` (never `Cube`) matching the exact aspect ratio of generated Pillow UI PNGs (e.g., `780×1654` for `0.066×0.140m`). Set `Base Color = (0, 0, 0, 1)`, `Roughness = 0.25`, `Specular IOR Level = 0.02`, `Coat Weight = 0.0`, and link `Image Texture` **only** to `Emission Color` (`Emission Strength = 1.4–1.8`, never `>3.0`). Set `visible_camera = False` and `visible_glossy = False` on screen glow and fill lights.
- **Hero Prop Readability & Motion Markers:**
  - Give dark devices distinct metallic/contrasting frames plus subtle ambient fill so they never read as floating screens.
  - Spinning props (reel-to-reel spools, fans, wheels) must include visible **spokes or contrast markers** so rotation clearly reads on camera.
  - Small hero props (e.g., bent spoon, newspapers, official clipboards) require recognizable 3D silhouettes (e.g., `BMesh` concave bowl + handle, printed headline/column blocks, signed lines) framed at 3/4 profile or macro angles over high-contrast dark surfaces.
- **Prop Orientation, Grounding & Anti-Light-Blocking:**
  - Verify local forward axes (`-Y`/`+Y`) and Z-rotation before placement: chairs must face the sitter (backrest behind the back, never blocking the chest), prop cameras must aim toward the subject (never toward the viewer), upright UI text must not render upside down, and cameras/CCTV must rest on tripods or desks (never float).
  - Place doorway/hallway spill lights **inside** the doorframe with an emissive slit—never behind a solid room wall where light gets blocked.
  - For moving light-housing props (e.g., `TRACK_TO` flashlights), **always set `obj.visible_shadow = False`** on the housing meshes so the prop never blocks its own `SPOT` beam mid-shot.
- **Anti-Black-Void & Anti-Blowout Exposure Control:**
  - Never use harsh circular spotlights in pitch-black voids; layer 3-point horror/cinematic lighting (motivated key + cool/moonlight rim + controlled soft fill) so architecture stays readable.
  - Verify Blender Area Light pitch (`-X`, e.g., `-125°`, aims toward `-Y` subjects/faces, not `+X`).
  - Cap close-range light energies to prevent white blowout: screen glow lights `1.5–3.5 W`, macro lights (<0.6 m) `12–25 W`, camera flash peak `SPOT 180–250 W` (never `>500 W` wide Area bursts), and indicator LED point glows `<= 0.8 W`.

### 3. Character Silhouettes, Camera Clearance & Geometry Checks
- **Unified Upright Figures & Moody Fabrics:** Build human silhouettes/figures upright and **100% connected** (continuous torso/garment + capsule limbs with matching joint spheres), then pose or tilt the entire body via **one parent rig** so parts never disconnect into floating cylinders. Use dark/moody fabric values rather than bright white mannequins.
- **Decouple Body & Hands Collections:** Separate `Asset_CharacterBody` from `Asset_CharacterHands` (parented to held props). On close-ups, 2-cuts, and dolly-zooms, hide or `CONSTANT`-keyframe `Character_Root` out of the camera path so the camera never clips through the torso or head.
- **Proportionate Matte Hands:** Avoid oversized spheres overlapping screens. Build connected palms, wrists, and sleeves gripping the sides/back of props without joint gaps, using dark matte skin (`Roughness = 0.88–0.90`, `Specular = 0.06`).
- **Focus & Door/Hinge Verification:** Lock `cam.data.dof.focus_object = target` on macro rack-focus shots so text stays sharp. For doorway/wardrobe peek shots, verify hinge pivot, swing direction, and camera coordinates so the camera sits on the open-gap side—never behind a swinging door leaf.

### 4. Blender 5.2+ API Compatibility & Mandatory Contact-Sheet Gate
- **FCurves 5.2+ Safe Helper:** Never access `action.fcurves` directly (removed in Blender 5.2 Slotted Actions). Traverse `action.layers -> strips -> channelbags -> fcurves` with fallback to `action.fcurves`.
- **World Nodes Deprecation Safety:** Guard world setup with `if world.node_tree is None: world.use_nodes = True` before accessing `world.node_tree`.
- **Object-Level Visibility Keyframes:** Never call `keyframe_insert("hide_render")` on a `Collection` (raises `TypeError`). Always keyframe `hide_render` and `hide_viewport` on each `Object` inside the collection. For mid-shot UI swaps (2-cut shots), use two screen planes offset by `+0.0001m` on Z and swap visibility with `CONSTANT` interpolation.
- **Pre-Render 5-Frame Contact-Sheet Gate & Safe PNG Save:** Render **5-frame-per-shot** contact sheets at `0%, 25%, 50%, 75%, 100%` (so mid-shot peaks like flash bursts are always captured), saving both individual per-shot strips (`preview_SXX.png` / `contact_SXX.png`) and `contact_MASTER_ALL.png` inside `D:\Anim\<project>\previews\` so QA can proceed per strip even if a tall master sheet is blocked or too large. Write PNG outputs via temp file (`tmp -> os.replace` with `_new.png` fallback) to avoid Windows file-lock `OSError [Errno 22]`.

## Operating contract

1. **Inspect first.** Read repository/project files, existing `.blend` assets, manifests, scripts, target platforms, and supplied references. Treat reference videos as visual inspiration, not permission to reproduce protected imagery.
2. **Choose production mode:** `discover-facts`, `research`, `plan`, `asset`, `integrate`, `preview`, `render`, `postproduction`, `validate`, or `repair`. Infer from user request; if a phase is named, complete *only* that phase. A request for a complete project may advance phase-by-phase after gates, as resources permit.
3. **Always reuse completed work.** Never regenerate a completed asset, replace a source model, or silently reset rigs/materials. Work in new files. Save changes only to phase-specific outputs; keep source asset hashes when practical. When missing dependencies block exact integration, report them and use non-destructive adapters, not fabricated results.
4. **Ground the science.** Research requires actual authorized sources; never mark a claim verified without source metadata and source inspection. Apply the evidence gate before production. Distinguish confirmed facts, plausible reconstructions, and stylized explanatory metaphors. Do not assert proprietary internals or fake measurements.
5. **Design before modeling.** Produce project brief, target audience, narrative question, visual reveals, asset audit, shot list, camera plan, and constraints.
6. **Plain-language scripts mandatory.** Unless overridden by an explicit channel-style skill, viewer-facing spoken scripts must be natural Indonesian understandable by a ~7-year-old: short sentences, minimal jargon, simple accurate cause/effect, no CTA by default. Verify facts before simplifying.
7. **Build in stages.** Generate only the next missing component. Each stage gets scoped deliverables, testable controls, renders, and a STOP condition.
8. **Use Blender scripting robustly.** Detect Blender and API version, inspect object names/transforms, follow the **Blender EEVEE 5.2+ & Anti-Repeat-QC Guardrails** above, use local coordinates and named attachment points, keep deterministic keyframe evaluation, support headless execution, avoid unsafe render-intensive operations without previews, and require compatible Eevee presets for rendering.
9. **Validate actual outputs.** Inspect representative renders and contact sheets if image access exists, reopen generated `.blend`, verify objects, animation controls, shot framing, scene links, and frame/output files. Do not claim validation or final video production unless checks were executed.
10. **Eevee-only rendering + clean frames.** All final 3D frames must use Blender Eevee, rendering separate shots; no explanatory/text/subtitle/debug overlay baked into Blender. Preserve scene-native UI where narratively relevant. Do not switch to Cycles without explicit user-requested policy change.
11. **Cost/performance:** render blocking stills/contact sheets first, short motion tests second, full low-resolution preview third, and final PNG sequence/MP4 only after QA. Preserve resumable frame sequences and do not overwrite valid outputs unnecessarily.
12. **Editor Video delivery.** When every shot is verified, load the project into Editor Video with `tools/post/masuk_editor.py` (see `references/editor-video.md`): separate shot MP4s, VO, **word-by-word subtitles**, SFX and optional BGM. Word timing requires actual recorded audio/aligned timestamps or manual verification. For a revised shot, replace the MP4 under the same name and run it again; the owner's edits are kept. Ask before `--timpa` or `--teks-baru`, which discard edits.
13. **Post-production:** Blender separate shot frames → FFmpeg encode *each individual shot* → `postproduction/capcut_handoff/` (legacy folder name) → Editor Video. Generate word-level SRT only from verified word timing data. Do not export or build a joined video unless asked.
14. **Completion response:** summarize completed scope, actual file paths, preview status, validation findings, blockers, and next stage. Never pretend background work is happening.

## Trigger examples

- "Buat animasi 3D edukasi bagaimana wireless charging bekerja menggunakan Blender + Codex".
- "Buat aset untuk proses pembuatan keramik, tahap demi tahap, jangan ulang model sebelumnya".
- "Bangun video 9:16 mengenai cara kerja jantung dengan animasi cutaway".
- "Lanjutkan tahap berikutnya dari proyek penjelasan layar sentuh".
- "Perbaiki Blender scene yang broken tanpa mengubah source assets".
- "Cari fakta unik yang benar-benar terbukti, pilih yang menarik untuk animasi 3D".
- "Masukkan shot, VO, subtitle, dan SFX yang sudah jadi ke Editor Video".

## Phase selection

| Phase | Deliverable | Gate |
|---|---|---|
| 0 Discover / Verify | topic shortlist + scored leads + evidence register + asset audit | factual claims checked; unverified claims held |
| 1 Story | script, reveal logic, storyboard & beat map | sequence communicates why/how |
| 2 Master assets | existing-asset integration or reusable principal meshes | dimensions, naming, silhouettes pass |
| 3 Mechanism components | internals, layers, joints, pathways, etc. | structural relationships checked |
| 4 Behavior/effects | physical/chemical/mechanical abstracted mechanism | cause → effect, deterministic control |
| 5 Data/logic | controller, signal, process, procedural sequence as needed | measured vs conceptual distinguished |
| 6 Observable response | UI, motion result, output state, environmental change | consistent with upstream mechanism |
| 7 Cinematography | lighting, set, cameras, composition (`references/composition-framing.md`, `compose_camera.py --check`) | mobile-readable shot renders with thirds/safe-zone overlay QA |
| 8 Assembly | linked assets, timing, audio and shots | continuity/end-to-end events validated |
| 9 Final | contact-sheet QA, PNG frames, encode, report | all output paths verified |

These are **adaptable phase types**, not mandatory fixed steps. A masonry explainer may not need a controller; a Face ID explainer may need an optics stage; a historical explainer may use reconstructed architecture and maps.

## For new topics

- In local environments with bundled scripts, run `python scripts/plan_project.py --topic "..." --niche "..." --duration 60 --fps 60 --output PROJECT_DIR`, or manually follow its file schemas (`project_brief.json`, `asset_manifest.json`, `shot_plan.json`).
- Prefer reusing available `.blend`/GLB/FBX files if supplied. No assumption that a model file is inherently clean or accurate.
- Treat an uploaded video as reference for pacing/style; don't mimic distinctive branding or copyrighted designs.

## For continuing an existing project

- Inspect the repository and existing manifest *without* overwriting files.
- Identify actual last completed gate and choose the next missing deliverable.
- When asked "Tahap 6" or another ordinal stage, align the requested stage with the user's already-established stage naming rather than forcibly mapping to generic phases.
- Output a self-contained, executable phase prompt if the user asks for a prompt instead of running Blender.

## Fact discovery mode

When asked "cari fakta unik", start with a sourced and scored candidate list; do not immediately model. Treat `research_required` as a stop before factual animation. Cite actual sources in research handoffs, not guessed URLs.

## FFmpeg + Editor Video mode

Use Blender for 3D, FFmpeg for mechanical per-shot encoding, and Editor Video for pace, VO, SFX, BGM and subtitles. Supply timed word-level SRT only from real audio-derived word timings or verified drafts. Do not fabricate VO files. In a workspace without `tools/editor/`, deliver the per-shot MP4s and handoff folder and say that assembly is still to do.

## Mandatory v5.2 production gate

Before committing any new episode, confirm:
1. Script passes the language gate (plain Indonesian by default, or active channel-style override when specified) with no ambiguous loanwords.
2. Storyboard pacing stays dynamic (**4–7s/shot**) with dressed sets, verified prop orientations/grounding, unified human silhouettes, and readable hero prop markers.
3. Blender shot renders use Eevee 5.2+ at `60 fps` (`9:16`, `1080×1920`) with time-based keyframes (`f_at(sec)`), `USE_VOLUME_HAZE = False`, OLED anti-glare diegetic screens, `visible_shadow = False` on moving flashlight housings, no doorway light blocking, no white blowout, no body/door camera clipping, and zero baked explanatory overlays.
4. Contact-sheet QC (`preview_SXX.png`/`contact_SXX.png` at `0%, 25%, 50%, 75%, 100%` + `contact_MASTER_ALL.png`) is generated and inspected before full-resolution shot rendering.
5. Every finished shot is rendered to PNG via absolute Windows paths, separately encoded via external FFmpeg into `renders/final/<ID>.mp4`, with subtitle and SFX files in the handoff folder.
6. Word-by-word subtitle output is created only from trustworthy audio-derived timings, and the project counts as delivered only after `masuk_editor.py` succeeds and its shot/text/SFX counts match the storyboard.

## Guardrail QC Terbaru (Anti-Error Berulang)
- **VO & Whisper (Windows/Python 3.14):** Gunakan `faster-whisper` (`small`, `cpu`, `int8`) dengan dekode MP3 lewat FFmpeg ke PCM `float32` mono `16kHz` (bypass `av.open`). Kunci *frame range* 60 fps ke timestamp Whisper asli dan deteksi `blender.exe` otomatis dari `C:\Program Files\Blender Foundation\Blender*\blender.exe`.
- **Background, Detailing & Shader (Blender 5.2+ Eevee):** Latar wajib berdimensi (*wainscoting*, *baseboard*, *dado rail*, pilaster, nat papan lantai, *rim light*—dilarang flat). Gunakan `BEVEL`, shader prosedural (`Noise` + `Wave` + `AO` + `Bump`), teks 3D `extrude 0.001–0.0015` di bidang datar, dan framing 9:16 aman tanpa objek terpotong.
- **Aset Karakter 3D:** Buat `assets/characters_library.blend` + preview `qa/character_lineup.png` dulu. Gunakan sendi bulat bahu/siku (*clay/stylized-style*), majukan detail pakaian ke `-Y`, bingkai kacamata pakai *torus*, pose duduk menurunkan pinggul (bukan skala mini), dan beri *key/rim light* khusus karakter di belakang meja.
- **Contact Sheet QA (Tanpa PIL):** Selalu hapus `qa\tmp\*.png` sebelum render ulang QA agar frame lama tidak nyampur, lalu gabungkan 2×2 via FFmpeg (`hstack`/`vstack`).