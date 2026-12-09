"""Dump camera rig, frame ranges, sets, libraries and render settings of a shot .blend to JSON (read-only)."""
import bpy, json, sys
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; cam = sc.camera; tgt = bpy.data.objects.get(cam.name + "_Target")
m = {mk.name: mk.frame for mk in sc.timeline_markers}
def pos(f):
    sc.frame_set(f); return [round(v, 4) for v in cam.matrix_world.translation], [round(v, 4) for v in tgt.matrix_world.translation]
a, b = pos(m["IN"]), pos(m["OUT"])
info = {"shot": sc.name, "file": bpy.path.basename(bpy.data.filepath), "engine": sc.render.engine,
        "resolution": [sc.render.resolution_x, sc.render.resolution_y], "fps": sc.render.fps,
        "samples": sc.eevee.taa_render_samples, "frame_range": [sc.frame_start, sc.frame_end], "markers": m,
        "camera": cam.name, "lens_mm": cam.data.lens, "clip": [cam.data.clip_start, cam.data.clip_end],
        "dof": {"on": cam.data.dof.use_dof, "focus": cam.data.dof.focus_object.name if cam.data.dof.focus_object else None,
                "fstop": cam.data.dof.aperture_fstop},
        "cam_in": a[0], "target_in": a[1], "cam_out": b[0], "target_out": b[1],
        "moving": a != b, "sets": [c.name for c in sc.collection.children],
        "libraries": [l.filepath for l in bpy.data.libraries],
        "lights": [o.name for o in sc.objects if o.type == "LIGHT"],
        "text_objects": [o.name for o in sc.objects if o.type in ("FONT",)],
        "exposure": sc.view_settings.exposure}
json.dump(info, open(out, "w", encoding="utf-8"), indent=1)
print("DUMPED", sc.name, "moving", info["moving"])
