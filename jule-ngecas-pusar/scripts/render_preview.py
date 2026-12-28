"""Preview render di PC (BUKAN render final): Eevee, resolusi & sample rendah, tiap STEP frame.

  blender -b --factory-startup --python scripts/render_preview.py -- OUTDIR PCT SAMPLES STEP [S01 S02 ...]
SAMPLES = 0 -> Workbench (cepat, warna material + tekstur, tanpa cahaya/glow Eevee). Eevee di PC tanpa GPU NVIDIA ±20 dtk/frame.
Frame: OUTDIR/p_<frame global>.png. Lewati frame yang sudah ada (bisa dilanjutkan).
Gabung + audio + subtitle: python scripts/gabung_preview.py OUTDIR STEP
"""
import pathlib
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index("--") + 1:]
out, pct, samples, step = pathlib.Path(args[0]).resolve(), int(args[1]), int(args[2]), int(args[3])
pilih = set(args[4:])
out.mkdir(parents=True, exist_ok=True)
scenes = sorted({l.split()[1] for l in (ROOT / "segments.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")})
for rel in scenes:
    sid = pathlib.Path(rel).stem
    if pilih and sid not in pilih:
        continue
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / rel))
    sc = bpy.context.scene
    sc.render.resolution_percentage = pct
    sc.eevee.taa_render_samples = samples
    sc.render.use_motion_blur = False
    ev = sc.eevee                                     # preview: tanpa ray tracing/volume/bloom mahal
    for a, v in (("use_raytracing", False), ("use_volumetric_shadows", False), ("volumetric_samples", 8),
                 ("shadow_ray_count", 1), ("shadow_step_count", 2), ("use_shadow_jitter_viewport", False),
                 ("use_fast_gi", False), ("gi_diffuse_bounce", 0)):
        if hasattr(ev, a):
            setattr(ev, a, v)
    sc.render.use_persistent_data = True
    sc.render.use_simplify, sc.render.simplify_subdivision_render = True, 0   # 285 subsurf: lvl 0 = ±1 dtk/frame
    if samples == 0:
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "STUDIO", "TEXTURE", True, False
        sc.view_settings.view_transform = "Standard"
        for m in bpy.data.materials:
            for n in (m.node_tree.nodes if m.node_tree else []):
                nm = {"BSDF_PRINCIPLED": "Base Color", "EMISSION": "Color"}.get(n.type)
                if nm and nm in n.inputs:
                    m.diffuse_color = n.inputs[nm].default_value[:]
                if n.type == "TEX_IMAGE":
                    m.node_tree.nodes.active = n
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    f0, f1 = sc.frame_start, sc.frame_end
    for f in range(f0 + (-(f0 - 1)) % step, f1 + 1, step):   # frame global 1, 1+step, ... -> waktu VO pas
        p = out / f"p_{f:05d}.png"
        if p.exists():
            continue
        sc.frame_set(f)
        sc.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
    print("DONE", sid, f0, f1, flush=True)
