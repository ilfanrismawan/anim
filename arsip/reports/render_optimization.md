# Render optimization: Why Can an iPhone Screen Detect Your Finger?

Measured weighted estimate: original **79.97 hours**, optimized **10.62 hours** for 1,800 frames; observed **7.53x** improvement. These are projections from seven stills per case, not a completed film or a guaranteed deadline.

## Measured benchmark

| Configuration | Render seconds/frame, min–max | Weighted total seconds/frame | Estimated 1800-frame hours | Quality |
|---|---:|---:|---:|---|
| Original Cycles CPU /16 | 86.39–232.53 | 159.95 | 79.97 | Reference |
| Eevee /32 unchanged shaders | 8.31–20.96 | 15.09 | 7.55 | Rejected: missing UI |
| Eevee /16 unchanged shaders | 5.41–9.87 | 8.64 | 4.32 | Rejected: missing UI |
| Cycles CPU /16 at 540x960 | 17.73–39.55 | 29.23 | 14.61 | Lower native detail |
| Eevee /16 local shader adapters | 6.24–13.57 | 10.22 | 5.11 | Rejected: depth conflicts |
| Optimized Eevee /32 /1080p | 13.24–32.47 | 21.23 | 10.62 | Recommended; still QA passed |

Per-shot render time (seconds; PNG write included). Evaluation is separately recorded in CSV.

| Shot / representative frame / frame count | A original | B Eevee32 | C Eevee16 | D 540 | E simplified16 | F optimized32 |
|---|---:|---:|---:|---:|---:|---:|
| 1 / 163 / 223 | 86.39 | 20.96 | 9.87 | 21.65 | 8.39 | 18.94 |
| 2 / 435 / 291 | 144.84 | 12.87 | 6.17 | 32.33 | 13.57 | 16.73 |
| 3 / 688 / 239 | 212.62 | 14.03 | 8.25 | 39.55 | 11.27 | 32.47 |
| 4 / 937 / 252 | 232.53 | 12.95 | 7.36 | 35.73 | 12.92 | 26.52 |
| 5 / 1149 / 197 | 139.21 | 8.31 | 5.41 | 17.73 | 6.61 | 17.49 |
| 6 / 1269 / 176 | 201.10 | 15.59 | 9.05 | 24.96 | 6.60 | 16.04 |
| 7 / 1686 / 422 | 124.09 | 15.02 | 9.10 | 25.52 | 6.24 | 13.24 |

## Measurement limits

- A different Blender process rendering wireless charging was observed during the original tests. The user explicitly requested leaving it running. Intermediate hardware snapshots showed only the iPhone benchmark process, while the final process inventory again showed an active render_wireless_final_v001.py job. System load therefore changed between samples and during final-preset testing; see render_concurrent_load_end.json. Ratios describe these measured runs and do not isolate engine speed on an idle machine.
- One still per shot cannot bound every animation frame, shader-compilation cost, thermal throttling, or temporal shimmer. Shot 5 includes four subshots: the required representative uses its matrix view, so its time is not a measurement of every subshot. Extra still QA and validation cover event timing, not a full motion-quality approval.
- Original case A used a failed process-memory query; its zero values are invalid measurements and are blank in the CSV. Later cases use corrected Windows memory counters. Page faults include soft faults and cannot be interpreted as disk swapping by themselves.
- PNG compression and evaluated animation time are included. Opening each .blend/process startup is outside frame time. First-render shader compilation may be included; cross-case driver caching varies.

## Hardware and actual rendering device

