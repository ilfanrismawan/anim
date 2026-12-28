import bpy
import pathlib

PROJ = pathlib.Path(r"D:\Anim\video\anneliese-michel")
SHOTS_DIR = PROJ / "shots"
TMP_DIR = PROJ / "qa" / "tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)

for blend in sorted(SHOTS_DIR.glob("shot_S*.blend")):
    sid = blend.stem.replace("shot_", "")
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    scene = bpy.context.scene
    scene.render.resolution_x = 360
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16

    f_end = scene.frame_end
    frames = [1, max(1, int(f_end * 0.33)), max(1, int(f_end * 0.66)), f_end]
    for idx, f in enumerate(frames, 1):
        scene.frame_set(f)
        out_png = TMP_DIR / f"{sid}_q{idx}_f{f:04d}.png"
        scene.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
    print(f"[QA RENDERED] {sid} -> 4 frames")
