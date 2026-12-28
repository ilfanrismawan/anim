"""Pratinjau gerak per shot: 270x480, 30 fps, sampel rendah, plus potongan VO -> qa/pratinjau/Sxx.mp4. File scene TIDAK disimpan.
blender -b --factory-startup -P scripts/pratinjau.py -- S01 S02 ...   (shot yang MP4-nya sudah ada dan lebih baru dari scene dilewati)
Modifier dibekukan di memori karena Blender menghitung ulang 890 objek di tiap frame (8 dtk -> 1 dtk per frame)."""
import bpy, ctypes, json, shutil, subprocess, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; OUT = R/"qa"/"pratinjau"; OUT.mkdir(parents=True, exist_ok=True); PLAN = {d["id"]: d for d in json.loads((R/"shot_plan.json").read_text(encoding="utf-8"))["shot"]}
ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)   # prioritas di bawah normal
def bekukan():
    S = bpy.context.scene; S.render.use_simplify = True; S.render.simplify_subdivision = S.render.simplify_subdivision_render = 1; M = [o for o in bpy.data.objects if o.type == "MESH" and o.modifiers]
    for o in M:
        for m in o.modifiers:
            if m.type == "BEVEL": m.segments = min(m.segments, 2)
            m.show_viewport = m.show_render
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); baru = [(o, bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)) for o in M]
    for o, m in baru: o.modifiers.clear(); o.data = m
for sid in sys.argv[sys.argv.index("--")+1:]:
    blend, mp4 = R/"scenes"/f"shot_{sid}.blend", OUT/f"{sid}.mp4"
    if mp4.exists() and mp4.stat().st_mtime > blend.stat().st_mtime: print("PRA", sid, "lewati", flush=True); continue
    t = time.time(); d = PLAN[sid]; bpy.ops.wm.open_mainfile(filepath=str(blend)); S = bpy.context.scene; r = S.render; bekukan(); tmp = Path(tempfile.mkdtemp(prefix=f"pra_{sid}_"))
    r.resolution_x, r.resolution_y, r.resolution_percentage, S.eevee.taa_render_samples, S.frame_step = 360, 640, 75, 6, 2; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 92; r.use_persistent_data = True; r.filepath = str(tmp/"f"); bpy.ops.render.render(animation=True)
    fs = sorted(tmp.glob("*.jpg")); n = len(range(1, d["akhir_frame"]-d["mulai_frame"]+2, 2)); part = OUT/f"{sid}.part.mp4"
    q = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", "30", "-i", "-", "-ss", str((d["mulai_frame"]-1)/60), "-t", f"{(d['akhir_frame']-d['mulai_frame']+1)/60:.4f}", "-i", str(R/"vo.mp3"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", str(part)], input=b"".join(f.read_bytes() for f in fs), capture_output=True)
    ok = q.returncode == 0 and len(fs) == n
    if ok: part.replace(mp4); shutil.rmtree(tmp)
    print("PRA", sid, "OK" if ok else f"GAGAL {len(fs)}/{n} {q.stderr[-300:]}", f"{len(fs)} frame {time.time()-t:.0f}s", flush=True)
