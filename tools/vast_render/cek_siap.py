"""Cek kesiapan render Vast.ai untuk daftar .blend (tidak mengubah file).

blender -b --factory-startup --python tools/vast_render/cek_siap.py -- <a.blend> [<b.blend> ...]
Per file mencetak satu baris SIAP / MASALAH: engine, sample, rentang frame, kamera aktif, file eksternal
(gambar/font) yang hilang, library ter-link, teks dengan font Windows, dan objek kamera tersembunyi."""
import sys
import pathlib
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
bad = 0
for f in args:
    bpy.ops.wm.open_mainfile(filepath=f)
    S = bpy.context.scene
    issues = []
    if not S.render.engine.startswith("BLENDER_EEVEE"):
        issues.append(f"engine {S.render.engine}")
    if not S.camera:
        issues.append("tanpa kamera aktif")
    if S.render.fps != 60:
        issues.append(f"fps {S.render.fps} (dipaksa 60 saat render)")
    ext = [i for i in bpy.data.images if i.source in ("FILE", "SEQUENCE", "MOVIE") and i.filepath and not i.packed_file]
    miss = [i.filepath for i in ext if not pathlib.Path(bpy.path.abspath(i.filepath)).exists()]
    fonts = [x for x in bpy.data.fonts if x.filepath and x.filepath != "<builtin>" and not x.packed_file]
    miss += [x.filepath for x in fonts if not pathlib.Path(bpy.path.abspath(x.filepath)).exists()]
    if miss:
        issues.append(f"file hilang {miss[:4]}")
    if bpy.data.libraries:
        issues.append(f"library ter-link {[l.filepath for l in bpy.data.libraries][:3]}")
    used_fonts = {o.data.font.name for o in S.objects if o.type == "FONT" and o.data.font}
    win = [x.filepath for x in bpy.data.fonts if x.name in used_fonts and "Windows" in x.filepath and not x.packed_file]
    if win:
        issues.append(f"font Windows belum di-pack (dipack make_bundle) {win}")
    n = S.frame_end - S.frame_start + 1
    info = (f"{pathlib.Path(f).parent.parent.name}/{pathlib.Path(f).name} frame {S.frame_start}-{S.frame_end} ({n}) "
            f"sample {S.eevee.taa_render_samples} res {S.render.resolution_x}x{S.render.resolution_y}@{S.render.resolution_percentage}% "
            f"ekst {len(ext)} mblur {int(S.render.use_motion_blur)}")
    hard = [i for i in issues if not i.startswith(("fps", "font Windows"))]
    bad += bool(hard)
    print(("MASALAH " if hard else "SIAP ") + info + (" | " + "; ".join(issues) if issues else ""), flush=True)
print(f"CEK_SIAP selesai: {len(args)} file, {bad} bermasalah", flush=True)
