"""Shared colour/look preset for every preview and shot render (Eevee only, APU-friendly).

Palette (project 'Ketindihan'):
  NIGHT   moonlight cool blue (0.50, 0.62, 1.00), walls desaturated blue-grey, deep shadows but never crushed
  KID     warm coral pyjamas -> the child separates from the blue night (complementary contrast)
  DREAM   blue-violet (0.45, 0.40, 1.00) + soft gold (1.00, 0.82, 0.50)
  HOLD    cyan (0.25, 0.90, 1.00)  - 'pesan penahan' / gate
  AWAKE   warm amber (1.00, 0.72, 0.45)
  MORNING warm (1.00, 0.86, 0.68)
No text/overlays are produced here; this only sets colour management and render quality."""
import bpy
import json, pathlib

CONFIG = json.loads((pathlib.Path(__file__).resolve().parents[1] / "render_config.json").read_text(encoding="utf-8"))
FPS = CONFIG["fps"]

PALETTE = {
    "moon": (0.50, 0.62, 1.00), "dream": (0.45, 0.40, 1.00), "gold": (1.00, 0.82, 0.50),
    "hold": (0.25, 0.90, 1.00), "awake": (1.00, 0.72, 0.45), "morning": (1.00, 0.86, 0.68),
}

MOODS = {
    # mood: (look, exposure)
    "night": ("AgX - Medium High Contrast", 0.1),
    "morning": ("AgX - Base Contrast", -0.35),
    "studio": ("AgX - Base Contrast", -0.3),      # hero brain / macro sets on dark backdrop
    "macro": ("AgX - Medium High Contrast", 0.0),
}


def apply_look(scene=None, mood="night", quality="preview"):
    sc = scene or bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    vs = sc.view_settings
    vs.view_transform = "AgX"
    look, exposure = MOODS[mood]
    try:
        vs.look = look
    except TypeError:
        vs.look = "None"
    vs.exposure = exposure
    vs.gamma = 1.0
    e = sc.eevee
    e.use_shadows = True
    e.shadow_ray_count = 1
    e.shadow_step_count = 6
    e.use_raytracing = True            # screen-space only: cheap contact shading/reflections
    e.ray_tracing_method = "SCREEN"
    e.use_fast_gi = True
    e.fast_gi_method = "GLOBAL_ILLUMINATION"
    e.fast_gi_distance = 0.6
    if quality == "preview":
        e.taa_render_samples = CONFIG["samples_preview"]
        e.fast_gi_resolution = "4"
        e.shadow_resolution_scale = 0.5
    else:   # final
        e.taa_render_samples = CONFIG["samples_final"]
        e.fast_gi_resolution = "2"
        e.shadow_resolution_scale = 1.0
    sc.render.film_transparent = False
    sc.render.fps = FPS          # project fps from render_config.json (60)
    return sc
