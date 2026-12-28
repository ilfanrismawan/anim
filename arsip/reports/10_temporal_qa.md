# Targeted visual and temporal QA

Starting point: `scenes/09_final_animation_optimized.blend`. Result: `scenes/10_final_animation_temporal_qa.blend`. All native test frames use Eevee, 1080x1920, 30fps. Baselines use 32 samples; only the affected UI frames were tested at 64.

## Scope and findings

- **Shot 2, frames 338–349:** all conceptual layers remain visible during actual separation; no sorting flips, missing layers or depth holes detected in this sampled movement. Fine shadow grain remains. Keep 32 samples and existing materials; no shot2 asset edits.
- **Shot 4, frames 918–933:** finger approach, electrode response and field movement are continuous; no penetration or sudden camera jump in the sampled state track. Thin field lines were difficult to read on mobile. The new copy uses 1.6x existing curve bevel and 1.5x existing emission on two local material copies. Curve points, handles, per-point radii, source controls, field distortion/height, response weights and sensor output remain unchanged. No sparks, new trajectories or glow effects were added.
- **Shot 6, frames 1227–1232 and 1254–1291:** icon press, release, app expansion and home fade occur in source timing. UI elements and text remain present; no depth holes or alpha-order disappearance detected in the reviewed native frames. DITHERED alpha produces grain/shimmer in fading tiles. Test 64 only for the opening: frames 1269–1276, plus boundary stills 1260 and 1289. Recommend 64 on 1260–1289 and 32 on the rest of the shot. Residual grain can remain; this is an improvement, not a claim of mathematically noise-free transparency.

## Measured rendering

| Range | Frames | Samples | Mean render s/frame | Mean evaluation+render s/frame |
|---|---:|---:|---:|---:|
| before_shot02_explode_32 | 12 | 32 | 10.96 | 11.48 |
| before_shot04_approach_32 | 16 | 32 | 17.89 | 18.85 |
| before_shot06_press_32 | 6 | 32 | 16.82 | 17.27 |
| before_shot06_open_32 | 38 | 32 | 17.82 | 18.37 |
| after_shot04_approach_32 | 16 | 32 | 19.95 | 20.62 |
| after_shot06_open_64 | 8 | 64 | 29.73 | 30.24 |
| after_shot06_boundaries_64 | 2 | 64 | 26.46 | 27.05 |

UI 64 cost on matching frames: **1.69x** the 32-sample time. The opacity-regression residual in the stationary clock-tile probe decreased by **24.7%** (32: 1.428, 64: 1.075 on a 0–255 RGB scale). This diagnostic also includes nonlinear blending; it is not a universal perceptual noise score.
The stable electrode probe's maximum adjacent-frame mean RGB difference was **0.000176/255**. Apparent moire in tiny contact-sheet thumbnails was checked against native pixels and is not a native-frame flicker finding.

## Recommended samples and render budget

| Shot | Samples |
|---|---|
|1,2,3,4,5,7|32|
|6 /1203–1259|32|
|6 /1260–1289, opening only|64|
|6 /1290–1378|32|

Original benchmark remains 10.62 hours. Adjusting that untouched baseline by the measured field-range and UI sample ratios gives **10.93 hours**. Substituting current QA means for shots 2/4/6 gives **9.45 hours**. Budget extra margin rather than treating either projection as a deadline guarantee. Short-range measurements do not cover every shot frame, thermal/load changes or all shader startup costs. Shots 1/3/5/7 were not rebenchmarked or changed in this phase.

## Validation and timing

Reopen preservation check: **PASS**, 26 ordered/reverse-seek frame checks. 64 source/asset/script/benchmark hashes unchanged. Actual rendered before/after state records agree within 1e-4 on all 16 field frames and 8 UI sample-comparison frames. Source meshes/UVs, hierarchy, armature/actions, source shader dependencies and root specifications are compared; only the two intended field bevel widths are exempted while their control geometry is compared explicitly.

- Source event timing retained: TOUCH_BEGIN 1229; TOUCH_END 1254; opening starts 1260; fully open 1290. The narration and 1800-frame/30fps timeline remain in place. These short review clips are silent; no narration retiming was performed.
- The existing optimized near-clip precision fix and depth-writing UI materials are retained. Scientific dependency ordering remains the original production evaluator.
- All six native short MP4s and two comparison MP4s decoded without error. Native-frame counts and measured times are in the JSON/CSV outputs. Comparison videos have review headers and scaled side-by-side panels; native PNGs and individual MP4s retain 1080x1920. Slow 4x versions are for inspection only.
- Scope limitation: this is targeted QA of the listed ranges, not a claim that all 1800 frames, every material overlap or the entire 64-sample UI opening have been rendered and reviewed.

## Previews

- `previews/temporal_qa/before_shot02_explode_32.mp4`
- `previews/temporal_qa/before_shot06_open_32.mp4`
- `previews/temporal_qa/comparison_field_before_after_slow4x.mp4`
- `previews/temporal_qa/comparison_ui_32_64_slow4x.mp4`
- `previews/temporal_qa/field_clarity_native_crop.png`
- `previews/temporal_qa/ui_noise_native_crop.png`

## Verified resumable commands

The original 09 resumable script is unchanged. `10_render_qa_range.py` extends its workflow for an explicit scene/runtime/output folder and reuses its PNG validation/skip logic. Separate bindings protect different sample counts. All 9 final segment commands were verified with `render=false`; no full shot was launched. PNG resume and wrong-setting protection remain enabled.

Dry-run a selected shot (default does not render):

```powershell
& 'D:/Anim/arsip/scripts/10_final_render_commands.ps1' -Shot 4
```

For a later explicitly requested final render of that one shot:

```powershell
& 'D:/Anim/arsip/scripts/10_final_render_commands.ps1' -Shot 4 -Render
```

Use `-Shot 6` for the three separately bound32/64/32 segments. Keep their original frame numbers and join in ascending frame order at30fps. Repeat individual shots1–7 as needed; this script requires a shot and has no automatic full-film option. Output folders live under `renders/temporal_qa_final/`.

After manually reopening the new .blend, run `scripts/10_temporal_qa_runtime.py` once, or use the render wrapper. Source scripts remain external dependencies; keep the project folder structure.

**STOP:** QA complete. No complete 1800-frame render was started.