- Blender 5.2.3 LTS; source uses Cycles CPU, 1080x1920, 16 samples, denoising and adaptive sampling enabled.
- CPU: AMD Ryzen 3 3200G, four cores/four logical processors. GPU: AMD Radeon Vega 8, reported adapter memory 2 GiB; total visible physical RAM about 13.9 GiB.
- Cycles enumerated devices: [['AMD Ryzen 3 3200G', 'CPU']]. No unsupported HIP/CUDA backend was forced.
- Measured Eevee platform: `{"renderer_get": "AMD 15D8:C9", "vendor_get": "ATI Technologies Inc.", "version_get": "4.6.0 Core Profile Context 25.8.1.250617", "device_type_get": "AMD", "backend_type_get": "OPENGL", "preference_backend": "OPENGL"}`.
- RAM/paging snapshots are saved in render_memory_samples.json. Available memory was about 3.3 GiB at that sampling point, with page input activity but zero page-output/page-write activity. This is not evidence that Blender alone exhausted RAM. Global pagefile allocations/usages are in render_hardware_audit.json.

## Detected bottlenecks and negative findings

- Primary: CPU path tracing on a four-core APU at 2.07 million output pixels/frame. Samples were already only 16; the 2–3 day symptom is not caused by an accidentally huge sample count.
- Layered transparent/transmissive materials add ray work: source maximum bounces 10, transmission 8, transparent 8. Source UI includes many transparent emission planes. Ray-traced glass is unnecessary for the simplified educational layer explanation.
- Dependency evaluation baseline audit: 0.419–0.733 s, before the changing shared load of the rendering benchmark. Profiling identified repeated JSON specification decoding, UI updates for hidden shots, evaluated-mesh bounds and view-layer refreshes. This is secondary to rendering.
- Original production already isolates the seven shot collections; the optimized file retains that isolation and the original update ordering, and caches read-only specifications. A visibility-first experiment was rejected because an excluded, driver-controlled cover retained its exploded transform and invalidated sensor estimates. All scientific and UI evaluation now runs through the original implementation.
- Scene object types: `{'EMPTY': 392, 'ARMATURE': 1, 'MESH': 160, 'CURVE': 132, 'CAMERA': 7, 'LIGHT': 14, 'FONT': 132}`. Full active object counts per frame are in render_performance_audit.json.
- No subdivision modifiers, particle systems, volume materials, motion blur, active camera depth of field, or expensive compositor processing were found. The compositor is a pass-through. Disabling nonexistent features cannot produce a real speed gain.
- Five Geometry Nodes modifiers are existing auto-smooth, display-face masks and zero-radius filters, not a large particle or simulation generator. They are preserved. Existing instanced/shared data and necessary Boolean/Bevel/Solidify/Armature modifiers are retained. No assets were rebuilt or geometry deleted.

## Non-destructive changes

- New file: scenes/09_final_animation_optimized.blend. Source 09_final_animation_clean.blend and all Task01–08 asset/script hashes remain unchanged; see render_source_integrity.json. The 248 original completed final PNGs remain in their original folder and are not mixed into the optimized sequence.
- Eevee FINAL remains 1080x1920 and 30 fps, 32 render samples, ray tracing off. DRAFT 360x640/16; PREVIEW 540x960/32. Samples can be set explicitly. A 540x960 Cycles alternative was benchmarked, but is not the saved FINAL preset.
- Original materials remain in the optimized file. All 90 original shader datablocks are retained with fake users, plus 36 local OPT_ copies. Only local OPT_ material copies are assigned: simplified transmission-free thin glass and depth-writing DITHERED UI. Existing alpha drivers and footprint clipping are retained. Physical glass transmission is zero, roughness at least .15, and its existing mix opacity is scaled by .28 in the local copies. Physical-glass BLENDED sorting is used between separated layers. This is an appearance approximation and changes reflections/refraction/transparent shadows relative to Cycles.
- UI depth-writing plus an adaptive camera near clip resolves Eevee BLENDED origin-sorting occlusion and raster z-fighting. Original .001 near clip was too small for the closely spaced UI planes; near clip is now 10% of unchanged camera-target distance, clamped to .01–1.0. Camera transforms, lens and framing are unchanged; partially transparent UI fades can show stochastic dithering. Compare native PNGs, especially frame1269. Increasing FINAL samples for UI is available but 64 samples were not part of this benchmark.
- All source mesh geometry/UVs, source armature rest data, parent hierarchy, action keyframes, controller event track, shot cameras, 1800-frame timeline and natural-speed narration timing are retained. Root specifications are cached for playback; run the optimized runtime script again (reload its module) after editing those specifications to rebuild the cache.
- Runtime entry point: scripts/09_optimized_runtime.py. After manually opening the optimized .blend, run this script once from Blender Text Editor (or use the supplied render helper). Python frame handlers are intentionally not claimed to auto-load on reopening. Do not initialize the original production handler alongside the optimized one.

