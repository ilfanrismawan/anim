## Active clean final render

The user requested removal of the permanent top header and continuation of the full final render. The current production file is `D:\Anim\scenes\09_final_animation_clean.blend`. Title, subtitle and dark backing are disabled for every frame; in-scene phone UI and technical diagrams remain intact. Seven no-header checks are in `previews/09_clean_checks/`.

The full 1080�1920, 30 fps, 1�1800 render is running through `scripts/09_resume_clean_render.py`. Live status: `reports/09_final_render_status.json`; Blender log: `renders/09_final_render.log`. On successful completion it automatically encodes and verifies `renders/final_video.mp4` with narration. Keep the computer awake while rendering. Do not start a second worker while the status is `rendering`.

The old benchmark containing the header was moved to `renders/archive_with_header/`; it is not reused in the clean sequence. The renderer stops safely if available disk space drops below 700 MiB. Resume using `python scripts\09_resume_clean_render.py` after the current worker has stopped; completed clean PNGs are skipped.

The earlier low-resolution preview and original production file below are historical versions with the header. The live status JSON is authoritative for current final-render progress.

# Touchscreen final production

This project reuses Tasks 01–08 in a new local production file. Original blend files and scripts remain unchanged. The production timeline is 1,800 frames at 30 fps, exactly 60 seconds.

Open `D:\Anim\scenes\09_final_animation.blend`. In Blender's Scripting workspace, run `D:\Anim\scripts\09_assemble_scene.py` with its `initialize()` function after reopening. Do **not** run `assemble()` on a manually edited production file unless you intend to rebuild the local assembly from the unchanged sources.

The embedded `09_assemble_scene.py` can also be imported and `initialize()` called. The evaluator installs one non-persistent frame callback. No automatic external-script execution is required. Headless rendering commands initialize it explicitly.

## Current delivery status

The production project and integration tests are complete. The full narrated draft at `previews/09_full_preview.mp4` is verified as 60.0 seconds, 1,800 output frames at 30 fps, 270�480, with AAC narration. It uses native 5 fps motion samples for economical review; it is not the final smoothness/resolution deliverable. All 300 sampled PNGs passed decoding, dimension and nonblank checks. Seven storyboard views, five short motion clips, and one genuine 1080�1920 benchmark frame are available. The corrected arbitrary-frame render test is pixel-identical. See `reports/09_validation_results.json` for authoritative flags and frame counts.

The full-resolution 1,800-frame render and final 1080p MP4 are **not** claimed complete. A measured 1080p CPU render took approximately 115 seconds for one frame. Its simple 1,800-frame projection is about 57 hours, with substantial shot-dependent variation. `reports/09_render_benchmark.json` records the hardware, measured time, concurrency caveat, and decision. Final rendering remains resumable on this computer or a compatible render machine.

## Asset assembly

`FINAL_ANIMATION` contains `FINAL_Assets`, `FINAL_Environment`, `FINAL_AnimationControls`, `FINAL_Cameras`, `FINAL_Lighting`, `FINAL_ScientificFX`, `FINAL_Transitions`, `FINAL_Audio`, and `FINAL_Debug`, plus seven `SHOT_01_...` through `SHOT_07_...` collections.

The project opens Task08 and reuses its existing objects and mesh, material, armature, environment, and lighting datablocks. Source hierarchy is preserved. The narration WAV is also packed into the saved project and uses a relative external fallback path. Geometry is linked into shot collections in the new file; it is not remodeled or destructively converted. Source worlds and reference objects have retained users so save/reopen does not lose later-shot dependencies. All source paths and SHA-256 values are in `reports/09_asset_audit.json`.

The seven cameras are local object/data instances of existing Task08 cameras, with new independent targets and parent controls. A single original phone and hand are shared across shot views. View-layer collection exclusion determines visibility. Signal processing has independent flow/chip/matrix/coordinate subcollections. The existing field pool has the Task08 non-destructive inactive-spline filter; only baseline/attenuation arcs are shown, avoiding imagery that suggests electric current enters a finger.

`ANIM_MasterRoot[production_spec]` stores the production metadata. `ANIM_MasterControl` exposes current shot, normalized demonstration time and glass distance. The local production time action does not replace existing source actions.

## Timing and narration

`audio/09_voice_original.mp3` is a byte-for-byte copy of the supplied recording. `audio/09_voice_timed.wav` contains the original narration at natural speed and original timestamps, followed by silence to reach 60 seconds. No synthetic voice, BGM, or unlicensed effects are added.

The user approved adapting shot boundaries to the recording. Current inclusive frame ranges are:

| Shot | Frames | Subject |
|---|---|---|
| 01 | 1–223 | Everyday approach and macro |
| 02 | 224–514 | Conceptual screen cutaway |
| 03 | 515–753 | TX/RX sensor grid |
| 04 | 754–1005 | Illustrative field redistribution |
| 05 | 1006–1202 | Measurement, matrix and coordinate |
| 06 | 1203–1378 | Valid tap and Gallery opening |
| 07 | 1379–1800 | Everyday result and closing hold |

The original proposed ranges are retained in `reports/09_storyboard_timing.json`. Actual source chapter times and the unmodified-audio policy are in `reports/09_audio_timing.json`. Local Whisper ASR supplied approximate phrase alignment and is saved separately; mixed Indonesian/Sundanese/Arabic words are uncertain. There are no full-time subtitles or claims of an authoritative word transcript. The narration's playful spoken ending is preserved; no CTA graphics are added.

