"""Apply the project's final render preset (render_config.json) to the open shot scene, in memory.
Import and call apply(scene) from the final render script, or run standalone to print/verify the mapping:
blender -b scenes/shots_anim/SHOT_XX.blend --python scripts/render_preset.py -- [--verify]"""
import json, pathlib, sys
import bpy

CFG = json.loads((pathlib.Path(__file__).resolve().parents[1] / "render_config.json").read_text(encoding="utf-8"))


def apply(sc):
    """Return dict with 60 fps render range and edit IN/OUT. Idempotent (re-reads authored range from scene props)."""
    if "authored_range_30" not in sc:
        sc["authored_range_30"] = [sc.frame_start, sc.frame_end]
    s30, e30 = sc["authored_range_30"]
    m = {mk.name: mk.frame for mk in sc.timeline_markers}
    tm = CFG["time_remap"]
    sc.render.engine = CFG["engine"]
    sc.render.resolution_x, sc.render.resolution_y = CFG["resolution"]
    sc.render.resolution_percentage = 100
    sc.render.fps, sc.render.fps_base = CFG["final_fps"], 1.0
    sc.render.frame_map_old, sc.render.frame_map_new = tm["frame_map_old"], tm["frame_map_new"]
    sc.eevee.taa_render_samples = CFG["samples_final"]
    sc.frame_start, sc.frame_end = 2 * s30, 2 * e30 + 1
    info = {"fps": sc.render.fps, "range_60": [sc.frame_start, sc.frame_end],
            "edit_in_60": 2 * m["IN"], "edit_out_60": 2 * m["OUT"] + 1,
            "frames_60": sc.frame_end - sc.frame_start + 1}
    sc["render_preset"] = json.dumps(info)
    return info


def verify(sc):
    """Camera world position at authored frame k (30 fps) must equal 60 fps frame 2k."""
    cam = sc.camera
    s30, e30 = sc.frame_start, sc.frame_end
    probes = [s30, (s30 + e30) // 2, e30]
    ref = {}
    for k in probes:
        sc.frame_set(k); ref[k] = cam.matrix_world.translation.copy()
    info = apply(sc)
    worst = 0.0
    for k in probes:
        sc.frame_set(2 * k); worst = max(worst, (cam.matrix_world.translation - ref[k]).length)
    print("PRESET", sc.name, info, "max_cam_mismatch", round(worst, 6))
    return worst


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sc = bpy.context.scene
    if "--verify" in argv:
        verify(sc)
    else:
        print("PRESET", sc.name, apply(sc))