## Image quality review

### Original Cycles CPU /16

- Shot 1: Reference: complete UI, source framing, no editorial header; denoised skin.
- Shot 2: Reference: separated layers visible but dark, with residual grain in glass.
- Shot 3: Reference: full TX/RX grid and outline remain legible.
- Shot 4: Reference: fingertip and faint local field curves visible; existing hand faceting retained.
- Shot 5: Reference: diagnostic matrix, output values and normalized XY .200/.660 visible.
- Shot 6: Reference: Gallery opening panel is visible, with source home-screen fade and finger motion.
- Shot 7: Reference: full Gallery screen, clean closing composition, no editorial header.

### Eevee /32 unchanged shaders

- Shot 1: Rejected for final: BLENDED sorting hides some home-screen tiles/labels.
- Shot 2: Rejected for final cutaway: noisy stochastic transmissive layers; grain stronger at 16 samples.
- Shot 3: Grid remains complete at this representative frame; lighting differs slightly from Cycles.
- Shot 4: Scientific geometry remains visible; skin and soft-shadow noise exceed denoised Cycles.
- Shot 5: Diagnostic panel is readable; numerical content and matrix preserved.
- Shot 6: Rejected for final: Gallery panel and several home-screen elements disappear under BLENDED sorting.
- Shot 7: Rejected for final: Gallery title and some elements occluded by alpha sorting.

### Eevee /16 unchanged shaders

- Shot 1: Rejected for final: BLENDED sorting hides some home-screen tiles/labels.
- Shot 2: Rejected for final cutaway: noisy stochastic transmissive layers; grain stronger at 16 samples.
- Shot 3: Grid remains complete at this representative frame; lighting differs slightly from Cycles.
- Shot 4: Scientific geometry remains visible; skin and soft-shadow noise exceed denoised Cycles.
- Shot 5: Diagnostic panel is readable; numerical content and matrix preserved.
- Shot 6: Rejected for final: Gallery panel and several home-screen elements disappear under BLENDED sorting.
- Shot 7: Rejected for final: Gallery title and some elements occluded by alpha sorting.

### Cycles CPU /16 at 540x960

- Shot 1: Same Cycles composition and behavior as reference, with reduced native detail at 540x960. UI letters and nail edges soften.
- Shot 2: Same Cycles composition and behavior as reference, with reduced native detail at 540x960. Layers retained; glass shading remains physically closer to original.
- Shot 3: Same Cycles composition and behavior as reference, with reduced native detail at 540x960. Grid complete; fine electrode edges receive fewer pixels.
- Shot 4: Same Cycles composition and behavior as reference, with reduced native detail at 540x960. Field curves are thinner/less distinct at reduced resolution.
- Shot 5: Same Cycles composition and behavior as reference, with reduced native detail at 540x960. Small diagnostic text loses readability compared with native 1080p.
- Shot 6: Same Cycles composition and behavior as reference, with reduced native detail at 540x960. Opening panel and source transition remain present.
- Shot 7: Same Cycles composition and behavior as reference, with reduced native detail at 540x960. Gallery retained; fine typography reduced.

### Eevee /16 local shader adapters