## Touch continuity

The existing Gallery icon is at normalized X 0.20, Y 0.66, using Task06's bottom-left convention. The canonical trajectory is stored in `reports/09_touch_trajectory.json`. The scientific field approach explicitly replays the same gesture in expanded time. It is not a second unrelated touch.

An existing Task05 disposable location helper positions the appended hand. Small additive pose changes provide anticipation while rest bones and source actions remain intact. The contact point is recalculated from the evaluated fingertip so local pose offsets do not cause glass penetration.

Task05 reads the actual fingertip; Task06 processes its actual node responses. The selected TX/RX pair follows the nearest real sensing node. For the UI, actual Task06 events are baked into `ANIM_MasterRoot[baked_controller_events]` and the unchanged Task07 track format. BEGIN is frame 1229, END is frame 1254. Gallery opens only after a valid completed tap, through the original Task07 hit testing and state machine. No icon ID is forced. The hand withdraws after the valid release.

Task06 itself uses a scheduled, sensor-validity-gated educational event window. This is not an OS input driver or Apple's proprietary algorithm. Values are normalized educational responses, not measured capacitance. Field curves are explanatory overlays, not light or charge trajectories.

## Cameras, rendering and compositing

Camera poses are recomputed from evaluated geometry and controls using cubic Bezier/smoothstep easing. No cumulative transforms or unseeded randomness are used. The cutaway uses the original explode control. The source UI state is pure event replay. Technical close-ups use deep focus.

AgX, neutral exposure, gamma 1, and 6500 K white balance are used. The compositor is deliberately restrained: no bloom, distortion or film-grain cover-up. Minimal technical editorial labels sit on a dark caption-safe strip.

CPU Cycles is the compatibility default because preserved blended source UI clips under oblique Eevee sorting. The pipeline exposes BLOCKING 360×640/4 samples, PREVIEW 540×960/8, QUALITY 720×1280/12, FINAL 1080×1920/16 and DRAFT 270×480/4. All are 9:16 at 30 fps. A low-resolution draft may sample at 5 fps and repeat frames into a 30 fps container; this is explicitly a motion/timing review, not final smoothness or 1080p output.

## PowerShell commands

```powershell
Set-Location 'D:\Anim'
$blender09 = 'C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe'

# Audit existing files; do this before rebuilding, not after editing source assets.
& $blender09 -b --python scripts\09_audit_assets.py

# Rebuild a separate production project from source assets.
python scripts\09_audio_timing.py NATURAL
python scripts\09_create_storyboard.py
& $blender09 -b --python scripts\09_assemble_scene.py

# Integration QA and seven storyboard frames.
& $blender09 -b --python scripts\09_validate_final.py
& $blender09 -b scenes\09_final_animation.blend --python scripts\09_render_preview.py -- --stage storyboard

# Short motion windows; then full economical draft.
& $blender09 -b scenes\09_final_animation.blend --python scripts\09_render_preview.py -- --stage motion
& $blender09 -b scenes\09_final_animation.blend --python scripts\09_render_preview.py -- --stage full --step 6

# Final frame range; existing valid 1080p PNGs are skipped.
& $blender09 -b scenes\09_final_animation.blend --python scripts\09_render_final.py -- --start 1 --end 1800 --preset FINAL --encode

# Resume only a range after interruption.
& $blender09 -b scenes\09_final_animation.blend --python scripts\09_render_final.py -- --start 1006 --end 1202 --preset FINAL

# Re-render a failed or visually corrected frame deliberately.
& $blender09 -b scenes\09_final_animation.blend --python scripts\09_render_final.py -- --start 1149 --end 1149 --preset FINAL --force
```

Valid PNGs are checked for dimensions and structural integrity before skipping. Use `--force` only for an explicit visual correction; no valid final frame is overwritten during normal resume. Partial or wrong-resolution files are re-rendered. Final frames use `renders/final_frames/touchscreen_0001.png` through `touchscreen_1800.png`. Lower-resolution frames go into separate preview folders.

FFmpeg, after all 1,800 final PNGs validate:

```powershell
$ffmpeg09 = 'D:\Anim\_build\field_deps\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe'
& $ffmpeg09 -framerate 30 -i 'D:\Anim\renders\final_frames\touchscreen_%04d.png' -i 'D:\Anim\audio\09_voice_timed.wav' -c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -t 60 -movflags +faststart 'D:\Anim\renders\final_video.mp4'
```

The render helper's `--encode` option performs the same export. A final MP4 must not be considered complete until every expected frame and the encoded dimensions, duration, frame count and audio are verified.

## Validation and limitations

The automated report distinguishes production integration passing from actual final-render completion. It checks file hashes, original meshes/UVs/rest armatures, exact timeline coverage, a single phone/hand, finger alignment/nonpenetration, actual sensor-derived coordinates, valid-event UI opening, random-order scrubbing, cameras, and shot visibility. Representative images, motion-window contact sheets, tap-detail frames, and the completed draft contact sheet were visually reviewed. Caption-safe grid framing and a sensor-carrier opening were corrected before final preview encoding. JSON reports identify exact rendered and missing outputs.

The complete full-resolution render is the remaining production step. No Task10 work is started. Source material response, illustrative layer thicknesses, sparse field behavior and the source controller's scheduled-event semantics remain those of Tasks01–08. A 16-bit/EXR master, professional audio mastering, and proprietary device accuracy are not claimed.