- Shot 1: Rejected alone: depth-writing UI retains tiles but original .001 near clip causes triangular holes.
- Shot 2: Thin-glass approximation is brighter/less refractive; soft-shadow grain remains at 16 samples.
- Shot 3: Original near-clip precision and retained layer dependencies need final runtime correction.
- Shot 4: Field and fingertip visible; 16-sample shadow noise remains.
- Shot 5: Diagnostic matrix and XY preserved under original evaluation ordering.
- Shot 6: Rejected alone: Gallery appears, but depth conflicts damage surrounding icon tiles and labels.
- Shot 7: Rejected alone: depth conflicts cut holes in Gallery elements.

### Optimized Eevee /32 /1080p

- Shot 1: Accepted still: complete home UI, no triangular holes after near-clip fix; source framing retained. Skin lighting differs from Cycles.
- Shot 2: Accepted educational approximation: bright separated thin-glass layers; reduced physical refraction, some soft-shadow grain.
- Shot 3: Accepted still: complete, legible TX/RX grid; original dependency ordering retained.
- Shot 4: Accepted still: local field curves and fingertip restored to reference behavior; direct-light/shadow grain differs from denoised Cycles.
- Shot 5: Accepted still: original matrix, response values and normalized XY .200/.660 restored.
- Shot 6: Accepted still: Gallery panel and surrounding UI complete; fading icon tiles show stochastic noise at 32 samples. Native-size and temporal review advised before final rendering.
- Shot 7: Accepted still: Gallery elements complete, source closing composition preserved, no permanent top overlay.

## Validation

Reopen-and-compare passed: **True**. Source unchanged: **True**. Source asset/script hash audit passed: **True**. Mesh datablocks compared: **178**. Tolerance 0.0001 for floating-point state/camera data.
Frames tested in this order, including repeat/backward seeks: `[163, 435, 688, 937, 1149, 1229, 1237, 1254, 1269, 1290, 1686, 435, 937, 1]`.
- Curve/font control geometry also passes the preservation fingerprints (295 datablocks), in addition to 178 mesh datablocks and UVs. All file textures are available; no world volume links are active. Original shader node/link dependencies are compared on reopen.
- Resume-file validation accepted a valid PNG and rejected wrong dimensions and a truncated PNG. The DRAFT single-shot helper was dry-run without --render; it rendered no animation frames.
- Native comparison PNGs are retained for all 42 benchmarks, with per-shot six-case comparison JPEGs and original_vs_optimized_overview.jpg. Contact sheets are viewing thumbnails; source PNGs retain their actual test resolution.
- No full 1800-frame render was launched. The previous original full-render job was stopped before benchmarking; existing frames were preserved. The other project was left untouched.

## Separate-shot resumable render strategy

Run one selected shot per invocation. Dry-run prints the plan and renders nothing:

```powershell
& 'C:/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe' -b --python 'D:/Anim/arsip/scripts/09_render_optimized_shots.py' -- --shot 1 --preset FINAL
```

An eventual explicitly requested render uses `--render`; samples can be overridden with `--samples 32`. Repeat for shot 2 through 7, independently. No such full-shot command was executed during this task.

- Output: renders/optimized/FINAL_1080x1920_32s/shot_01/0001.png, and corresponding isolated folders for shots02–07/presets.
- Valid PNGs are checked by dimensions, chunk CRC and IEND and skipped on resume; missing/truncated files are rerendered. A settings/source-hash binding prevents mixing frames from changed projects, scripts, resolutions or samples.
- Preserve original 30-fps timing when concatenating shot sequences. Encode/mux the existing narration after all shots pass QA. Do not reuse original Cycles frames inside an Eevee sequence.
- Earlier source-draft static-hold reuse was not automatically transferred to Eevee: old Cycles pixel-equality evidence does not prove Eevee output equality. The helper resumes files but does not silently freeze or duplicate unverified animation frames.
- Recommendation: FINAL Eevee32 with the saved local material adapters; inspect transition noise at native size before final rendering. For unchanged physical glass/refraction, keep the original Cycles source and accept its measured cost.
